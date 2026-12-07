import * as THREE from "three";
import { noise } from "./field.ts";

const SIZE = 512;
/** One stamp repeat in tiles for the fine channels, and for the broad channels. */
const FINE = 4.3, BROAD = 11.5;

/** A smooth field that tiles: a few plane waves with whole-number frequencies. */
function waves(seed: number, count: number, reach: number) {
  const terms = Array.from({ length: count }, (_, i) => ({
    kx: Math.round((noise(i, 1, seed) * 2 - 1) * reach),
    ky: Math.round((noise(i, 2, seed) * 2 - 1) * reach),
    phase: noise(i, 3, seed) * 2 * Math.PI,
  }));
  const scale = 1.6 / Math.sqrt(count);
  return (u: number, v: number) => {
    let sum = 0;
    for (const { kx, ky, phase } of terms) sum += Math.cos(2 * Math.PI * (kx * u + ky * v) + phase);
    return sum * scale;
  };
}

const step = (a: number, b: number, x: number) => {
  const t = Math.min(1, Math.max(0, (x - a) / (b - a)));
  return t * t * (3 - 2 * t);
};

// The island is a tabletop miniature, so a thumb print spans more than a tile.
// R: print ridges, present only where the clay was handled. G: pores.
// B: broad dents left by pressing. A: uneven pigment from kneading.
function makeStamp(): THREE.DataTexture {
  const data = new Uint8Array(SIZE * SIZE * 4);
  const bend = waves(41, 6, 4), handled = waves(43, 9, 5), dents = waves(47, 14, 9), knead = waves(53, 12, 7);
  const wrap = (d: number) => d - Math.round(d);
  for (let y = 0; y < SIZE; y++) for (let x = 0; x < SIZE; x++) {
    const u = x / SIZE, v = y / SIZE;
    const flow = Math.sin(2 * Math.PI * (79 * u + 33 * v) + 7 * bend(u, v));
    const r = Math.hypot(wrap(u - 0.31), wrap(v - 0.64));
    const whorl = Math.sin(2 * Math.PI * 88 * r + 3 * bend(v, u));
    const print = flow + (whorl - flow) * step(0.2, 0.11, r);
    const ridges = step(-0.75, 0.75, print) * step(0.1, 0.7, handled(u, v));
    const pores = (noise(x, y, 23) + noise((x + 1) % SIZE, y, 23) + noise(x, (y + 1) % SIZE, 23)) / 3;
    data.set([255 * ridges, 255 * pores, 255 * step(-1.6, 1.6, dents(u, v)),
      255 * step(-1.5, 1.5, knead(u, v))].map(Math.round), (x + y * SIZE) * 4);
  }
  const tex = new THREE.DataTexture(data, SIZE, SIZE);
  tex.wrapS = tex.wrapT = THREE.RepeatWrapping;
  tex.generateMipmaps = true;
  tex.magFilter = THREE.LinearFilter;
  tex.minFilter = THREE.LinearMipmapLinearFilter;
  tex.anisotropy = 4;
  tex.needsUpdate = true;
  return tex;
}

/**
 * Matte modelling clay. Vertex colours carry the pigment and the baked occlusion. The
 * optional `_glaze` vertex attribute (0 clay, 1 wet resin) marks water and glazed fruit.
 * `userData.sky` is the colour the glaze reflects and `userData.graze` the colour the clay
 * scatters at grazing angles; the stage sets both with the daylight. `userData.dents`
 * scales the broad pressing dents; the stage lowers it at island distance, where a dent
 * would otherwise read as terrain relief.
 */
export function clayMaterial(): THREE.MeshStandardMaterial {
  const mat = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.8, metalness: 0 });
  const stamp = makeStamp();
  const sky = { value: new THREE.Color(1, 1, 1) }, graze = { value: new THREE.Color(0.19, 0.085, 0.043) };
  const dents = { value: 1 };
  mat.userData.sky = sky;
  mat.userData.graze = graze;
  mat.userData.dents = dents;
  mat.addEventListener("dispose", () => stamp.dispose());
  mat.onBeforeCompile = (shader) => {
    shader.uniforms.clayStamp = { value: stamp };
    shader.uniforms.claySky = sky;
    shader.uniforms.clayGraze = graze;
    shader.uniforms.clayDents = dents;
    shader.vertexShader = shader.vertexShader
      .replace("#include <common>", `#include <common>
        attribute float _glaze;
        varying vec3 clayPosition, clayNormal;
        varying float clayGlaze;`)
      .replace("#include <begin_vertex>", `#include <begin_vertex>
        // World space keeps one stamp scale on every instance, whatever its size or turn.
        vec4 clayWorld = vec4(transformed, 1.);
        vec3 clayFacing = objectNormal;
        #ifdef USE_INSTANCING
          clayWorld = instanceMatrix * clayWorld;
          clayFacing = mat3(instanceMatrix) * clayFacing;
        #endif
        clayPosition = (modelMatrix * clayWorld).xyz;
        clayNormal = normalize(mat3(modelMatrix) * clayFacing);
        clayGlaze = _glaze;`);
    shader.fragmentShader = shader.fragmentShader
      .replace("#include <common>", `#include <common>
        uniform sampler2D clayStamp;
        uniform vec3 claySky, clayGraze;
        uniform float clayDents;
        varying vec3 clayPosition, clayNormal;
        varying float clayGlaze;
        vec4 clayPress(vec3 p, vec3 w) {
          return w.x * texture2D(clayStamp, p.zy) + w.y * texture2D(clayStamp, p.xz + .37)
               + w.z * texture2D(clayStamp, p.xy + .71);
        }`)
      .replace("#include <normal_fragment_maps>", `#include <normal_fragment_maps>
        vec3 clayW = pow(abs(normalize(clayNormal)), vec3(4.));
        clayW /= clayW.x + clayW.y + clayW.z;
        vec4 fine = clayPress(clayPosition / ${FINE.toFixed(1)}, clayW);
        // The broad sample is turned so the two repeats never line up.
        vec4 broad = clayPress(mat3(.8,.6,0., -.6,.8,0., 0.,0.,1.) * clayPosition.xzy / ${BROAD.toFixed(1)}, clayW.xzy);
        float matte = 1. - clayGlaze;
        // Heights in tiles: print ridges, pores, then the dents of a pressing thumb.
        float relief = matte * (.0042 * fine.r + .0016 * fine.g + .024 * clayDents * broad.b);
        vec3 dpx = dFdx(-vViewPosition), dpy = dFdy(-vViewPosition);
        vec3 r1 = cross(dpy, normal), r2 = cross(normal, dpx);
        float det = dot(dpx, r1);
        vec3 slope = sign(det) * (dFdx(relief) * r1 + dFdy(relief) * r2);
        normal = normalize(abs(det) * normal - slope);
        diffuseColor.rgb *= 1. + matte * (.16 * (broad.a - .5) + .07 * (fine.g - .5) + .05 * (fine.r - .35));
        roughnessFactor = mix(roughnessFactor * (.92 + .16 * fine.g), .16, clayGlaze);`)
      .replace("#include <lights_fragment_end>", `#include <lights_fragment_end>
        // A broad grazing response approximates light scattered in the clay.
        float graze = 1. - max(dot(normal, geometryViewDir), 0.);
        reflectedLight.indirectDiffuse += diffuseColor.rgb * clayGraze * graze * graze * matte;
        reflectedLight.indirectSpecular += clayGlaze * clayGlaze * claySky * (.05 + .6 * graze * graze * graze);`);
  };
  return mat;
}
