// Read the three original placement functions. All positions are in their native tile frames.
import * as T from "three";
import { clayMaterial } from "../../../src/render3d/material.ts";
import { coveLayout, MARGIN, SEED } from "../../../src/kits/lands/coveLayout.ts";
import { inlay } from "../../../src/kits/lands/coveSurface.ts";
import { joined, turnAngle, type Catalogue } from "../../../src/kits/lands/layout.ts";
import { groundOf, riverCovers } from "../../../src/kits/village/ground.ts";
import { villageScene } from "../../../src/kits/village/layout.ts";
import { streetScene } from "../../../src/kits/town/street.ts";
import type { KitRow } from "../../../src/kits/town/sets.ts";
import type { VillageRow } from "../../../src/kits/village/rows.ts";
import type { Lod } from "../../../src/kits/quality/stage.ts";
import { model, type Light, type Site, type Stock } from "./instances.ts";

export type Board = "cove" | "village" | "street" | "studio";
export interface Place { name: string; source: string; matrix: T.Matrix4; casts: boolean }
export interface Plate { board: Board; lod: Lod; light: Light; subject?: string; variant: string;
  count?: number; roster?: string[]; instanced?: boolean; target?: number[]; focus?: string }

const suffix = { close: "", mid: "_mid", map: "_map" };
const folder = "/specimens/clay/";
const read = async <A>(id: string): Promise<A> => (await fetch(folder + id + ".catalogue.json")).json();
const at = (x: number, y: number, z: number, angle = 0, scale = 1) =>
  new T.Matrix4().makeRotationY(angle).scale(new T.Vector3().setScalar(scale)).setPosition(x, y, z);

// Each batch may dress its own fixture. No task has to edit a shared list of files.
export interface Layout {
  set: Plate; kit: Stock; origin: T.Vector3; places: Place[]; library: T.Group;
  root: T.Group; clay: T.MeshStandardMaterial; finishes: Map<string, T.Material>;
}
type Fixture = { prepare: (layout: Layout) => void | Promise<void> };
const extras = import.meta.glob<Fixture>("../*/fixture.ts");

export async function boards(ids: string[]) {
  const layers = await Promise.all(ids.flatMap(id => {
    const url = "../" + id + "/fixture.ts";
    return url in extras ? [extras[url]()] : [];
  }));
  const [lands, land, village, town, figures] = await Promise.all([read<Catalogue>("lands"),
    read<Catalogue>("biomes"), read<VillageRow[]>("village"), read<KitRow[]>("town"), model("/clay/residents.glb")]);
  const library = new T.Group();
  for (const id of ["village", "town", "lands", "biomes"]) {
    library.add((await model(folder + id + ".glb")).scene);
  }
  const plain = clayMaterial();
  const clays = new Map<boolean, T.MeshStandardMaterial>();
  function beach(night: boolean) {
    if (!clays.has(night)) {
      const clay = clayMaterial();
      inlay({ kit: library, clay } as Parameters<typeof inlay>[0], SEED, night);
      clays.set(night, clay);
    }
    return clays.get(night)!;
  }
  const cove = coveLayout(joined(lands, land));
  const level = (name: string) => land.covers.find(row => row.cover === name)!.level;
  const rooms = villageScene({ town, village, land }, SEED);
  const lanes = streetScene(town, SEED);

  function resident(root: T.Group, id: string, matrix: T.Matrix4) {
    const person = figures.scene.getObjectByName(id)!.clone(true);
    person.applyMatrix4(matrix);
    person.traverse(node => {
      if (node.name.endsWith("-canteen")) node.visible = false;
      if (!(node instanceof T.Mesh)) return;
      if (node.name.endsWith("-face")) {
        node.material.map.generateMipmaps = false;
        node.material.map.minFilter = T.LinearFilter;
      } else node.castShadow = node.receiveShadow = true;
    });
    root.add(person);
  }

  const floor = new T.PlaneGeometry(250, 250);
  const putty = new T.MeshStandardMaterial({ color: new T.Color(.48, .445, .39), roughness: .86 });
  async function build(set: Plate, kit: Stock) {
    const { board, lod, light, subject, variant, count = 1 } = set;
    const root = new T.Group(), places: Place[] = [];
    const origin = new T.Vector3();
    const clay = board === "cove" ? beach(light === "night") : plain;
    function add(name: string, matrix: T.Matrix4, casts = true, source = name) {
      places.push({ name, source, matrix, casts });
    }
    if (board === "cove") {
      const lot = cove.grass.find(p => p.node === "shore_cottage")!;
      const grass = level("grass") - .004;
      for (const [layer, y, cast] of [[cove.ground, 0, false], [cove.grass, grass, true],
        [cove.sand, level("sand") - .005, true], [cove.reef, level("shallows") - .004, true]] as const) {
        for (const p of layer) {
          const angle = turnAngle(p.turn);
          const name = p.node === "shore_cottage" && p !== lot ? "rear_cottage" : p.node;
          add(name, at(p.x, y, p.z, angle, p.scale), cast, p.node);
          if (light !== "night" || !["harbour_beacon", "shore_cottage"].includes(p.node)) continue;
          const tower = p.node === "harbour_beacon";
          const lamp = new T.PointLight(0xffb45f, tower ? 3.6 : 2.3, tower ? 4.5 : 3.6);
          const reach = tower ? .86 : 1.53;
          lamp.position.set(p.x + reach * Math.sin(angle), tower ? 3.34 : 1.02, p.z + reach * Math.cos(angle));
          root.add(lamp);
        }
      }
      resident(root, "ella", at(lot.x + 2.52, grass, lot.z + 1.12));
      resident(root, "hana", at(MARGIN + 10.59, 0, MARGIN + 10.65));
      origin.set(MARGIN + 8.93, -.56, MARGIN + 8.24);
    } else if (board === "village" || board === "street") {
      const villageView = board === "village";
      const pieces = villageView ? rooms.pieces : lanes.placements.map(([node, x, y, z, turn]) => ({ node, x, y, z, turn }));
      for (const p of pieces) add(p.node, at(p.x, p.z, -p.y, T.MathUtils.degToRad(p.turn)));
      for (const p of (villageView ? rooms : lanes).residents) {
        resident(root, p.asset, at(p.x, p.z, -p.y, T.MathUtils.degToRad(p.turn)));
      }
      const covers = riverCovers(46, 38, (x, z) =>
        x < 3 || z < 3 || x >= 43 || z >= 35 || (villageView && rooms.water.some(([x0, y0, x1, y1]) =>
          x - 23 >= x0 && x - 23 < x1 && 18 - z >= y0 && 18 - z < y1)));
      for (const p of groundOf(covers, 5, land)) add(p.node, at(p.x - 23, 0, p.z - 19, turnAngle(p.quarters)), false);
      origin.set(0, 0, 0);
    } else {
      const ground = new T.Mesh(floor, putty);
      ground.rotation.x = -Math.PI / 2;
      ground.position.y = -.001;
      ground.receiveShadow = true;
      root.add(ground);
      resident(root, "ella", at(2.52, 0, 1.12));
      const cols = count === 1 ? 1 : count === 12 ? 4 : 8;
      const names = set.roster ?? [subject!];
      for (let i = 0; i < count; ++i) {
        const name = names[i % names.length];
        const source = kit.catalogue.get(name)!.source;
        const pitch = set.roster ? 5.35 : 4;
        add(name, at((i % cols - (cols - 1) / 2) * pitch, 0,
          (Math.floor(i / cols) - (count / cols - 1) / 2) * (set.roster ? 4.25 : 3.5)), true, source);
      }
    }
    const finishes = new Map<string, T.Material>();
    for (const layer of layers) await layer.prepare({ set, kit, origin, places, library, root, clay, finishes });
    if (subject && board !== "studio") {
      const focus = places.find(p => p.name === subject)!;
      origin.setFromMatrixPosition(focus.matrix);
    }
    if (set.target) origin.fromArray(set.target);
    // An optional study keeps a selected building at Close over Mid surroundings.
    // Ordinary comparison plates still force the requested stop on every lot.
    const original = new Map<string, Array<Place & { detail: Lod }>>(), sites: Site[] = [];
    for (const place of places) {
      const { name, source, matrix } = place;
      const detail = !set.focus || lod !== "close" || name === set.focus ? lod : "mid";
      if (variant === "hq04" && name === "shore_cottage") {
        const piece = (await model("/specimens/quality/hq04/" + lod + ".glb")).scene.clone(true);
        piece.traverse(child => { if (child instanceof T.Mesh) child.castShadow = child.receiveShadow = true; });
        piece.applyMatrix4(matrix);
        root.add(piece);
      } else if (variant !== "original" && variant !== "hq04" && kit.catalogue.has(name)) {
        sites.push({ lot: name, matrix, lod: detail });
      } else {
        // Partition terrain for camera culling. Only the foreground meshes cast shadows.
        const p = new T.Vector3().setFromMatrixPosition(matrix);
        const key = [source, detail, place.casts, ...(!place.casts && lod !== "map" ?
          [Math.floor(p.x / 6), Math.floor(p.z / 6)] : [])].join("/");
        if (!original.has(key)) original.set(key, []);
        original.get(key)!.push({ ...place, detail });
      }
    }
    for (const items of original.values()) {
      const { source, casts, detail } = items[0];
      const ref = (library.getObjectByName(source + suffix[detail]) ?? library.getObjectByName(source)) as T.Mesh;
      const mesh = new T.InstancedMesh(ref.geometry, finishes.get(source) ?? clay, items.length);
      mesh.name = source;
      items.forEach((p, i) => mesh.setMatrixAt(i, p.matrix));
      mesh.receiveShadow = true;
      mesh.castShadow = casts;
      mesh.computeBoundingSphere();
      root.add(mesh);
    }
    const parts = await kit.place(root, sites, light, set.instanced);
    return { root, origin, parts, look: clay.userData.look };
  }
  return build;
}
