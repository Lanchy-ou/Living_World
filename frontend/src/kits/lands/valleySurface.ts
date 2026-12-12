import * as THREE from "three";
import type { KitStage } from "../biomes/stage.ts";
import { MARGIN, SPAN, type valleyLayout } from "./valleyLayout.ts";
import { floorMarks, GRID, PAPER, relief } from "./valleyMarks.ts";

function stamp(bytes: Uint8Array, size: number, mipmaps: boolean) {
  const texture = new THREE.DataTexture(bytes, size, size);
  texture.generateMipmaps = mipmaps;
  texture.magFilter = THREE.LinearFilter;
  texture.minFilter = mipmaps ? THREE.LinearMipmapLinearFilter : THREE.LinearFilter;
  texture.needsUpdate = true;
  return texture;
}

// The two textures and the extra instructions live on this stage alone.
export function dress(stage: KitStage, seed: number, board: ReturnType<typeof valleyLayout>, pass: boolean) {
  const hills = stamp(relief(pass), GRID, false);
  const detail = stamp(floorMarks(seed, board.scatter, pass), PAPER, true);
  const visible = { value: 1 };
  stage.kit.traverse(object => {
    if (!(object instanceof THREE.Mesh)) return;
    const weight = new Int8Array(object.geometry.attributes.position.count);
    if (/^(cover_|edge_)/.test(object.name)) weight.fill(1);
    object.geometry.setAttribute("terrain", new THREE.BufferAttribute(weight, 1));
  });
  const clay = stage.clay, base = clay.onBeforeCompile;
  clay.customProgramCacheKey = () => "fern-falls";
  clay.onBeforeCompile = (shader, renderer) => {
    base.call(clay, shader, renderer);
    shader.uniforms.lakeHorizon = { value: stage.scene.background };
    shader.uniforms.hills = { value: hills };
    shader.uniforms.valleyMarks = { value: detail };
    shader.uniforms.slopeScale = { value: pass ? 2 : 1 };
    shader.uniforms.onTrail = { value: Number(pass) };
    shader.uniforms.showMarks = visible;
    const vary = "varying vec2 valleyUV; varying float valleyGround; varying float riverEdge;\n";
    shader.vertexShader = vary + "attribute float terrain; uniform float slopeScale; uniform sampler2D hills;\n" + shader.vertexShader
      .replace("#include <beginnormal_vertex>", `#include <beginnormal_vertex>
        valleyGround = terrain;
        valleyUV = vec2(0.);
        riverEdge = 0.;
        float rise = 0.;
        #ifdef USE_INSTANCING
        if (terrain > .5) {
          vec2 at = (instanceMatrix * vec4(position, 1.)).xz;
          valleyUV = (at - ${MARGIN.toFixed(1)}) / ${SPAN.toFixed(1)};
          vec4 section = texture2D(hills, valleyUV);
          rise = 2. * slopeScale * section.r;
          riverEdge = section.a;
          vec2 slope = (section.gb * 255. - 128.) * slopeScale / 64.;
          objectNormal = normalize(objectNormal - transpose(mat3(instanceMatrix)) * vec3(slope.x, 0., slope.y));
        }
        #endif`)
      .replace("#include <begin_vertex>", "#include <begin_vertex>\n transformed.y += rise;");
    shader.fragmentShader = vary + "uniform vec3 lakeHorizon; uniform sampler2D valleyMarks; uniform float onTrail, showMarks;\n" + shader.fragmentShader
      .replace("#include <normal_fragment_maps>", `#include <normal_fragment_maps>
      if (valleyGround * showMarks > .5) {
        vec2 p = clayPosition.xz - ${MARGIN.toFixed(1)};
        vec4 trail = texture2D(valleyMarks, valleyUV);
        float closeUp = smoothstep(.12,.88,clayDents);
        float tool = (trail.r - .502) * closeUp;
        float grit = trail.g * closeUp;
        float lane = smoothstep(.15, .55, riverEdge + .125 * (fine.y - .5));
        float wet = smoothstep(.15, .8, clayGlaze);
        float moss = smoothstep(.26,.79,broad.a + .29*(fine.b-.5));
        vec3 green = mix(vec3(.55,.84,.77),vec3(1.18,1.15,.78),moss);
        vec3 bank = mix(vec3(.71,.87,.63),vec3(1.19,1.08,.82),broad.a);
        vec3 soil = diffuseColor.rgb * mix(green,bank,lane);
        soil *= 1. + tool * .56 + grit * .71;
        vec3 leaf = mix(vec3(.44,.64,.12), vec3(.84,.35,.065),smoothstep(.49,.88,trail.a));
        soil = mix(soil,leaf,trail.a * closeUp * .85 * (1. - onTrail));
        float path = smoothstep(.26,.77,trail.a + .42 * (fine.y - .5) + .24 * (broad.a - .5)) * onTrail;
        vec3 earth = mix(vec3(.19,.085,.04),vec3(.65,.421,.212),.20 + .32 * broad.a + grit * .88);
        soil = mix(soil, earth * (.84 + .32 * broad.b + tool * .24), path);

        // A dark lake, translucent jade shallows and broken strokes of white slip.
        float outlet = smoothstep(15.,23.,p.y);
        float deep = smoothstep(5.,11.2,length((p - vec2(12.,12.))*vec2(1.,outlet)) + broad.a);
        deep = max(deep, 1. - smoothstep(1.,6.,p.y));
        vec3 water = mix(vec3(.011,.255,.232),vec3(.008,.074,.137),deep);
        water = mix(water, vec3(.18,.64,.53), .85 * (1. - smoothstep(.53,1.,riverEdge)));
        float phase = (p.y + .12 * p.x + .19 * sin(2. * p.x) + .4 * broad.b) * 22.;
        float glint = smoothstep(.54,1.,sin(phase)) * smoothstep(.63,.9,broad.a + .27 * (fine.y - .5)) *
          (1. - smoothstep(.8,2.8,fwidth(phase)));
        water *= .79 + .42 * broad.a + .16 * (fine.b - .5);
        water += vec3(.032,.066,.057) * glint * (.82 - .47 * deep);
        float foam = smoothstep(.45,.82,clayGlaze) * (1. - smoothstep(.82,1.,clayGlaze));
        vec3 lake = mix(diffuseColor.rgb,water,.88) + vec3(.26,.39,.33) * foam * (.27 + fine.b) * (.55 + .6 * broad.r);
        diffuseColor.rgb = mix(soil,lake,wet) * (1. - .58 * trail.b);
        float bump = mix(.019 * tool, .00018 * glint, wet);
        vec3 dx = dFdx(-vViewPosition), dy = dFdy(-vViewPosition);
        vec3 tu = cross(dy,normal), tv = cross(normal,dx);
        float area = dot(dx,tu);
        normal = normalize(abs(area)*normal - sign(area)*(dFdx(bump)*tu + dFdy(bump)*tv));
      }`)
      // At Map and on portrait screens the whole water margin can enter the
      // frame. Fade it into the clear colour in the current target's colour space.
      .replace("#include <colorspace_fragment>", `#include <colorspace_fragment>
      if (valleyGround > .5) {
        float horizon = smoothstep(12.,20.,length(clayPosition.xz - vec2(${MARGIN + SPAN / 2}.)));
        gl_FragColor.rgb = mix(gl_FragColor.rgb, linearToOutputTexel(vec4(lakeHorizon,1.)).rgb, horizon);
      }`);
  };
  clay.addEventListener("dispose", () => { hills.dispose(); detail.dispose(); });
  return (state: boolean) => { visible.value = state ? 1 : 0; };
}
