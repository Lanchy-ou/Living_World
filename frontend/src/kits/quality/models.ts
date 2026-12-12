import * as T from "three";
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";
import { coveLayout, MARGIN, SEED } from "../lands/coveLayout.ts";
import { inlay } from "../lands/coveSurface.ts";
import { joined, turnAngle, type Catalogue, type Placement } from "../lands/layout.ts";
import { distance, type Settings } from "./stage.ts";
import { readModels, type Manifest } from "./manifest.ts";
import { clayMaterial } from "../../render3d/material.ts";
import rig from "./rig.json";

export let models: ReturnType<typeof readModels>;
export function register(files: Record<string, Manifest>, assets: string[]) {
  models = readModels(files, assets, location.href);
}

const loader = new GLTFLoader();
const load = async (file: string) => (await loader.loadAsync(file)).scene;

async function cove(root: T.Group, clay: T.MeshStandardMaterial, s: Settings, reference?: T.Group) {
  const { files, lands: terrain, first: roundOne, harbour } = document.body.dataset as Record<string, string>;
  const kitFile = (name: string) => files + name;
  const catalogue = async (name: string) => (await fetch(kitFile(name + ".catalogue.json"))).json() as Promise<Catalogue>;
  const [lands, first, kit, ground, port] = await Promise.all([catalogue(terrain), catalogue(roundOne),
    load(kitFile(terrain + ".glb")), load(kitFile(roundOne + ".glb")), load(kitFile(harbour + ".glb"))]);
  kit.add(...ground.children, ...port.children);
  const board = coveLayout(joined(lands, first));
  const lot = board.grass.find(p => p.node === "shore_cottage")!;
  const level = (cover: string) => first.covers.find(row => row.cover === cover)!.level;
  const grass = level("grass") - 0.004;
  // Tag the front reference for the same illuminated panes as the rear lot.
  // build() moves it back out of the library when placing the house.
  if (reference) kit.add(reference);
  // inlay only uses the mesh library and the clay shader from the kit stage.
  inlay({ kit, clay } as Parameters<typeof inlay>[0], SEED, s.light === "night");
  const suffix = { close: "", mid: "_mid", map: "_map" }[distance(s.view)];
  function layer(places: Placement[], y: number, cast: boolean) {
    const groups = new Map<string, Placement[]>();
    for (const p of places) {
      if (!groups.has(p.node)) groups.set(p.node, []);
      groups.get(p.node)!.push(p);
    }
    for (const [node, batch] of groups) {
      const source = (kit.getObjectByName(node + suffix) ?? kit.getObjectByName(node)) as T.Mesh;
      const mesh = new T.InstancedMesh(source.geometry, clay, batch.length);
      mesh.castShadow = cast;
      mesh.receiveShadow = true;
      batch.forEach(({ x, z, turn, scale }, i) => {
        mesh.setMatrixAt(i, new T.Matrix4().makeRotationY(turnAngle(turn))
          .scale(new T.Vector3().setScalar(scale)).setPosition(x, y, z));
      });
      root.add(mesh);
    }
  }
  layer(board.ground, 0, false);
  layer(board.grass.filter(p => p !== lot), grass, true);
  layer(board.reef, level("shallows") - 0.004, true);
  layer(board.sand, level("sand") - 0.005, true);
  if (s.light === "night") {
    for (const piece of board.grass) {
      const tower = piece.node === "harbour_beacon";
      if (!tower && piece.node !== "shore_cottage") continue;
      const lamp = new T.PointLight(0xffb45f, tower ? 3.6 : 2.3, tower ? 4.5 : 3.6);
      const angle = turnAngle(piece.turn), reach = tower ? 0.86 : 1.53;
      lamp.position.set(piece.x + reach * Math.sin(angle), tower ? 3.34 : 1.02, piece.z + reach * Math.cos(angle));
      root.add(lamp);
    }
  }
  return new T.Vector3(lot.x, grass, lot.z);
}

async function house(s: Settings, model: typeof models[number], clay?: T.MeshStandardMaterial) {
  const lod = s.lod === "auto" ? distance(s.view) : s.lod;
  const stop = model.stops[lod];
  const url = new URL(stop.file, model.base);
  const start = performance.now();
  const response = await fetch(url);
  const bytes = await response.arrayBuffer();
  const { scene } = await loader.parseAsync(bytes, new URL(".", url).href);
  const loadMs = performance.now() - start;
  const grey = new T.MeshStandardMaterial({ color: new T.Color(0.52, 0.52, 0.52),
    roughness: 0.86, side: T.DoubleSide, polygonOffset: true, polygonOffsetFactor: 1, polygonOffsetUnits: 1 });
  const line = new T.MeshBasicMaterial({ color: 0x223040, wireframe: true });
  const wires: [T.Mesh, T.Mesh][] = [];
  scene.traverse(obj => {
    if (!(obj instanceof T.Mesh)) return;
    obj.castShadow = obj.receiveShadow = true;
    if (s.mode !== "material") obj.material = grey;
    else if (clay) obj.material = clay;
    if (s.mode === "wire") {
      const edges = obj.clone(false);
      edges.material = line;
      edges.castShadow = edges.receiveShadow = false;
      wires.push([obj, edges]);
    }
  });
  for (const [mesh, edges] of wires) mesh.parent!.add(edges);
  return { scene, data: { lod, glbBytes: bytes.byteLength, loadMs, modelTriangles: stop.triangles } };
}

export async function build(s: Settings) {
  const entry = models.find(m => m.id === s.id);
  if (!entry) throw Error("Unknown candidate " + s.id);
  const root = new T.Group();
  const reference = entry.watchClay && s.mode === "material";
  const clay = reference || s.context === "cove" ? clayMaterial() : undefined;
  const [model, residents] = await Promise.all([house(s, entry, reference ? clay : undefined), load("/clay/residents.glb")]);
  const origin = s.context === "cove" ? await cove(root, clay!, s, reference ? model.scene : undefined) : new T.Vector3();
  if (s.context === "studio") {
    const floor = new T.Mesh(new T.PlaneGeometry(250, 250),
      new T.MeshStandardMaterial({ color: new T.Color(0.48, 0.445, 0.39), roughness: 0.86 }));
    floor.rotation.x = -Math.PI / 2;
    floor.position.y = -0.001;
    floor.receiveShadow = true;
    root.add(floor);
  }
  function resident(id: string, at: T.Vector3) {
    const person = residents.getObjectByName(id)!;
    person.position.copy(at);
    // The small alpha decal varied by one RGB step across GPU mip builds at Mid.
    // Sample the original artwork directly, on both sides of the comparison.
    const face = person.getObjectByName(id + "-face") as T.Mesh<T.BufferGeometry, T.MeshStandardMaterial>;
    const paint = face.material.map!;
    paint.generateMipmaps = false;
    paint.minFilter = T.LinearFilter;
    person.traverse(node => {
      if (node.name.endsWith("-canteen")) node.visible = false;
      if (node instanceof T.Mesh && !node.name.endsWith("-face")) node.castShadow = node.receiveShadow = true;
    });
    root.add(person);
  }
  resident("ella", new T.Vector3().fromArray(rig.ella).add(origin));
  if (s.context === "cove") resident("hana", new T.Vector3(MARGIN + 10.59, 0, MARGIN + 10.65));
  const cols = s.count === 1 ? 1 : s.count === 12 ? 4 : 8;
  for (let i = 0; i < s.count; i++) {
    const copy = new T.Group();
    copy.add(i ? model.scene.clone(true) : model.scene);
    copy.position.set((i % cols - (cols - 1) / 2) * 4, 0,
      (Math.floor(i / cols) - (s.count / cols - 1) / 2) * 3.5).add(origin);
    root.add(copy);
  }
  return { root, origin, look: clay?.userData.look, data: model.data };
}
