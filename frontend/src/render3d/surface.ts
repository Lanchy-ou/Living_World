import * as THREE from "three";
import type { TerrainField } from "./field.ts";
import type { Look } from "./material.ts";
import { quality } from "./quality.ts";
import { study } from "./study.ts";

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
  // QX-01: `quality.shore` cells a tile side along the waterline (8 on main, or 16).
  const quarter = UNIT / 4, eighth = UNIT / quality.shore, split = quarter / eighth;
  for (let j = -1; j <= field.height; j++) for (let i = -1; i <= field.width; i++) {
    const x = i * UNIT, z = j * UNIT;
    const grid: number[] = [];
    for (let b = 0; b <= 4; b++) for (let a = 0; a <= 4; a++) grid.push(vertex(x + a * quarter, z + b * quarter));
    if (pure[grid[0]] >= 0 && grid.every(at => pure[at] === pure[grid[0]])) { leaf(x, z, UNIT); continue; }
    for (let b = 0; b < 4; b++) for (let a = 0; a < 4; a++) {
      const ys = [grid[b * 5 + a], grid[b * 5 + a + 1], grid[b * 5 + a + 5], grid[b * 5 + a + 6]].map(at => heights[at]);
      const cx = x + a * quarter, cz = z + b * quarter;
      if (Math.min(...ys) < -0.2 && Math.max(...ys) > -0.65) {
        for (let dz = 0; dz < split; dz++) for (let dx = 0; dx < split; dx++) leaf(cx + dx * eighth, cz + dz * eighth, eighth);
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
export const WATER_LEVEL = -0.42;
const LEVEL = WATER_LEVEL, MARGIN = 8;

/**
 * Poured resin: clear over the sand at the bank, tinted deeper with the bed and with the
 * distance from land. The surface carries a meniscus line at the shore and slow sheen.
 */
export function buildWater(field: TerrainField, look: Look) {
  const T = quality.water.texels;
  const w = (field.width + 2 * MARGIN) * T, h = (field.height + 2 * MARGIN) * T;
  const data = new Uint8Array(w * h * 2), far = new Float32Array(w * h);
  for (let z = 0; z < h; z++) for (let x = 0; x < w; x++) {
    const sea = field.sample((x + 0.5) / T - MARGIN, (z + 0.5) / T - MARGIN).sea;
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
  for (let i = 0; i < w * h; i++) data[i * 2 + 1] = Math.round(255 * Math.min(1, far[i] / T / MARGIN));
  const tex = new THREE.DataTexture(data, w, h, THREE.RGFormat);
  tex.minFilter = tex.magFilter = THREE.LinearFilter;
  tex.needsUpdate = true;
  const time = { value: 0 };
  const light = { value: 1 };
  const mat = new THREE.ShaderMaterial({
    transparent: true, depthWrite: false,
    uniforms: { depthField: { value: tex }, stamp: { value: look.stamp }, sky: look.sky, time, light,
      span: { value: new THREE.Vector2(w / T, h / T) } },
    defines: { ...quality.water.cubic && { CUBIC_FIELD: T.toFixed(1) }, ...study.water && { RQ_WATER: "" } },
    vertexShader: `varying vec3 world;
      void main(){ world=(modelMatrix*vec4(position,1.)).xyz;
        gl_Position=projectionMatrix*viewMatrix*vec4(world,1.); }`,
    fragmentShader: `uniform sampler2D depthField, stamp; uniform vec2 span; uniform vec3 sky;
      uniform float time, light; varying vec3 world;
      #ifdef CUBIC_FIELD
        // QX-01: a bicubic B-spline read of the field from four bilinear taps.
        vec2 field(vec2 uv){
          vec2 size=span*CUBIC_FIELD, st=uv*size-.5, i=floor(st), t=st-i;
          vec2 w0=(1.-t)*(1.-t)*(1.-t)/6., w1=(4.-6.*t*t+3.*t*t*t)/6., w3=t*t*t/6., w2=1.-w0-w1-w3;
          vec2 g0=w0+w1, g1=w2+w3, h0=(i-.5+w1/g0)/size, h1=(i+1.5+w3/g1)/size;
          return g0.y*(g0.x*texture2D(depthField,h0).rg+g1.x*texture2D(depthField,vec2(h1.x,h0.y)).rg)
                +g1.y*(g0.x*texture2D(depthField,vec2(h0.x,h1.y)).rg+g1.x*texture2D(depthField,h1).rg);
        }
      #else
        #define field(uv) texture2D(depthField,uv).rg
      #endif
      void main(){
        vec2 p=world.xz;
        vec2 f=field((p+${MARGIN}.)/span);
        // The bank profile of the terrain field gives the depth of resin over the bed.
        float t=clamp((f.r-.32)/.36,0.,1.);
        float depth=max(0.,${LEVEL}+1.09*t*t*(3.-2.*t));
        float shelf=smoothstep(.12,.9,f.g);
        // Slow kneaded noise, drifting two ways, tilts the surface in swells several tiles
        // wide. It stays faint: the depth carries the colour, not the swell.
        vec2 a=texture2D(stamp,p/27.+time*vec2(.0008,.0005)).ba-.5;
        vec2 b=texture2D(stamp,vec2(.8*p.x-.6*p.y,.6*p.x+.8*p.y)/19.-time*vec2(.0006,.0009)).ba-.5;
        vec2 wide=texture2D(stamp,vec2(.6*p.x+.8*p.y,.8*p.x-.6*p.y)/61.+time*vec2(.0004,-.0003)).ba-.5;
        vec2 tilt=.6*(a+b)+wide;
        vec3 n=normalize(vec3(tilt.x*.22,1.,tilt.y*.22));
        vec3 eye=isOrthographic ? vec3(viewMatrix[0][2],viewMatrix[1][2],viewMatrix[2][2])
                                : normalize(cameraPosition-world);
        float sheen=smoothstep(-.5,.9,tilt.x*.8-tilt.y*.6)*(.5+.5*pow(max(dot(n,normalize(eye+vec3(-.2,.9,-.38))),0.),40.));
        // Absorption: turquoise over the sand, teal over the bank, a deeper blue offshore.
        vec3 shallow=mix(vec3(.04,.15,.2),vec3(.15,.5,.45),light);
        vec3 body=mix(vec3(.012,.047,.085),vec3(.021,.158,.19),light);
        vec3 deep=mix(vec3(.008,.028,.06),vec3(.012,.086,.131),light);
        vec3 col=mix(mix(shallow,body,smoothstep(.0,.5,depth)),deep,shelf*smoothstep(.4,.66,depth));
        col*=1.+.04*(tilt.x-tilt.y);
        col+=sky*(.015+.014*sheen)*mix(.35,1.,light);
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
        #ifdef RQ_WATER
          // Stretch the shallow gradient across the sand shelf. The second
          // channel is distance to the recorded coast, in units of MARGIN.
          vec2 ripple=texture2D(stamp,vec2(p.x+.37*p.y,2.9*p.y)/11.+time*vec2(.001,-.0015)).ba-.5;
          float shore=max(0.,f.g+.028*a.x+.012*ripple.y);
          vec3 lagoon=mix(vec3(.027,.19,.21),vec3(.16,.7,.59),light);
          vec3 marine=mix(vec3(.01,.064,.12),vec3(.026,.30,.33),light);
          vec3 ocean=mix(vec3(.008,.024,.07),vec3(.018,.093,.185),light);
          col=mix(mix(lagoon,marine,smoothstep(.0,.38,shore)),ocean,smoothstep(.12,1.,shore));
          vec3 normalSea=normalize(n+vec3(.12*ripple.x,0.,.19*ripple.y));
          float shine=pow(max(0.,dot(normalSea,normalize(eye+vec3(-.45,.92,-.47)))),115.);
          col*=1.+.14*(tilt.x-tilt.y)+.065*ripple.y;
          col+=sky*(.014+.052*shine+.021*sheen)*mix(.37,1.,light);
          float lace=1.-smoothstep(.009,.043+fwidth(shore),abs(shore-.079+.024*b.y));
          float froth=(.23+.43*smoothstep(-.3,.35,ripple.x+a.y))*lace;
          float foam=max(froth,1.-smoothstep(.09,.53,depth+.12*ripple.y));
          col=mix(col,mix(vec3(.18,.37,.48),vec3(.81,.99,.91),light),foam);
          // A soft edge over the first wet texels avoids a hard white stair.
          alpha=smoothstep(.0,.26,depth);
          lip=0.;
        #endif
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
