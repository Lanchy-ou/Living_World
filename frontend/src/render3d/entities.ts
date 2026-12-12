import * as THREE from "three";
import type { EntityRow } from "../replay/types.ts";
import type { Distance } from "./description.ts";
import { word, type LibraryCatalogue, type Sculpt } from "./entityRows.ts";
import { YAW, type TerrainField } from "./field.ts";
import { fireMaterial } from "./material.ts";
import { makePropBatches } from "./instances.ts";
import type { ShelterBeds } from "./residents/work.ts";

const suffix = { Island: "_map", Mid: "_mid", Close: "" } as const;
const polar = (radius: number, degrees: number) =>
  ({ x: radius * Math.sin(degrees * Math.PI / 180), z: radius * Math.cos(degrees * Math.PI / 180) });
/**
 * Where the item stacks of one tile lie, as offsets from the tile centre. The ring leaves
 * the middle to a resident and keeps off the 0.2 places of a fruit pile and the canteen.
 * On a tile with a deposit or a structure the stacks lie along its camera-side edge.
 */
const OPEN = [225, 140, 10, 62, 180, 330].map(angle => polar(0.34, angle));
const BESIDE = [20, 340, 58, 302, 92, 268].map(angle => polar(0.46, angle));
/** Fire light at full night (candela, tiles): a burning fire and its embers. */
const GLOW = { burning: { intensity: 2.0, reach: 4.6, height: 0.62, colour: "#FF9B4E" },
  embers: { intensity: 0.2, reach: 1.8, height: 0.3, colour: "#E8703A" } } as const;
/** The stage lights at most this many fires: the count is fixed so no shader is rebuilt. */
const FIRE_LIGHTS = 2;

/** A plain clay peg for a row the library has no sculpt for: seen, and nothing guessed. */
function markerShape() {
  const profile = [[0, 0], [0.085, 0], [0.095, 0.02], [0.06, 0.07], [0.045, 0.15], [0.07, 0.2], [0.075, 0.245],
    [0.05, 0.29], [0, 0.3]].map(([x, y]) => new THREE.Vector2(x, y));
  const shape = new THREE.LatheGeometry(profile, 14);
  const count = shape.getAttribute("position").count, colour = new Float32Array(count * 3);
  // Unpigmented clay: a pale warm grey, in linear values like the baked pigments.
  for (let i = 0; i < count; i++) colour.set([0.52, 0.49, 0.44], i * 3);
  shape.setAttribute("color", new THREE.BufferAttribute(colour, 3));
  shape.setAttribute("_glaze", new THREE.BufferAttribute(new Float32Array(count), 1));
  return shape;
}

export interface EntityLayerOptions {
  /** The scene of `clay/library.glb`. */
  library: THREE.Object3D;
  catalogue: LibraryCatalogue;
  /** The stage's clay material. */
  clay: THREE.Material;
  field: Pick<TerrainField, "sample">;
  instancing?: boolean;
}

/** The sleeper slots of the library's shelter, read from the nodes its catalogue row names. */
export function shelterBeds(library: THREE.Object3D, catalogue: LibraryCatalogue): ShelterBeds {
  const { node, slots } = catalogue.beds;
  return Array.from({ length: slots }, (_, more) => Array.from({ length: more + 1 }, (_, i) => {
    const { position, quaternion } = library.getObjectByName(`${node}_${more + 1}_slot_${i}`)!;
    // A slot turns about the vertical only.
    return { u: position.x, v: position.z, turn: 2 * Math.atan2(quaternion.y, quaternion.w) };
  }));
}

/**
 * The pack entities of a display/0.3 frame on the map: each row that lies on a tile, drawn
 * with the library sculpt its recorded words name. Rows held by a resident are drawn by the
 * figures; rows inside a process show only through that process's stage (spec §5).
 */
export function makeEntityLayer({ library, catalogue, clay, field, instancing = false }: EntityLayerOptions) {
  const root = new THREE.Group();
  root.name = "entities";
  const models = makePropBatches(root, instancing);
  const shape = (name: string) => (library.getObjectByName(name) as THREE.Mesh | undefined)?.geometry;
  const marker = markerShape();
  const fire = fireMaterial(clay);
  const lights = Array.from({ length: FIRE_LIGHTS }, () => {
    // No shadow: the sun's map stays the only one.
    const light = new THREE.PointLight("#FF9B4E", 0, 4, 2);
    root.add(light);
    return light;
  });

  interface Piece { id: string; node: string | null; mesh: THREE.Mesh; box?: THREE.Box3 }
  interface Fire { id: string; state: "burning" | "embers"; x: number; y: number; z: number }
  let pieces: Piece[] = [], fires: Fire[] = [], shown: { id: string; node: string | null; copies: number; x: number; z: number }[] = [];
  let level: Distance = "Island", key = "";

  function dress(piece: Piece) {
    if (piece.node !== null) piece.mesh.geometry = shape(piece.node + suffix[level]) ?? shape(piece.node)!;
  }
  function stand(id: string, node: string | null, lit: boolean, x: number, z: number) {
    const mesh = new THREE.Mesh(node === null ? marker : shape(node)!, lit ? fire : clay);
    mesh.castShadow = mesh.receiveShadow = true;
    mesh.position.set(x, field.sample(x, z).y, z);
    // A sculpt faces the map camera as it was made.
    mesh.rotation.y = YAW;
    models.source.add(mesh);
    const piece: Piece = { id, node, mesh };
    dress(piece);
    pieces.push(piece);
    return piece;
  }

  function light(day: number) {
    const night = 1 - day;
    // The painted flames and coals give off their own light after dark.
    fire.userData.glow.value = 0.12 + 0.88 * night;
    // Burning fires first; a frame with more fires than lights leaves the last ones unlit.
    const lit = [...fires].sort((a, b) => Number(b.state === "burning") - Number(a.state === "burning"));
    lights.forEach((lamp, i) => {
      const source = lit[i];
      if (!source) { lamp.intensity = 0; return; }
      const glow = GLOW[source.state];
      lamp.color.set(glow.colour);
      lamp.intensity = glow.intensity * night;
      lamp.distance = glow.reach;
      lamp.position.set(source.x, source.y + glow.height, source.z);
    });
  }

  return {
    root,
    /**
     * Show one frame's rows under the given daylight (0 night, 1 day). Returns true when
     * what stands on the map changed, so the sun's shadow map is drawn again.
     */
    update(rows: readonly EntityRow[], day: number) {
      const inside = new Map<string, number>();
      for (const row of rows) if (row.where.kind === "in") inside.set(row.where.id, (inside.get(row.where.id) ?? 0) + 1);
      const tiles = new Map<string, { row: EntityRow; sculpt: Sculpt }[]>();
      for (const row of rows) {
        if (row.where.kind !== "tile") continue;
        const tile = tiles.get(row.where.id) ?? [];
        tiles.set(row.where.id, tile);
        tile.push({ row, sculpt: catalogue.sculpt(row, inside.get(row.id) ?? 0) });
      }
      const plan: { row: EntityRow; sculpt: Sculpt; x: number; z: number }[] = [];
      for (const tile of tiles.values()) {
        const big = tile.some(({ sculpt }) => sculpt.kind === "site"), slots = big ? BESIDE : OPEN;
        let small = 0;
        for (const { row, sculpt } of tile) {
          const cx = row.position.x + 0.5, cz = row.position.y + 0.5;
          if (sculpt.kind === "site") { plan.push({ row, sculpt, x: cx, z: cz }); continue; }
          // A second lap of the ring lies closer in.
          const slot = slots[small % slots.length], lap = 1 - 0.4 * Math.floor(small / slots.length);
          small++;
          plan.push({ row, sculpt, x: cx + lap * slot.x, z: cz + lap * slot.z });
        }
      }
      const next = JSON.stringify(plan.map(({ row, sculpt, x, z }) => [row.id, sculpt, x, z]));
      const changed = next !== key;
      if (changed) {
        key = next;
        for (const { mesh } of pieces) mesh.removeFromParent();
        pieces = [];
        fires = [];
        shown = [];
        for (const { row, sculpt, x, z } of plan) {
          if (sculpt.kind === "stack") {
            const slots = library.getObjectByName(sculpt.pile)!.children;
            for (let i = 0; i < sculpt.copies; i++) {
              const { mesh } = stand(row.id, sculpt.node, false, x, z);
              if (sculpt.copies > 1) {
                // The slot transforms are in the pile's frame, which faces the camera too.
                const slot = slots[i], offset = slot.position.clone().applyAxisAngle(THREE.Object3D.DEFAULT_UP, YAW);
                mesh.position.add(offset);
                mesh.quaternion.multiply(slot.quaternion);
              }
            }
            shown.push({ id: row.id, node: sculpt.node, copies: sculpt.copies, x, z });
            continue;
          }
          // A row with a fire word is a fire: its flames and coals take the glowing clay.
          const state = sculpt.kind === "site" && word(row, "fire_state") !== undefined ? sculpt.state : "";
          const piece = stand(row.id, sculpt.kind === "site" ? sculpt.node : null, state !== "", x, z);
          const y = piece.mesh.position.y;
          if (sculpt.kind === "site") {
            // Scatter that would stand in a deposit or a structure makes room for it.
            piece.box = new THREE.Box3(new THREE.Vector3(x - 0.4, y - 0.3, z - 0.4), new THREE.Vector3(x + 0.4, y + 1, z + 0.4));
          }
          if (state === "burning" || state === "embers") fires.push({ id: row.id, state, x, y, z });
          shown.push({ id: row.id, node: piece.node, copies: 1, x, z });
        }
        models.sync();
      }
      light(day);
      return changed;
    },
    /** Follow the camera stop: the `_map` and `_mid` copies where a sculpt has them. */
    setLevel(next: Distance) {
      if (next === level) return false;
      level = next;
      pieces.forEach(dress);
      models.sync();
      return true;
    },
    /** World boxes of the deposits and structures, for scatter fading. */
    boxes: () => pieces.flatMap(piece => piece.box ? [piece.box] : []),
    /** What stands on the map, for captures and browser checks. A null node is the marker. */
    describe: () => ({
      pieces: shown,
      lights: lights.map(lamp => ({ intensity: lamp.intensity, x: lamp.position.x, z: lamp.position.z })),
      glow: fire.userData.glow.value as number,
    }),
    dispose() {
      models.dispose();
      marker.dispose();
      fire.dispose();
    },
  };
}
export type EntityLayer = ReturnType<typeof makeEntityLayer>;
