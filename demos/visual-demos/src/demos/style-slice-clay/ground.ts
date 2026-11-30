import * as THREE from "three";
import {
  BEACH_START, COAST_ROCKS, MAP_H, MAP_W, MOSS, ROCKS, SHORE, WOODS,
  inBlob, islandField, terrainAt, valueNoise, type Blob, type Terrain,
} from "../../shared/scenario";
import { clayMaterial } from "./clay";

const smooth = THREE.MathUtils.smoothstep;
const meadow = new THREE.Color("#8FA575"), stone = new THREE.Color("#94898B");
const pigment: Record<Terrain, THREE.Color> = {
  grass: meadow, woods: new THREE.Color("#4F6551"), damp_moss: new THREE.Color("#587958"), rock: stone,
  spring: new THREE.Color("#6F9580"), cave: stone, fruit_tree: meadow,
  beach: new THREE.Color("#E8CFA6"), sea: new THREE.Color("#BB9D7A"),
};
const ochre = new THREE.Color("#BB906F");

// Signed distances are positive on the painted side and measured in approximate tiles.
const feather = 0.62;
const coastScale = 22;
type Distance = (x: number, z: number, island: number) => number;

function blobDistance(blob: Blob, x: number, z: number): number {
  return (1 - inBlob(x, z, blob)) * Math.min(blob.rx, blob.ry);
}

function layer(ink: THREE.Color, distance: Distance) {
  // A fixture centre close to an outline must still receive pure pigment. Move that
  // outline locally, spreading the displacement across the neighbouring samples.
  const shifts = Array.from({length: MAP_H}, (_, tz) => Array.from({length: MAP_W}, (_, tx) => {
    const x = tx + 0.5, z = tz + 0.5;
    const d = distance(x, z, islandField(x, z));
    return Math.sign(d) * Math.max(0, feather - Math.abs(d));
  }));
  const shift = (x: number, z: number) => shifts[z]?.[x] ?? 0;
  function weight(x: number, z: number, island: number): number {
    const tx = Math.floor(x - 0.5), tz = Math.floor(z - 0.5);
    const u = x - tx - 0.5, v = z - tz - 0.5;
    const near = THREE.MathUtils.lerp(shift(tx, tz), shift(tx + 1, tz), u);
    const far = THREE.MathUtils.lerp(shift(tx, tz + 1), shift(tx + 1, tz + 1), u);
    const d = distance(x, z, island) + THREE.MathUtils.lerp(near, far, v);
    return smooth(d, -feather, feather);
  }
  return {ink, weight};
}

// Paint in the fixture's overlap order, following its contours between samples.
const layers = [
  ...WOODS.map(blob => layer(pigment.woods, (x, z) => blobDistance(blob, x, z))),
  layer(pigment.damp_moss, (x, z) => blobDistance(MOSS, x, z)),
  layer(stone, (x, z) => blobDistance(ROCKS, x, z)),
  layer(pigment.beach, (_x, _z, island) => (island - BEACH_START) * coastScale),
  layer(stone, (x, z, island) => Math.min(blobDistance(COAST_ROCKS, x, z), (island - 0.6) * coastScale)),
  layer(pigment.sea, (_x, _z, island) => (island - SHORE) * coastScale),
];

function groundPigment(x: number, z: number, island: number, out: THREE.Color): void {
  out.copy(meadow);
  for (const {ink, weight} of layers) out.lerp(ink, weight(x, z, island));

  // Landmark tiles override the underlying terrain at one spot in the fixture.
  const tx = Math.floor(x), tz = Math.floor(z);
  const terrain = terrainAt(tx, tz);
  if (terrain === "spring" || terrain === "cave" || terrain === "fruit_tree") {
    const radius = Math.hypot(x - tx - 0.5, z - tz - 0.5);
    out.lerp(pigment[terrain], 1 - smooth(radius, 0, 0.5));
  }
}

function bankHeight(d: number): number {
  // Roll a flat sheet over a rounded shoulder into a submerged sandy shelf.
  return -0.84 * smooth(d, SHORE - 0.027, SHORE + 0.027)
         -0.65 * smooth(d, SHORE + 0.027, SHORE + 0.22);
}

export function groundHeight(x: number, z: number): number {
  return bankHeight(islandField(x, z));
}

export function buildGround(): THREE.Mesh {
  const geo = new THREE.PlaneGeometry(64, 64, 256, 256);
  geo.rotateX(-Math.PI / 2);
  geo.translate(32, 0, 32);
  const pos = geo.attributes.position;
  const colors = new Float32Array(pos.count * 3);
  const top = new THREE.Color();
  for (let i = 0; i < pos.count; i++) {
    const x = pos.getX(i), z = pos.getZ(i);
    const field = islandField(x, z);
    groundPigment(x, z, field, top);
    const height = bankHeight(field);
    top.lerp(ochre, smooth(-height, 0.02, 0.44) * 0.64);
    top.multiplyScalar(0.83 + 0.22 * valueNoise(x*0.32,z*0.32,14) + 0.09*valueNoise(x*2,z*2,15));
    top.toArray(colors, i*3);
    pos.setY(i,height);
  }
  geo.setAttribute("color", new THREE.BufferAttribute(colors, 3));
  geo.computeVertexNormals();
  const ground = new THREE.Mesh(geo, clayMaterial());
  ground.name = "island_ground";
  ground.receiveShadow = true;
  return ground;
}

// The opaque seabed remains visible through the clear edge. A continuous depth tint
// and a reflected studio light give the resin its body and gloss.
export function buildWater() {
  const n = 384, span = 96;
  const field = new Uint8Array(n*n);
  for (let z = 0; z < n; z++) for (let x = 0; x < n; x++) {
    const depth = islandField((x+.5)*span/n-16, (z+.5)*span/n-16)-SHORE;
    field[z*n+x] = Math.round(255*THREE.MathUtils.clamp((depth+.10)/1.5,0,1));
  }
  const tex = new THREE.DataTexture(field,n,n,THREE.RedFormat);
  tex.minFilter = tex.magFilter = THREE.LinearFilter;
  tex.needsUpdate = true;
  const time = {value: 0};
  const light = {value: 1};
  const mat = new THREE.ShaderMaterial({
    transparent: true, depthWrite: false,
    uniforms: {depthField: {value: tex}, time, light},
    vertexShader: `varying vec3 world;
      void main(){ world=(modelMatrix*vec4(position,1.)).xyz;
        gl_Position=projectionMatrix*viewMatrix*vec4(world,1.); }`,
    fragmentShader: `uniform sampler2D depthField; uniform float time, light; varying vec3 world;
      void main(){
        vec2 p=world.xz;
        float depth=texture2D(depthField,(p+16.)/96.).r*1.5-.1;
        float body=smoothstep(-.01,.32,depth);
        vec2 ripple=vec2(sin(p.x*.71+p.y*.29+time*.24),cos(p.y*.65-p.x*.19+time*.21));
        vec3 n=normalize(vec3(ripple.x*.036,1.,ripple.y*.052));
        vec3 eye=isOrthographic ? vec3(viewMatrix[0][2],viewMatrix[1][2],viewMatrix[2][2])
                                : normalize(cameraPosition-world);
        vec3 refl=reflect(-eye,n);
        float gloss=pow(max(dot(refl,normalize(vec3(-.38,.73,-.59))),0.),95.);
        float lip=exp(-80.*abs(depth-.016));
        vec3 edge=mix(vec3(.033,.112,.15),vec3(.095,.34,.32),light);
        vec3 deep=mix(vec3(.009,.029,.056),vec3(.014,.085,.101),light);
        vec3 col=mix(edge,deep,body);
        float glint = sin(p.x*1.35+p.y*2.61+1.8*sin(p.x*.66-p.y*.41+time*.15));
        float shelf = exp(-12.*abs(depth-.085));
        col+=(vec3(.033,.042,.045)*gloss + vec3(.18,.21,.18)*lip
              + vec3(.035,.06,.055)*pow(max(glint,0.),10.)*shelf)*mix(.3,1.,light);
        gl_FragColor=vec4(col,mix(.72,1.,smoothstep(.0,.22,depth)));
      }`,
  });
  const geo = new THREE.PlaneGeometry(400,400);
  geo.rotateX(-Math.PI/2);
  geo.translate(32,-.42,32);
  return {mesh: new THREE.Mesh(geo,mat), light, tick: (t: number) => { time.value=t; }};
}
