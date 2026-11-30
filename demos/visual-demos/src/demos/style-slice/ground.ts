// Ground and water for the style slice. The island is flat (the map has no heights); the
// only relief is the bank where land meets the sea, a display edge, not a terrain rule.
// Colours blend between terrain classes so the drawn surface agrees with terrainAt() at
// tile centres.
import * as THREE from "three";
import {
  BEACH_START, COAST_ROCKS, MOSS, ROCKS, SHORE, SPRING, WOODS, hash2, inBlob, islandField, valueNoise,
} from "../../shared/scenario";

const C = (h: string) => new THREE.Color(h);
const GRASS_A = C("#76984a"), GRASS_B = C("#9fb862"), GRASS_C = C("#8aa24f");
const WOODS_FLOOR = C("#55813a");
const MOSS_C = C("#6a8a3e"), MOSS_SPOT = C("#8aa650");
const ROCK_GROUND = C("#a49c88");
const SAND = C("#e8d8aa"), WET_SAND = C("#c4af83");
const LUSH = C("#6f9f45");

const smooth = (a: number, b: number, x: number) => {
  const t = Math.min(1, Math.max(0, (x - a) / (b - a)));
  return t * t * (3 - 2 * t);
};

export function groundHeight(x: number, y: number): number {
  const d = islandField(x, y);
  return -0.42 * smooth(SHORE - 0.035, SHORE + 0.07, d);
}

function groundColor(x: number, y: number, out: THREE.Color): THREE.Color {
  const d = islandField(x, y);
  // Broad meadow patches plus a finer mottle, so the grass is not one flat sheet.
  const n = valueNoise(x * 0.12, y * 0.12, 11);
  const f = valueNoise(x * 0.6, y * 0.6, 14);
  out.copy(GRASS_A).lerp(GRASS_B, smooth(0.3, 0.75, n)).lerp(GRASS_C, smooth(0.55, 0.8, f) * 0.5);
  const w = Math.min(...WOODS.map((b) => inBlob(x, y, b)));
  out.lerp(WOODS_FLOOR, smooth(1.15, 0.9, w) * 0.85);
  const m = inBlob(x, y, MOSS);
  out.lerp(MOSS_C, smooth(1.1, 0.95, m));
  out.lerp(MOSS_SPOT, smooth(1.0, 0.9, m) * smooth(0.55, 0.75, valueNoise(x * 1.6, y * 1.6, 12)) * 0.8);
  const sx = x - (SPRING.x + 0.5), sy = y - (SPRING.y + 0.5);
  out.lerp(LUSH, smooth(1.5, 0.6, Math.hypot(sx, sy)) * 0.7);
  const r = Math.min(inBlob(x, y, ROCKS), d > 0.6 ? inBlob(x, y, COAST_ROCKS) : 9);
  out.lerp(ROCK_GROUND, smooth(1.1, 0.95, r));
  out.lerp(SAND, smooth(BEACH_START - 0.015, BEACH_START + 0.015, d));
  out.lerp(WET_SAND, smooth(SHORE - 0.05, SHORE + 0.01, d));
  const j = (hash2(Math.floor(x * 4), Math.floor(y * 4), 13) - 0.5) * 0.035;
  out.offsetHSL(0, 0, j);
  return out;
}

export function buildGround(): THREE.Mesh {
  const N = 4; // vertices per tile
  const size = 64, seg = size * N;
  const geo = new THREE.PlaneGeometry(size + 8, size + 8, seg + 8 * N, seg + 8 * N);
  geo.rotateX(-Math.PI / 2);
  geo.translate(32, 0, 32);
  const pos = geo.attributes.position as THREE.BufferAttribute;
  const colors = new Float32Array(pos.count * 3);
  const c = new THREE.Color();
  for (let i = 0; i < pos.count; i++) {
    const x = pos.getX(i), y = pos.getZ(i);
    pos.setY(i, groundHeight(x, y));
    groundColor(x, y, c);
    colors.set([c.r, c.g, c.b], i * 3);
  }
  geo.setAttribute("color", new THREE.BufferAttribute(colors, 3));
  geo.computeVertexNormals();
  const mesh = new THREE.Mesh(geo, new THREE.MeshLambertMaterial({ vertexColors: true }));
  mesh.receiveShadow = true;
  return mesh;
}

// ---------------------------------------------------------------------------------------
// Water: depth bands from the island field, a broken foam line at the shore, slow ripples.
// ---------------------------------------------------------------------------------------

const FIELD_MIN = -40, FIELD_SPAN = 144, FIELD_RES = 384;

function fieldTexture(): THREE.DataTexture {
  const data = new Float32Array(FIELD_RES * FIELD_RES);
  for (let j = 0; j < FIELD_RES; j++) {
    for (let i = 0; i < FIELD_RES; i++) {
      const x = FIELD_MIN + (i + 0.5) / FIELD_RES * FIELD_SPAN;
      const y = FIELD_MIN + (j + 0.5) / FIELD_RES * FIELD_SPAN;
      data[j * FIELD_RES + i] = islandField(x, y);
    }
  }
  const tex = new THREE.DataTexture(data, FIELD_RES, FIELD_RES, THREE.RedFormat, THREE.FloatType);
  tex.magFilter = THREE.LinearFilter;
  tex.minFilter = THREE.LinearFilter;
  tex.needsUpdate = true;
  return tex;
}

export function buildWater(): { mesh: THREE.Mesh; tick: (t: number) => void } {
  const geo = new THREE.PlaneGeometry(400, 400, 1, 1);
  geo.rotateX(-Math.PI / 2);
  geo.translate(32, -0.07, 32);
  const uniforms = {
    uField: { value: fieldTexture() },
    uTime: { value: 0 },
    uShore: { value: SHORE },
    uShallow: { value: C("#8fd6c6") },
    uMid: { value: C("#3c9fae") },
    uDeep: { value: C("#1f5c7c") },
    uFoam: { value: C("#f4f1e4") },
  };
  const mat = new THREE.ShaderMaterial({
    uniforms,
    vertexShader: /* glsl */ `
      varying vec2 vXZ;
      void main() {
        vec4 w = modelMatrix * vec4(position, 1.0);
        vXZ = w.xz;
        gl_Position = projectionMatrix * viewMatrix * w;
      }`,
    fragmentShader: /* glsl */ `
      uniform sampler2D uField; uniform float uTime; uniform float uShore;
      uniform vec3 uShallow, uMid, uDeep, uFoam;
      varying vec2 vXZ;
      float h(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
      float n2(vec2 p) {
        vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f);
        return mix(mix(h(i), h(i + vec2(1, 0)), f.x), mix(h(i + vec2(0, 1)), h(i + vec2(1, 1)), f.x), f.y);
      }
      void main() {
        vec2 uv = (vXZ - vec2(${FIELD_MIN.toFixed(1)})) / ${FIELD_SPAN.toFixed(1)};
        float d = texture2D(uField, clamp(uv, 0.0, 1.0)).r;
        if (uv.x < 0.0 || uv.y < 0.0 || uv.x > 1.0 || uv.y > 1.0) d = 3.0;
        float s = d - uShore;
        // Stepped depth bands, softened at their edges (layered washes).
        float b1 = smoothstep(0.08, 0.1, s), b2 = smoothstep(0.24, 0.27, s), b3 = smoothstep(0.5, 0.56, s);
        vec3 col = mix(uShallow, mix(uShallow, uMid, 0.55), b1);
        col = mix(col, uMid, b2);
        col = mix(col, uDeep, b3);
        float r = n2(vXZ * 0.9 + vec2(uTime * 0.05, uTime * 0.03));
        // Broken foam ring at the waterline and a second, thinner one offshore.
        float br = n2(vXZ * 1.7 + uTime * 0.1);
        float foam = (1.0 - smoothstep(0.0, 0.03 + 0.012 * sin(uTime * 0.7 + r * 6.0), s)) * step(0.0, s + 0.02);
        float foam2 = (1.0 - smoothstep(0.0, 0.007, abs(s - 0.05 - 0.01 * sin(uTime * 0.5 + r * 5.0)))) * step(0.42, br);
        col = mix(col, uFoam, clamp(foam * (0.55 + 0.45 * br) + foam2 * 0.55, 0.0, 1.0));
        gl_FragColor = vec4(col, 1.0);
        #include <colorspace_fragment>
      }`,
  });
  const mesh = new THREE.Mesh(geo, mat);
  return { mesh, tick: (t) => { uniforms.uTime.value = t; } };
}
