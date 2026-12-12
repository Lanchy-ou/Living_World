import * as THREE from "three";
import type { TerrainField } from "../field.ts";
import type { ResidentView } from "./index.ts";

type Ground = Pick<TerrainField, "groundY" | "normal">;
const up = new THREE.Vector3(0, 1, 0);

/** Short alternating steps between two standing poses. During support a boot stays at
 * its contact point in world space while the other eases across to the next one. */
function strideAt({ from, to, t }: NonNullable<ResidentView["stride"]>, field: Ground) {
  const dx = to.x - from.x, dz = to.z - from.z;
  // Shorten the horizontal reach on steep grades so the ankle stays below the knee.
  const rise = field.groundY(to.x, to.z) - field.groundY(from.x, from.z);
  const count = Math.max(1, Math.round(4 * Math.hypot(dx, dz, 1.35 * rise)));
  const along = t * count, plant = Math.round(along);
  const a = Math.max(0, plant - .5), b = Math.min(count, plant + .5);
  const u = (along - a) / (b - a);
  const start = Math.max(0, plant - 1), end = Math.min(count, plant + 1);
  const swing = start + (end - start) * u * u * (3 - 2 * u);
  return {
    dx, dz, support: plant % 2 ? -1 : 1, planted: (plant - along) / count, swinging: (swing - along) / count,
    weight: Math.sin(Math.PI * u) ** 2, envelope: Math.min(1, along * 2, (count - along) * 2),
  };
}

/**
 * The standing GLBs are one clay mesh each. Below the knees the two boots occupy
 * opposite halves of that mesh. Keep a private copy for the map and pose it from
 * the original positions on every sample, leaving the library and portrait alone.
 */
export function slopePose(body: THREE.Object3D, contact: THREE.Mesh, field: Ground) {
  const mesh = body.getObjectByName(body.name + "-clay") as THREE.Mesh;
  const rest = mesh.geometry;
  const shape = rest.clone();
  // The resident builder emits separate, tightly packed xyz buffers.
  const position = shape.getAttribute("position") as THREE.BufferAttribute;
  const normal = shape.getAttribute("normal") as THREE.BufferAttribute;
  const moving = [position, normal];
  for (const attribute of moving) attribute.setUsage(THREE.DynamicDrawUsage);
  const vertices = rest.getAttribute("position"), normals = rest.getAttribute("normal");
  const boots = [-1, 1].map(side => {
    const sole: THREE.Vector3[] = [], centre = new THREE.Vector3();
    const leg = [];
    for (let i = 0; i < vertices.count; i++) {
      const y = vertices.getY(i);
      // The lowest tunic ends at .26. The boot, cuff and ankle move together.
      if (y >= .25 || side * vertices.getX(i) <= 0) continue;
      leg.push({ i, weight: 1 - THREE.MathUtils.smoothstep(y, .10, .25) });
      if (y < .001) {
        const v = new THREE.Vector3().fromBufferAttribute(vertices, i);
        sole.push(v);
        centre.add(v);
      }
    }
    centre.divideScalar(sole.length);
    return { side, sole, centre, leg };
  });
  // Each boot occupies a short run in the sculpt. Leave the torso and hair on the GPU.
  const spans: { start: number; count: number }[] = [];
  const indices = boots.flatMap(boot => boot.leg.map(v => v.i)).sort((a, b) => a - b);
  for (const i of indices) {
    const last = spans.at(-1);
    if (last && last.start + last.count === 3 * i) last.count += 3;
    else spans.push({ start: 3 * i, count: 3 });
  }
  // A curved contact patch follows the triangles even at a ridge or a change of grade.
  const patch = new THREE.PlaneGeometry(2, 2, 4, 4).rotateX(-Math.PI / 2);
  contact.geometry = patch;
  const grid = patch.getAttribute("position");
  const p = new THREE.Vector3(), q = new THREE.Vector3(), target = new THREE.Vector3();
  const foot = new THREE.Quaternion();
  const inverse = new THREE.Matrix4(), rotation = new THREE.Quaternion();

  function apply(view: ResidentView, ground: number) {
    const { x, z } = view.position, c = Math.cos(view.yaw), s = Math.sin(view.yaw);
    const height = (u: number, v: number) => field.groundY(x + c * u + s * v, z - s * u + c * v) - ground;
    const stride = view.stride && strideAt(view.stride, field);
    const sway = stride ? .016 * stride.support * stride.weight : 0;
    contact.position.x = sway;
    for (let i = 0; i < grid.count; i++) {
      grid.setY(i, height(sway + grid.getX(i) * contact.scale.x, grid.getZ(i) * contact.scale.z));
    }
    grid.needsUpdate = true;
    if (view.pose === "dead" || view.pose === "sleeping" || view.stance !== null) {
      mesh.geometry = rest;
      return;
    }

    mesh.geometry = shape;
    const n = field.normal(x, z);
    const grade = stride ? Math.atan2(-n.x * stride.dx - n.z * stride.dz, n.y * Math.hypot(stride.dx, stride.dz)) : 0;
    // Pitch about the hips, with a smaller counter-lean on descent. The body carries
    // all the hand and head anchors. Reduced motion still needs grounded feet.
    const lean = stride ? grade * (grade > 0 ? .23 : .14) * stride.envelope : 0;
    const lift = stride ? (.042 + .02 * Math.abs(grade)) * stride.weight : 0;
    body.rotation.x = lean;
    body.position.set(sway, stride ? .017 * stride.weight : 0, -.3 * Math.sin(lean));
    body.updateMatrix();
    inverse.copy(body.matrix).invert();

    for (const { side, sole, centre, leg } of boots) {
      const swinging = stride && side !== stride.support;
      const offset = stride ? (swinging ? stride.swinging : stride.planted) : 0;
      const dx = stride ? stride.dx * offset : 0, dz = stride ? stride.dz * offset : 0;
      const axis = field.normal(x + dx, z + dz);
      // Set the toe nearer the ankle on a steep ascent. A planted boot's
      // anchor and normal stay fixed throughout the support interval.
      const across = c * axis.x - s * axis.z, forward = s * axis.x + c * axis.z;
      const u = centre.x + c * dx - s * dz;
      const v = centre.z + s * dx + c * dz - .108 * Math.max(0, -forward);
      // A heel can rise above a steep slope. Limit ankle pitch and especially
      // sideways roll, so a standing resident's boots still sit under the shins.
      foot.setFromUnitVectors(up, p.set(.4 * across, Math.max(.82, axis.y), .65 * forward).normalize());
      // Angle the entire boot as one piece. Find the lowest translation that clears
      // the terrain at every point of its sole, including across a triangle seam.
      let base = -Infinity;
      for (const point of sole) {
        p.copy(point).sub(centre).applyQuaternion(foot);
        base = Math.max(base, height(u + p.x, v + p.z) - p.y);
      }
      target.set(u, base + (swinging ? lift : 0), v).applyMatrix4(inverse);
      rotation.copy(body.quaternion).invert().multiply(foot);
      for (const { i, weight } of leg) {
        p.fromBufferAttribute(vertices, i).sub(centre).applyQuaternion(rotation).add(target);
        p.lerp(q.fromBufferAttribute(vertices, i), 1 - weight);
        position.setXYZ(i, p.x, p.y, p.z);
        p.fromBufferAttribute(normals, i).applyQuaternion(rotation);
        p.lerp(q.fromBufferAttribute(normals, i), 1 - weight).normalize();
        normal.setXYZ(i, p.x, p.y, p.z);
      }
    }
    for (const attribute of moving) {
      // Offscreen figures can take several steps between actual GPU uploads.
      attribute.clearUpdateRanges();
      for (const { start, count } of spans) attribute.addUpdateRange(start, count);
      attribute.needsUpdate = true;
    }
    return { lean, sway, stride: stride ? -stride.support * lift : 0 };
  }

  return { apply, dispose() { shape.dispose(); patch.dispose(); } };
}
