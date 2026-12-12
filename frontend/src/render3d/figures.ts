import * as THREE from "three";
import { portraitCamera, type MapCamera } from "./camera.ts";
import type { EntityRow } from "../replay/types.ts";
import type { PoseRow } from "./entityRows.ts";
import type { TerrainField } from "./field.ts";
import { figureMaterial } from "./material.ts";
import type { ResidentDesign } from "./residents/identity.ts";
import type { ResidentView } from "./residents/index.ts";
import { slopePose } from "./residents/slope.ts";
import type { Stance } from "./residents/work.ts";

type Standard = THREE.MeshStandardMaterial;
type Face = THREE.Mesh<THREE.BufferGeometry, Standard>;

/** Append a desaturation step to a material: the greyed clay of a dead resident. */
function greyed(material: Standard, key: string) {
  const inner = material.onBeforeCompile;
  material.onBeforeCompile = (shader, renderer) => {
    inner.call(material, shader, renderer);
    shader.fragmentShader = shader.fragmentShader.replace("#include <color_fragment>", `#include <color_fragment>
      diffuseColor.rgb = mix(vec3(dot(diffuseColor.rgb, vec3(.2126, .7152, .0722))), diffuseColor.rgb, .1) * .8 + .08;`);
  };
  material.customProgramCacheKey = () => key;
  return material;
}

/** A soft dark disc. It is data, so the same texture is built without a document. */
function contactTexture() {
  const size = 64, data = new Uint8Array(size * size * 4);
  for (let y = 0; y < size; y++) for (let x = 0; x < size; x++) {
    const r = Math.min(1, Math.hypot(x - 31.5, y - 31.5) / 31.5), fall = (1 - r) * (1 - r) * (1 + 2 * r);
    data.set([52, 40, 38, Math.round(150 * fall)], (x + y * size) * 4);
  }
  const texture = new THREE.DataTexture(data, size, size);
  texture.colorSpace = THREE.SRGBColorSpace;
  texture.magFilter = texture.minFilter = THREE.LinearFilter;
  texture.needsUpdate = true;
  return texture;
}

/** The parts of a figure that take the clay material: everything but the face decal. */
const isClay = (node: THREE.Object3D): node is THREE.Mesh => node instanceof THREE.Mesh && !node.name.endsWith("-face");

/** What a display/0.3 file adds to the figures: the work stances and the library's items. */
export interface WorkKit {
  /** The scene of `clay/poses.glb`: a root `<figure>-<verb>` per stance. */
  poses: THREE.Object3D;
  /** The rows of `clay/poses.record.json`: the hold nodes of each stance, by rule. */
  stances: readonly PoseRow[];
  /** A library sculpt at full detail, by node name. */
  sculpt(node: string): THREE.BufferGeometry;
  /** The sculpt of a held row and the library node with its transform under the hand anchor. */
  carried(row: EntityRow): { node: string; shape: THREE.BufferGeometry; at: THREE.Object3D } | undefined;
}

export interface FigureOptions {
  /** The scene of `clay/residents.glb`: the roots `ella`, `mia`, `ryan` and `neutral`. */
  library: THREE.Object3D;
  /** The apple prop, drawn at the hand anchor for carried fruit. */
  apple: THREE.BufferGeometry;
  /** The stage's clay material: the figures share its look, and the apples use it as it is. */
  clay: THREE.Material;
  field: Pick<TerrainField, "sample"> & ({ hasRelief?: false } | Pick<TerrainField, "hasRelief" | "groundY" | "normal">);
  /** One entry per roster row, in roster order. */
  roster: readonly { id: string; design: ResidentDesign }[];
  /** Present only for a file with entities; without it no view asks for a stance or an item. */
  work?: WorkKit;
}

/**
 * The residents of the map: one clone of a figure root per roster row, posed from the
 * resident model's views. It reads recorded values only through those views.
 */
export function makeFigures({ library, apple, clay, field, roster, work }: FigureOptions) {
  const root = new THREE.Group();
  const live = figureMaterial(clay), dead = greyed(figureMaterial(clay), "clay-figure-grey");
  const shadow = contactTexture();
  const contactMaterial = new THREE.MeshBasicMaterial({ map: shadow, transparent: true, depthWrite: false });
  const contactShape = new THREE.PlaneGeometry(2, 2).rotateX(-Math.PI / 2);
  const owned: THREE.Material[] = [live, dead, contactMaterial];
  const greyFaces = new Map<Standard, Standard>();
  function greyFace(face: Standard) {
    let grey = greyFaces.get(face);
    if (!grey) {
      grey = greyed(face.clone(), "face-grey");
      greyFaces.set(face, grey);
      owned.push(grey);
    }
    return grey;
  }

  /**
   * One clone of a design's root, with the materials of a living and of a dead figure.
   * `root` is the standing figure of residents.glb, or a posed one (`<asset>-<verb>`).
   */
  function cast(design: ResidentDesign, from = library, root: string = design.asset) {
    const body = from.getObjectByName(root)!.clone(true);
    const face = body.getObjectByName(root + "-face") as Face | undefined;
    const paint = face?.material;
    const parts: { mesh: THREE.Mesh; living: THREE.Material }[] = [];
    body.traverse(node => {
      if (!isClay(node)) return;
      node.castShadow = node.receiveShadow = true;
      let living: THREE.Material = live;
      if (node.name === root + "-shirt") {
        // The white-pigment shirt takes the resident's accent through its own material.
        const shirt = figureMaterial(clay);
        shirt.color.set(design.accent);
        owned.push(shirt);
        living = shirt;
      }
      parts.push({ mesh: node, living });
    });
    const bounds = new THREE.Box3().setFromObject(body);
    return {
      body, face, bounds,
      grey(on: boolean) {
        for (const { mesh, living } of parts) mesh.material = on ? dead : living;
        if (face && paint) face.material = on ? greyFace(paint) : paint;
      },
    };
  }

  const figures = roster.map(({ id, design }) => {
    const figure = cast(design);
    figure.grey(false);
    const { body, bounds } = figure;
    const outer = new THREE.Group();
    outer.name = "resident:" + id;
    const hand = body.getObjectByName(design.asset + "-apples-hand")!;
    const apples = [0, 1].map(i => {
      const mesh = new THREE.Mesh(apple, clay);
      mesh.castShadow = mesh.receiveShadow = true;
      mesh.scale.setScalar(0.6);
      mesh.position.set(0.035 * i, -0.06 + 0.1 * i, 0.075 - 0.03 * i);
      hand.add(mesh);
      return mesh;
    });
    // One library item in the hand of the standing figure, when it holds no apple: only
    // a file with entity rows has one to show.
    const item = work ? new THREE.Mesh(apple, clay) : null;
    if (item) {
      item.castShadow = item.receiveShadow = true;
      item.visible = false;
      hand.add(item);
    }
    const contact = new THREE.Mesh(contactShape, contactMaterial);
    contact.position.y = 0.012;
    contact.renderOrder = 1;
    outer.add(body, contact);
    outer.visible = false;
    root.add(outer);
    const standing = body.getObjectByName(design.asset + "-head")!;
    /** The posed bodies of this figure, each cloned when its stance is first shown. */
    const posed = new Map<Stance, ReturnType<typeof pose>>();
    function pose(stance: Stance) {
      const name = design.asset + "-" + stance, made = cast(design, work!.poses, name);
      made.grey(false);
      // Every item a rule of this stance puts in a hand; a view shows one rule's items.
      const holds = work!.stances.find(row => row.node === name)!.holds.map(({ node, mesh, rule }) => {
        const held = new THREE.Mesh(work!.sculpt(mesh), clay);
        held.name = mesh;
        held.castShadow = held.receiveShadow = true;
        made.body.getObjectByName(node)!.add(held);
        return { rule, mesh: held };
      });
      made.body.visible = false;
      outer.add(made.body);
      return { body: made.body, holds, head: made.body.getObjectByName(name + "-head")!,
        canteen: made.body.getObjectByName(name + "-canteen") };
    }
    return {
      id, design, outer, body, contact, apples, item, grey: figure.grey, greyed: false,
      slope: field.hasRelief ? slopePose(body, contact, field) : null,
      motion: undefined as ReturnType<ReturnType<typeof slopePose>["apply"]>, lying: false,
      canteen: body.getObjectByName(design.asset + "-canteen")!,
      standing, head: standing, stance: null as Stance | null,
      pose(stance: Stance) {
        let made = posed.get(stance);
        if (!made) posed.set(stance, made = pose(stance));
        return made;
      },
      posed,
      // Standing height, and how far the back is behind the body's axis, for the lying pose.
      height: bounds.max.y, back: -bounds.min.z,
      box: new THREE.Box3(),
    };
  });
  const byId = new Map(figures.map(f => [f.id, f]));
  const point = new THREE.Vector3();
  let key = "";

  /** The studio of the portrait pass: one more clone per design, alone under its own light. */
  const studio = new THREE.Scene();
  studio.background = new THREE.Color("#efe6d2");
  const keyLight = new THREE.DirectionalLight("#fff1dc", 2.5), fill = new THREE.DirectionalLight("#dce9f7", 0.55);
  const rim = new THREE.DirectionalLight("#fff6e6", 0.9);
  keyLight.position.set(-0.55, 0.8, 1);
  fill.position.set(1, 0.25, 0.7);
  rim.position.set(0.3, 0.6, -1);
  studio.add(new THREE.HemisphereLight("#eef3fb", "#d8c3aa", 1.05), keyLight, fill, rim);
  const sitters = new Map<number, ReturnType<typeof cast> & { paint?: Standard }>();
  function sitter(index: number) {
    let model = sitters.get(index);
    if (!model) {
      const made = cast(roster[index].design);
      // The portrait keeps its own face paint, so its expression never shows on the map.
      let paint: Standard | undefined;
      if (made.face) {
        paint = made.face.material.clone();
        paint.map = made.face.material.map!.clone();
        owned.push(paint);
      }
      made.body.traverse(node => { if (node.name.endsWith("-canteen")) node.visible = false; });
      model = { ...made, paint };
      sitters.set(index, model);
      studio.add(made.body);
    }
    return model;
  }

  return {
    root,
    /**
     * Pose the figures from one sample of the resident model. Returns true when anything
     * the sun's shadow depends on changed since the last call.
     */
    apply(views: readonly ResidentView[]) {
      const shown = new Set<string>();
      let next = "";
      for (const view of views) {
        const f = byId.get(view.id)!;
        shown.add(view.id);
        const { x, z } = view.position;
        const ground = field.hasRelief ? field.groundY(x, z) : field.sample(x, z).y;
        const lying = view.pose === "sleeping" || view.pose === "dead";
        f.outer.position.set(x, ground, z);
        f.outer.rotation.y = view.yaw;
        // Lying: the body turns onto its back, its length centred on the pose position.
        f.body.rotation.x = lying ? -Math.PI / 2 : 0;
        f.body.position.set(0, lying ? f.back : view.bob, lying ? f.height / 2 : 0);
        f.contact.scale.set(lying ? 0.3 : 0.27, 1, lying ? 0.58 : 0.2);
        f.lying = lying;
        f.motion = f.slope?.apply(view, ground);
        f.apples.forEach((mesh, i) => { mesh.visible = i < view.handApples; });
        f.canteen.visible = view.canteenServings !== null;
        if (f.greyed !== view.greyed) {
          f.greyed = view.greyed;
          f.grey(view.greyed);
        }
        // A stance replaces the standing body; its hands show the items of the view's rule.
        const stance = view.stance === null ? undefined : f.pose(view.stance);
        for (const other of f.posed.values()) other.body.visible = other === stance;
        f.body.visible = !stance;
        f.stance = view.stance;
        f.head = stance?.head ?? f.standing;
        if (stance) {
          for (const hold of stance.holds) hold.mesh.visible = hold.rule === view.rule;
          // Only `gather` keeps a hand for the flask; no stance shows apples.
          if (stance.canteen) stance.canteen.visible = view.canteenServings !== null;
        }
        const carried = view.carried && view.handApples === 0 ? work!.carried(view.carried) : undefined;
        if (f.item) f.item.visible = carried !== undefined;
        if (f.item && carried) {
          f.item.name = carried.node;
          f.item.geometry = carried.shape;
          f.item.position.copy(carried.at.position);
          f.item.quaternion.copy(carried.at.quaternion);
          f.item.scale.copy(carried.at.scale);
        }
        f.outer.updateMatrixWorld(true);
        const r = view.footprint.radius;
        f.box.min.set(view.footprint.x - r, ground - 0.3, view.footprint.z - r);
        f.box.max.set(view.footprint.x + r, ground + 1.3, view.footprint.z + r);
        next += [view.id, x.toFixed(3), z.toFixed(3), view.yaw.toFixed(3), view.bob.toFixed(3), view.pose,
          view.handApples, view.canteenServings !== null, view.greyed, view.stance, view.rule,
          carried ? view.carried!.id : "", f.motion?.stride, f.motion?.lean].join() + ";";
      }
      for (const f of figures) f.outer.visible = shown.has(f.id);
      const changed = next !== key;
      key = next;
      return changed;
    },
    /** World boxes of the displayed bodies, for scatter fading. */
    boxes: () => figures.filter(f => f.outer.visible).map(f => f.box),
    /** Each displayed figure's head on the stage, after its pose, also when lying down. */
    heads(rig: MapCamera) {
      return figures.filter(f => f.outer.visible).map(f => {
        f.head.getWorldPosition(point);
        return { id: f.id, ...rig.project(point.x, point.y, point.z) };
      });
    },
    /** What the scene shows, for captures and browser checks. */
    describe() {
      return figures.filter(f => f.outer.visible).map(f => ({
        id: f.id, asset: f.design.asset,
        x: f.outer.position.x, y: f.outer.position.y, z: f.outer.position.z, yaw: f.outer.rotation.y,
        lying: f.lying, lift: f.body.position.y, greyed: f.greyed, ...f.motion,
        apples: f.apples.filter(mesh => mesh.visible).length, canteen: f.canteen.visible,
        contact: [f.contact.scale.x, f.contact.scale.z],
        // The work stance on show, the library meshes in its hands, and the standing hand's item.
        stance: f.stance,
        holds: f.stance === null ? [] : f.pose(f.stance).holds.filter(hold => hold.mesh.visible).map(hold => hold.mesh.name),
        item: f.item?.visible ? f.item.name : null,
      }));
    },
    /**
     * The isolated portrait scene with only this roster row's figure, wearing the given
     * expression cell (0 calm, 1 happy, 2 hungry, 3 tired, 4 worried).
     */
    portrait(index: number, expression: number, grey: boolean, aspect: number, tight: boolean) {
      const model = sitter(index);
      for (const [other, { body }] of sitters) body.visible = other === index;
      model.grey(grey);
      if (model.face && model.paint) {
        const paint = grey ? greyFace(model.paint) : model.paint;
        // One atlas row of five cells: the cell is a shift of U by a fifth per step.
        paint.map!.offset.x = expression / 5;
        model.face.material = paint;
      }
      const head = model.body.getObjectByName(roster[index].design.asset + "-head")!.position;
      const centre = new THREE.Vector3(0, head.y - (tight ? 0.01 : 0.06), 0.02);
      return { scene: studio, camera: portraitCamera(aspect, centre, tight ? 0.5 : 0.66) };
    },
    dispose() {
      owned.forEach(material => material.dispose());
      for (const { paint } of sitters.values()) paint?.map?.dispose();
      shadow.dispose();
      contactShape.dispose();
      for (const f of figures) f.slope?.dispose();
    },
  };
}
export type Figures = ReturnType<typeof makeFigures>;
