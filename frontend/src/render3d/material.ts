import * as THREE from "three";
import { noise } from "./field.ts";
import { quality } from "./quality.ts";
import { study } from "./study.ts";
import type { groundStudy } from "./groundStudy.ts";

const SIZE = 512;
/** One stamp repeat in tiles for the fine channels, and for the broad channels. */
const FINE = 4.3 * quality.grain.scale, BROAD = 11.5 * quality.grain.scale;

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
  const SIZE = quality.grain.size;
  const data = new Uint8Array(SIZE * SIZE * 4);
  const bend = waves(41, 6, 4), handled = waves(43, 9, 5), dents = waves(47, 14, 9), knead = waves(53, 12, 7);
  const wrap = (d: number) => d - Math.round(d);
  for (let y = 0; y < SIZE; y++) for (let x = 0; x < SIZE; x++) {
    const u = x / SIZE, v = y / SIZE;
    const flow = Math.sin(2 * Math.PI * (79 * u + 33 * v) + 7 * bend(u, v));
    const r = Math.hypot(wrap(u - 0.31), wrap(v - 0.64));
    const whorl = Math.sin(2 * Math.PI * 88 * r + 3 * bend(v, u));
    const print = flow + (whorl - flow) * step(0.2, 0.11, r);
    const ridges = step(-0.75, 0.75, print) * step(0.55, 1.25, handled(u, v));
    const pores = (noise(x, y, 23) + noise((x + 1) % SIZE, y, 23) + noise(x, (y + 1) % SIZE, 23)) / 3;
    data.set([255 * ridges, 255 * pores, 255 * step(-1.6, 1.6, dents(u, v)),
      255 * step(-1.5, 1.5, knead(u, v))].map(Math.round), (x + y * SIZE) * 4);
  }
  const tex = new THREE.DataTexture(data, SIZE, SIZE);
  tex.wrapS = tex.wrapT = THREE.RepeatWrapping;
  tex.generateMipmaps = true;
  tex.magFilter = THREE.LinearFilter;
  tex.minFilter = THREE.LinearMipmapLinearFilter;
  tex.anisotropy = quality.grain.anisotropy;
  tex.needsUpdate = true;
  return tex;
}

// Marks pressed into the ground sheet, one channel per tool. R: short combed strokes for
// grass. G: grains and flecks. B: cracks in dried rock clay: wandering arcs that open and
// close, never a closed network. A: one value per patch of a slightly uneven mix.
function makeGroundStamp(): THREE.DataTexture {
  const data = new Uint8Array(SIZE * SIZE * 4), strokes = new Float32Array(SIZE * SIZE), grains = new Float32Array(SIZE * SIZE);
  const dab = (target: Float32Array, cx: number, cy: number, ax: number, ay: number, half: number, width: number, sign: number) => {
    const reach = Math.ceil(half + width + 1);
    for (let y = Math.floor(cy) - reach; y <= cy + reach; y++) for (let x = Math.floor(cx) - reach; x <= cx + reach; x++) {
      const along = Math.max(-half, Math.min(half, (x - cx) * ax + (y - cy) * ay));
      const d = Math.hypot(x - cx - along * ax, y - cy - along * ay);
      const index = ((x % SIZE) + SIZE) % SIZE + (((y % SIZE) + SIZE) % SIZE) * SIZE;
      target[index] += sign * Math.max(0, 1 - d / width);
    }
  };
  for (let i = 0; i < 1500; i++) {
    const angle = -1.25 + 1.1 * (noise(i, 3, 61) - 0.5) + (noise(i, 6, 61) < 0.3 ? 0.9 : 0);
    dab(strokes, noise(i, 1, 61) * SIZE, noise(i, 2, 61) * SIZE, Math.cos(angle), Math.sin(angle),
      4 + 6 * noise(i, 4, 61), 1.5, noise(i, 5, 61) < 0.6 ? 1 : -1);
  }
  for (let i = 0; i < 2600; i++) {
    dab(grains, noise(i, 1, 67) * SIZE, noise(i, 2, 67) * SIZE, 1, 0, 0, 1 + 2.4 * noise(i, 3, 67) ** 2,
      noise(i, 4, 67) < 0.5 ? 1 : -1);
  }
  // A crack runs along the zero line of a slow field and exists only where a second field
  // lets it; a finer pair adds short hairline breaks.
  const long = waves(83, 7, 5), open = waves(89, 6, 4), short = waves(97, 9, 11), few = waves(101, 6, 6);
  const CELLS = 13, cell = SIZE / CELLS;
  const point = (i: number, j: number) => {
    const a = ((i % CELLS) + CELLS) % CELLS, b = ((j % CELLS) + CELLS) % CELLS;
    return [(i + 0.15 + 0.7 * noise(a, b, 71)) * cell, (j + 0.15 + 0.7 * noise(a, b, 73)) * cell, noise(a, b, 79)];
  };
  for (let y = 0; y < SIZE; y++) for (let x = 0; x < SIZE; x++) {
    let first = Infinity, value = 0;
    const ci = Math.floor(x / cell), cj = Math.floor(y / cell);
    for (let j = cj - 1; j <= cj + 1; j++) for (let i = ci - 1; i <= ci + 1; i++) {
      const [px, py, tone] = point(i, j), d = Math.hypot(x - px, y - py);
      if (d < first) { first = d; value = tone; }
    }
    const index = x + y * SIZE, u = x / SIZE, v = y / SIZE;
    const cracks = Math.max((1 - step(0.02, 0.09, Math.abs(long(u, v)))) * step(0.1, 0.9, open(u, v)),
      0.7 * (1 - step(0.03, 0.13, Math.abs(short(u, v)))) * step(0.5, 1.2, few(u, v)));
    data.set([127.5 + 127.5 * Math.max(-1, Math.min(1, strokes[index])),
      127.5 + 127.5 * Math.max(-1, Math.min(1, grains[index])),
      255 * cracks, 255 * value].map(Math.round), index * 4);
  }
  const tex = new THREE.DataTexture(data, SIZE, SIZE);
  tex.wrapS = tex.wrapT = THREE.RepeatWrapping;
  tex.generateMipmaps = true;
  tex.magFilter = THREE.LinearFilter;
  tex.minFilter = THREE.LinearMipmapLinearFilter;
  tex.anisotropy = quality.grain.anisotropy;
  tex.needsUpdate = true;
  return tex;
}

/** Uniforms every clay surface shares; the stage drives them with the daylight and the zoom. */
export interface Look {
  stamp: THREE.DataTexture;
  sky: { value: THREE.Color };
  graze: { value: THREE.Color };
  dents: { value: number };
  prints: { value: number };
}

type Ground = { stamp: THREE.DataTexture; pigments: readonly number[][]; wash?: ReturnType<typeof groundStudy> };

function build(look: Look, ground?: Ground, figure = false,
  glow?: { value: number }) {
  const mat = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.8, metalness: 0 });
  mat.userData.look = look;
  mat.customProgramCacheKey = () => ground ? "clay-ground" : figure ? "clay-figure" : glow ? "clay-fire" : "clay";
  if (ground) mat.defines = { CLAY_GROUND: "", ...ground.wash && { RQ_GROUND: "" }, ...study.press && { RQ_PRESS: "" } };
  if (figure) mat.defines = { CLAY_FIGURE: "" };
  if (glow) mat.defines = { CLAY_FIRE: "" };
  mat.onBeforeCompile = (shader) => {
    if (glow) shader.uniforms.clayGlow = glow;
    shader.uniforms.clayStamp = { value: look.stamp };
    shader.uniforms.claySky = look.sky;
    shader.uniforms.clayGraze = look.graze;
    shader.uniforms.clayDents = look.dents;
    shader.uniforms.clayPrints = look.prints;
    if (ground) {
      if (ground.wash) {
        shader.uniforms.wash = { value: ground.wash.texture };
        shader.uniforms.mapSpan = { value: ground.wash.span };
      }
      shader.uniforms.clayMarks = { value: ground.stamp };
      shader.uniforms.clayPigments = { value: ground.pigments.map(rgb => new THREE.Vector3(...rgb)) };
    }
    shader.vertexShader = shader.vertexShader
      .replace("#include <common>", `#include <common>
        attribute float _glaze;
        varying vec3 clayPosition, clayNormal;
        varying float clayGlaze;
        #ifdef CLAY_GROUND
          attribute vec4 coverA;
          attribute vec3 coverB;
          varying vec4 clayCoverA;
          varying vec3 clayCoverB;
        #endif`)
      .replace("#include <begin_vertex>", `#include <begin_vertex>
        // World space keeps one stamp scale on every instance, whatever its size or turn.
        vec4 clayWorld = vec4(transformed, 1.);
        vec3 clayFacing = objectNormal;
        #ifdef USE_INSTANCING
          clayWorld = instanceMatrix * clayWorld;
          clayFacing = mat3(instanceMatrix) * clayFacing;
        #endif
        #ifdef CLAY_FIGURE
          // The grain is pressed into the figure itself, so it travels and lies down with it.
          clayPosition = 1.7 * transformed + 3.1;
          clayNormal = objectNormal;
        #else
          clayPosition = (modelMatrix * clayWorld).xyz;
          clayNormal = normalize(mat3(modelMatrix) * clayFacing);
        #endif
        clayGlaze = _glaze;
        #ifdef CLAY_GROUND
          clayCoverA = coverA;
          clayCoverB = coverB;
        #endif`);
    shader.fragmentShader = shader.fragmentShader
      .replace("#include <common>", `#include <common>
        uniform sampler2D clayStamp;
        uniform vec3 claySky, clayGraze;
        uniform float clayDents, clayPrints;
        #ifdef RQ_GROUND
          uniform sampler2D wash;
          uniform vec2 mapSpan;
        #endif
        varying vec3 clayPosition, clayNormal;
        varying float clayGlaze;
        #ifdef CLAY_FIRE
          uniform float clayGlow;
        #endif
        #ifdef CLAY_GROUND
          uniform sampler2D clayMarks;
          uniform vec3 clayPigments[7];
          varying vec4 clayCoverA;
          varying vec3 clayCoverB;
        #endif
        vec4 clayPress(vec3 p, vec3 w) {
          return w.x * texture2D(clayStamp, p.zy) + w.y * texture2D(clayStamp, p.xz + .37)
               + w.z * texture2D(clayStamp, p.xy + .71);
        }`)
      .replace("#include <color_fragment>", `#include <color_fragment>
        vec3 clayW = pow(abs(normalize(clayNormal)), vec3(4.));
        clayW /= clayW.x + clayW.y + clayW.z;
        ${study.economy && ground ? `
          // The land top is horizontal. Use its top projection throughout,
          // including on the narrow shoulder where the stamp will stretch.
          vec4 fine = texture2D(clayStamp, clayPosition.xz / ${FINE.toFixed(3)} + .37);
          vec4 broad = texture2D(clayStamp, mat2(.8,.6,-.6,.8) * clayPosition.xz / ${BROAD.toFixed(3)} + .71);` : `
          vec4 fine = clayPress(clayPosition / ${FINE.toFixed(3)}, clayW);
          // The broad sample is turned so the two repeats never line up.
          vec4 broad = clayPress(mat3(.8,.6,0., -.6,.8,0., 0.,0.,1.) * clayPosition.xzy / ${BROAD.toFixed(3)}, clayW.xzy);`}
        float matte = 1. - clayGlaze, marks = 0., wet = 0.;
        #ifdef CLAY_FIRE
          // The flame and coal pigments are the only saturated reds and oranges of a fire.
          vec3 clayEmber = diffuseColor.rgb * smoothstep(.34, .58, diffuseColor.r - diffuseColor.g)
            * (1. - smoothstep(.06, .16, diffuseColor.b));
        #endif
        #ifdef CLAY_GROUND
          // Covers are inlaid like coloured clays pressed flat: the smooth cover weights are
          // nudged by slow noise for a hand-cut edge, then sharpened into a narrow seam.
          float cover[7];
          // The bed clay starts well under the waterline, whatever the wobble.
          cover[0] = .6 * clayCoverA.x; cover[1] = clayCoverA.y; cover[2] = clayCoverA.z; cover[3] = clayCoverA.w;
          // The damp ring of a spring stays under its rim stones.
          cover[4] = clayCoverB.x; cover[5] = .5 * clayCoverB.y; cover[6] = clayCoverB.z;
          vec2 wobble = texture2D(clayStamp, clayPosition.xz / 6.1).ba - .5;
          float total = 0., lead = 0., next = 0.;
          for (int i = 0; i < 7; i++) {
            float turn = 2.4 * float(i);
            cover[i] = max(cover[i] + .2 * (wobble.x * cos(turn) + wobble.y * sin(turn)), 0.);
            if (cover[i] > lead) { next = lead; lead = cover[i]; } else next = max(next, cover[i]);
          }
          // The seam stays about two pixels wide at every distance.
          float sharp = clamp(.8 / (fwidth(lead) + 1e-4), 5., 36.);
          #ifdef RQ_GROUND
            sharp = 1.35 + .45 * wobble.x;
          #endif
          for (int i = 0; i < 7; i++) {
            cover[i] = pow(cover[i] / lead, sharp);
            total += cover[i];
          }
          // A shallow groove where two clays were pressed together.
          float seam = (1. - smoothstep(0., .075, lead - next)) * (1. - smoothstep(.35, .5, clayCoverA.x));
          #ifdef RQ_GROUND
            seam *= .12;
          #endif
          vec4 mark = texture2D(clayMarks, clayPosition.xz / 3.1);
          float stroke = 2. * mark.r - 1., grain = 2. * mark.g - 1., crack = mark.b, plate = mark.a - .5;
          // Rock ground: the same grains read again at a coarser scale as pressed-in gravel.
          float gravel = 2. * texture2D(clayMarks, mat2(.8, .6, -.6, .8) * clayPosition.xz / 8.3).g - 1.;
          // Kneaded grass drifts between a yellow and a blue green.
          vec3 drift = mix(vec3(1.), mix(vec3(1.05, 1.01, .89), vec3(.95, 1., 1.05), broad.a), mix(.35, .8, clayDents));
          vec3 terrain = cover[0] * clayPigments[0]
            + cover[1] * clayPigments[1] * (1. + .07 * grain + .04 * plate)
            + cover[2] * clayPigments[2] * drift * (1. + .13 * stroke + .03 * grain)
            + cover[3] * clayPigments[3] * mix(vec3(1.), vec3(1.5, 1.22, .8), .5 * max(grain, 0.)) * (1. + .1 * plate - .1 * max(-grain, 0.))
            + cover[4] * clayPigments[4] * (.87 - .2 * crack + .22 * wobble.x + .09 * gravel + .05 * grain)
            + cover[5] * clayPigments[5] * (1. + .12 * plate)
            + cover[6] * clayPigments[6] * (1. + .24 * plate + .1 * grain);
          marks = (cover[2] * .0016 * stroke + cover[4] * (.003 * gravel - .005 * crack)) / total - .004 * seam;
          // Sand darkens and shines where the water has just been.
          wet = smoothstep(-.12, -.34, clayPosition.y);
          diffuseColor.rgb = terrain / total * mix(1., .74, wet) * (1. - .1 * seam);
          #ifdef RQ_GROUND
            vec4 earth = texture2D(wash, (clayPosition.xz + wobble * .21) / mapSpan);
            float driftValue = clamp(earth.r + .18 * wobble.y + .085 * plate, 0., 1.);
            vec3 meadow = mix(vec3(.37,.67,.65), vec3(1.22,1.08,.59), driftValue);
            meadow *= mix(vec3(1.), vec3(.56,.84,.98), earth.g);
            meadow *= mix(vec3(1.), vec3(.48,.64,.56), earth.b);
            meadow = mix(meadow, vec3(1.12,.69,.53), earth.a);
            vec3 sand = mix(vec3(1.05,.93,.78), vec3(.47,.50,.48), earth.g);
            sand *= .85 + .32 * driftValue;
            vec3 stone = mix(vec3(.29,.38,.42), vec3(1.14,1.,.86), driftValue + .29 * plate);
            diffuseColor.rgb *= 1. + ((meadow - 1.) * cover[2] + (sand - 1.) * cover[1]
              + (stone - 1.) * cover[4] + (driftValue - .62) * .65 * cover[3]) / total;
          #endif
          #ifdef RQ_PRESS
            // Stagger a second comb across the first. Ridges run through the
            // sand in world space and break up before reaching the bank.
            vec2 tool = mat2(.8,.6,-.6,.8)*clayPosition.xz;
            vec4 smallMark = texture2D(clayMarks, tool / 4.9 + .18 * wobble);
            float comb = stroke + 1.4 * (smallMark.r - .5);
            float wave = 31. * tool.y + 3. * sin(3. * tool.x + wobble.x) + 10. * wobble.y;
            float ripple = sin(wave) * (1. - smoothstep(.65,3.,fwidth(wave))) * (.5 + wobble.x);
            float chips = smallMark.a - .5 + gravel - 1.3 * crack;
            marks += (.0023 * comb * cover[2] + (.003 * ripple + .003 * grain) * cover[1]
              + .008 * chips * cover[4]) / total;
            diffuseColor.rgb *= 1. + ((.16 * comb + .082 * plate) * cover[2]
              + (.085 * ripple + .24 * grain) * cover[1] + .34 * chips * cover[4]) / total;
          #endif
        #endif`)
      .replace("#include <normal_fragment_maps>", `#include <normal_fragment_maps>
        // Heights in tiles: print ridges, pores, then the dents of a pressing thumb.
        #if defined(CLAY_GROUND)
          // The sheet was rolled flat: only its pores and the marks of its own tools remain.
          float relief = matte * .0009 * fine.g + marks;
          float tone = .05 * mix(.4, 1., clayDents) * (broad.a - .5) + .04 * (fine.g - .5);
        #elif defined(CLAY_FIGURE)
          // A figure is smoothed by fingertips: finer prints, and only a trace of the dents.
          float relief = matte * (.0016 * clayPrints * fine.r + .0012 * fine.g + .005 * broad.b);
          float tone = .12 * (broad.a - .5) + .06 * (fine.g - .5) + .025 * clayPrints * (fine.r - .35);
        #else
          float relief = matte * (.0018 * clayPrints * fine.r + .0016 * fine.g + .014 * clayDents * broad.b);
          float tone = .16 * mix(.45, 1., clayDents) * (broad.a - .5) + .07 * (fine.g - .5) + .025 * clayPrints * (fine.r - .35);
        #endif
        ${study.clay && !ground ? "relief += matte * .002 * clayPrints * fine.r;" : ""}
        ${quality.grain.strength === 1 ? "" : `relief *= ${quality.grain.strength.toFixed(3)}; tone *= ${quality.grain.strength.toFixed(3)};`}
        vec3 dpx = dFdx(-vViewPosition), dpy = dFdy(-vViewPosition);
        vec3 r1 = cross(dpy, normal), r2 = cross(normal, dpx);
        float det = dot(dpx, r1);
        vec3 slope = sign(det) * (dFdx(relief) * r1 + dFdy(relief) * r2);
        normal = normalize(abs(det) * normal - slope);
        diffuseColor.rgb *= 1. + matte * tone;
        roughnessFactor = mix(roughnessFactor * (.92 + .16 * fine.g), .16, max(clayGlaze, .7 * wet));`)
      .replace("#include <lights_fragment_end>", `#include <lights_fragment_end>
        // A broad grazing response approximates light scattered in the clay.
        float graze = 1. - max(dot(normal, geometryViewDir), 0.);
        reflectedLight.indirectDiffuse += diffuseColor.rgb * clayGraze * graze * graze * matte;
        ${study.clay && !ground ? `
          // Soft backscatter on unfinished clay. Glazed pieces keep their sky reflection.
          float wrap = smoothstep(-.65,.45,dot(normal,normalize(vec3(-.8,.5,-.3))));
          reflectedLight.indirectDiffuse += matte * clayGraze *
            (.48 * wrap * diffuseColor.rgb + .54 * graze * graze * sqrt(max(vec3(0.),diffuseColor.rgb)));` : ""}
        reflectedLight.indirectSpecular += clayGlaze * clayGlaze * claySky * (.05 + .6 * graze * graze * graze);
        #ifdef CLAY_FIRE
          totalEmissiveRadiance += 1.0 * clayGlow * clayEmber;
        #endif`);
  };
  return mat;
}

/**
 * Matte modelling clay. Vertex colours carry the pigment and the baked occlusion. The
 * optional `_glaze` vertex attribute (0 clay, 1 wet resin) marks water and glazed fruit.
 * `userData.look.sky` is the colour the glaze reflects and `look.graze` the colour the clay
 * scatters at grazing angles; the stage sets both with the daylight. `look.dents` scales
 * the broad pressing dents; the stage lowers it at island distance, where a dent would
 * otherwise read as terrain relief. `look.prints` scales the thumb-print ridges, which
 * the stage shows only near the Close stop. The ground sheet takes neither.
 */
export function clayMaterial(): THREE.MeshStandardMaterial {
  const look: Look = { stamp: makeStamp(), sky: { value: new THREE.Color(1, 1, 1) },
    graze: { value: new THREE.Color(0.19, 0.085, 0.043) }, dents: { value: 1 }, prints: { value: 1 } };
  const mat = build(look);
  mat.addEventListener("dispose", () => look.stamp.dispose());
  return mat;
}

/**
 * Clay for a resident figure. It shares the look of `clay` (the stage's material), but its
 * grain is fixed to the figure in place of the island, at the scale of a hand-sized model.
 * The white-pigment shirt of the neutral figure takes its accent from `color`.
 */
export function figureMaterial(clay: THREE.Material): THREE.MeshStandardMaterial {
  return build(clay.userData.look as Look, undefined, true);
}

/**
 * Clay for a campfire. It is the stage's clay, and its flame and coal pigments also give
 * off light of their own, scaled by `userData.glow.value` (0 none, 1 full night).
 */
export function fireMaterial(clay: THREE.Material): THREE.MeshStandardMaterial {
  const glow = { value: 0 }, mat = build(clay.userData.look as Look, undefined, false, glow);
  mat.userData.glow = glow;
  return mat;
}

/**
 * The island sheet. It shares the look of `clay` and draws each ground cover from the
 * `coverA` / `coverB` vertex weights of `buildGround`, in the order of `covers` in field.ts.
 */
export function groundMaterial(clay: THREE.Material, pigments: readonly number[][],
  wash?: ReturnType<typeof groundStudy>): THREE.MeshStandardMaterial {
  const stamp = makeGroundStamp();
  const mat = build(clay.userData.look as Look, { stamp, pigments, wash });
  mat.addEventListener("dispose", () => stamp.dispose());
  return mat;
}
