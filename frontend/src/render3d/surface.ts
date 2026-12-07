import * as THREE from "three";
import type { TerrainField } from "./field.ts";
import type { Look } from "./material.ts";

/** Lattice units per tile. Leaves are squares of a whole tile, a quarter or an eighth. */
const UNIT = 16;

/**
 * The island sheet. A tile whose cover is one clay throughout is a single fan; other tiles
 * are 4 x 4 cells, and cells that cross the waterline are split again so the bank keeps a
 * smooth outline. Every point a neighbour puts on a leaf's border is a corner of its fan,
 * so the sheet has no T-junctions.
 */
export function buildGround(field: TerrainField, material: THREE.Material) {
  const stride = (field.width + 3) * UNIT;
  const index = new Map<number, number>();
  const position: number[] = [], color: number[] = [], coverA: number[] = [], coverB: number[] = [];
  const heights: number[] = [], pure: number[] = [];
  function vertex(x: number, z: number) {
    const key = (z + UNIT) * stride + x + UNIT;
    let at = index.get(key);
    if (at === undefined) {
      const sample = field.sample(x / UNIT, z / UNIT);
      index.set(key, at = heights.length);
      position.push(x / UNIT, sample.y, z / UNIT);
      color.push(...sample.rgb);
      coverA.push(...sample.cover.slice(0, 4));
      coverB.push(...sample.cover.slice(4));
      heights.push(sample.y);
      const lead = sample.cover.findIndex(share => share > 0.9999);
      pure.push(lead);
    }
    return at;
  }
  const leaves: number[][] = [], corners = new Set<number>();
  const leaf = (x: number, z: number, size: number) => {
    leaves.push([x, z, size]);
    for (const [cx, cz] of [[x, z], [x + size, z], [x, z + size], [x + size, z + size]]) corners.add((cz + UNIT) * stride + cx + UNIT);
  };
  const quarter = UNIT / 4, eighth = UNIT / 8;
  for (let j = -1; j <= field.height; j++) for (let i = -1; i <= field.width; i++) {
    const x = i * UNIT, z = j * UNIT;
    const grid: number[] = [];
    for (let b = 0; b <= 4; b++) for (let a = 0; a <= 4; a++) grid.push(vertex(x + a * quarter, z + b * quarter));
    if (pure[grid[0]] >= 0 && grid.every(at => pure[at] === pure[grid[0]])) { leaf(x, z, UNIT); continue; }
    for (let b = 0; b < 4; b++) for (let a = 0; a < 4; a++) {
      const ys = [grid[b * 5 + a], grid[b * 5 + a + 1], grid[b * 5 + a + 5], grid[b * 5 + a + 6]].map(at => heights[at]);
      const cx = x + a * quarter, cz = z + b * quarter;
      if (Math.min(...ys) < -0.2 && Math.max(...ys) > -0.65) {
        for (const [dx, dz] of [[0, 0], [eighth, 0], [0, eighth], [eighth, eighth]]) leaf(cx + dx, cz + dz, eighth);
      } else leaf(cx, cz, quarter);
    }
  }
  const faces: number[] = [];
  for (const [x, z, size] of leaves) {
    const ring: number[] = [];
    const walk = (fx: number, fz: number, dx: number, dz: number) => {
      for (let step = 0; step < size; step += eighth) {
        const px = fx + dx * step, pz = fz + dz * step;
        if (corners.has((pz + UNIT) * stride + px + UNIT)) ring.push(vertex(px, pz));
      }
    };
    walk(x, z, 0, 1); walk(x, z + size, 1, 0); walk(x + size, z + size, 0, -1); walk(x + size, z, -1, 0);
    if (ring.length === 4 && size < UNIT) faces.push(ring[0], ring[1], ring[2], ring[0], ring[2], ring[3]);
    else {
      const centre = vertex(x + size / 2, z + size / 2);
      ring.forEach((at, k) => faces.push(centre, at, ring[(k + 1) % ring.length]));
    }
  }
  const geo = new THREE.BufferGeometry();
  geo.setAttribute("position", new THREE.Float32BufferAttribute(position, 3));
  geo.setAttribute("color", new THREE.Float32BufferAttribute(color, 3));
  // The ground material inlays the covers from these weights; `color` is their plain blend.
  geo.setAttribute("coverA", new THREE.Float32BufferAttribute(coverA, 4));
  geo.setAttribute("coverB", new THREE.Float32BufferAttribute(coverB, 3));
  geo.setIndex(faces);
  geo.computeVertexNormals();
  const mesh = new THREE.Mesh(geo, material);
  mesh.receiveShadow = true;
  return mesh;
}

/** Still water level, and the sea margin the depth field covers around the map, in tiles. */
const LEVEL = -0.42, MARGIN = 8;

/**
 * Poured resin: clear over the sand at the bank, tinted deeper with the bed and with the
 * distance from land. The surface carries a meniscus line at the shore and slow sheen.
 */
export function buildWater(field: TerrainField, look: Look) {
  const w = (field.width + 2 * MARGIN) * 4, h = (field.height + 2 * MARGIN) * 4;
  const data = new Uint8Array(w * h * 2), far = new Float32Array(w * h);
  for (let z = 0; z < h; z++) for (let x = 0; x < w; x++) {
    const sea = field.sample((x + 0.5) / 4 - MARGIN, (z + 0.5) / 4 - MARGIN).sea;
    data[(z * w + x) * 2] = Math.round(255 * sea);
    far[z * w + x] = sea < 0.5 ? 0 : 1e9;
  }
  // Two chamfer passes give the distance from land in texels.
  const reach = (x: number, z: number) => x < 0 || z < 0 || x >= w || z >= h ? 1e9 : far[z * w + x];
  for (const dir of [1, -1]) for (let k = 0; k < w * h; k++) {
    const i = dir > 0 ? k : w * h - 1 - k, x = i % w, z = (i - x) / w;
    far[i] = Math.min(far[i], reach(x - dir, z) + 1, reach(x, z - dir) + 1,
      reach(x - dir, z - dir) + 1.414, reach(x + dir, z - dir) + 1.414);
  }
  for (let i = 0; i < w * h; i++) data[i * 2 + 1] = Math.round(255 * Math.min(1, far[i] / 4 / MARGIN));
  const tex = new THREE.DataTexture(data, w, h, THREE.RGFormat);
  tex.minFilter = tex.magFilter = THREE.LinearFilter;
  tex.needsUpdate = true;
  const time = { value: 0 };
  const light = { value: 1 };
  const mat = new THREE.ShaderMaterial({
    transparent: true, depthWrite: false,
    uniforms: { depthField: { value: tex }, stamp: { value: look.stamp }, sky: look.sky, time, light,
      span: { value: new THREE.Vector2(w / 4, h / 4) } },
    vertexShader: `varying vec3 world;
      void main(){ world=(modelMatrix*vec4(position,1.)).xyz;
        gl_Position=projectionMatrix*viewMatrix*vec4(world,1.); }`,
    fragmentShader: `uniform sampler2D depthField, stamp; uniform vec2 span; uniform vec3 sky;
      uniform float time, light; varying vec3 world;
      void main(){
        vec2 p=world.xz;
        vec2 f=texture2D(depthField,(p+${MARGIN}.)/span).rg;
        // The bank profile of the terrain field gives the depth of resin over the bed.
        float t=clamp((f.r-.32)/.36,0.,1.);
        float depth=max(0.,${LEVEL}+1.09*t*t*(3.-2.*t));
        float shelf=smoothstep(.12,.9,f.g);
        // Slow kneaded noise, drifting two ways, tilts the surface without drawing bands.
        vec2 a=texture2D(stamp,p/9.7+time*vec2(.0021,.0013)).ba-.5;
        vec2 b=texture2D(stamp,vec2(.8*p.x-.6*p.y,.6*p.x+.8*p.y)/6.1-time*vec2(.0017,.0024)).ba-.5;
        // The finer drift fades with distance, where it would only shimmer.
        vec2 wide=texture2D(stamp,vec2(.6*p.x+.8*p.y,.8*p.x-.6*p.y)/37.+time*vec2(.0006,-.0004)).ba-.5;
        float close=smoothstep(.1,.03,fwidth(p.x)+fwidth(p.y));
        vec2 tilt=(a+b)*close+wide*mix(.72,.6,close);
        vec3 n=normalize(vec3(tilt.x*.22,1.,tilt.y*.22));
        vec3 eye=isOrthographic ? vec3(viewMatrix[0][2],viewMatrix[1][2],viewMatrix[2][2])
                                : normalize(cameraPosition-world);
        float sheen=smoothstep(-.05,.55,tilt.x*.8-tilt.y*.6)*(.5+.5*pow(max(dot(n,normalize(eye+vec3(-.2,.9,-.38))),0.),40.));
        // Absorption: turquoise over the sand, teal over the bank, a deeper blue offshore.
        vec3 shallow=mix(vec3(.04,.15,.2),vec3(.15,.5,.45),light);
        vec3 body=mix(vec3(.012,.047,.085),vec3(.019,.15,.182),light);
        vec3 deep=mix(vec3(.008,.028,.06),vec3(.011,.08,.124),light);
        vec3 col=mix(mix(shallow,body,smoothstep(.0,.5,depth)),deep,shelf*smoothstep(.4,.66,depth));
        col*=1.+.13*(tilt.x-tilt.y);
        col+=sky*(.012+.036*sheen)*mix(.35,1.,light);
        // The meniscus where the resin climbs the bank, then two faint rings that drift out.
        float lip=exp(-pow(depth/max(.07,2.*fwidth(depth)),2.));
        float rings=0.;
        for(int i=0;i<2;i++){
          float phase=fract(time*.011+.5*float(i)+.6*a.x);
          float at=mix(.07,.4,phase);
          rings+=exp(-pow((depth-at)/.016,2.))*sin(3.1416*phase)*smoothstep(-.05,.2,b.y+.1*a.y);
        }
        col=mix(col,mix(vec3(.3,.42,.5),vec3(.86,.95,.9),light),min(1.,lip+.22*rings));
        // The flat bed is hidden, so the sheet may end one tile past the map.
        float alpha=mix(1.-.92*exp(-5.5*depth),1.,smoothstep(.45,.65,depth));
        gl_FragColor=vec4(col,max(alpha,.9*lip));
        #include <tonemapping_fragment>
        #include <colorspace_fragment>
      }`,
  });
  const geo = new THREE.PlaneGeometry(field.width * 4 + 100, field.height * 4 + 100);
  geo.rotateX(-Math.PI / 2);
  geo.translate(field.width / 2, LEVEL, field.height / 2);
  return { texture: tex, mesh: new THREE.Mesh(geo, mat), light, tick: (t: number) => { time.value = t; } };
}
