import * as THREE from "three";
import { MARGIN } from "./coveLayout.ts";
import { PAPER, pressBeach, SPAN } from "./covePress.ts";
import type { KitStage } from "../biomes/stage.ts";

// Extend the kit's one clay program on this board only. Tag the ground at all
// three levels. Props and the glazed pools keep their original surface.
export function inlay(stage: KitStage, seed: number, night: boolean) {
  const stamp = new THREE.DataTexture(pressBeach(seed), PAPER, PAPER);
  stamp.generateMipmaps = true;
  stamp.magFilter = THREE.LinearFilter;
  stamp.minFilter = THREE.LinearMipmapLinearFilter;
  stamp.anisotropy = 4;
  stamp.needsUpdate = true;
  const show = { value: 1 };
  stage.kit.traverse(object => {
    if (!(object instanceof THREE.Mesh)) return;
    const ground = /^(cover_|edge_)/.test(object.name);
    const weights = new Int8Array(object.geometry.attributes.position.count);
    if (ground) weights.fill(object.name.startsWith("cover_tidepool_") ? 2 : 1);
    // Negative indices mark only the buildings with glazed panes.
    if (object.name.startsWith("shore_cottage")) weights.fill(-1);
    if (object.name.startsWith("harbour_beacon")) weights.fill(-2);
    object.geometry.setAttribute("beach", new THREE.BufferAttribute(weights, 1));
  });
  const clay = stage.clay;
  const base = clay.onBeforeCompile;
  clay.customProgramCacheKey = () => night ? "cove-night" : "cove-day";
  clay.onBeforeCompile = (shader, renderer) => {
    base.call(clay, shader, renderer);
    shader.uniforms.impression = { value: stamp };
    shader.uniforms.showMarks = show;
    shader.vertexShader = "attribute float beach; varying float onBeach;\n" + shader.vertexShader
      .replace("#include <begin_vertex>", "#include <begin_vertex>\n onBeach = beach;");
    shader.fragmentShader = "uniform sampler2D impression; uniform float showMarks; varying float onBeach;\n"
      + shader.fragmentShader.replace("#include <normal_fragment_maps>", `#include <normal_fragment_maps>
      if (onBeach * showMarks > 0.5) {
        vec2 at = clayPosition.xz - ${MARGIN.toFixed(1)};
        vec4 tool = texture2D(impression, at / ${SPAN.toFixed(1)});
        float swell = (broad.a - .5) * .13 + (fine.b - .5) * .05;
        vec2 edge = abs(fract(at + .5) - .5);
        float border = onBeach > 1.5 ? smoothstep(.415,.49,max(edge.x,edge.y)) : 1.;
        float field = tool.b + swell;
        float sand = smoothstep(.17,.34, field);
        float dry = (1. - smoothstep(.25,.83,clayGlaze)) * border;
        float damp = smoothstep(.485,.702,field) * sand * dry;
        float lane = smoothstep(.14,.76,tool.a + .12 * (fine.g - .5) + swell);
        float focus = smoothstep(.08,.9,clayDents);
        float ink = (tool.g - .5) * focus;
        float lift = (tool.r - .5) * focus;
        // Shallow ribs follow the beach. A broken crest is strongest just
        // above the water. Fade before the frequency exceeds the pixel grid.
        float phase = 32. * (at.y + .32 * at.x) + 6. * broad.b + 3. * fine.b;
        float ribs = sin(phase) * smoothstep(.30,.64,broad.a)
          * (1. - smoothstep(.85,2.35,fwidth(phase))) * sand * (1. - lane);
        float crest = smoothstep(.62,.9,clayGlaze) * (1. - smoothstep(.9,1.,clayGlaze));
        vec3 fibre = mix(vec3(.59,.84,.88),vec3(1.09,1.03,.78),smoothstep(.21,.84,broad.a));
        vec3 wash = mix(fibre,vec3(1.02,.92,.79),sand);
        wash *= 1. + ink * .91 + lift * .25 + .073 * ribs;
        wash *= mix(vec3(1.), vec3(.53,.57,.62), damp);
        vec3 face = mix(diffuseColor.rgb, diffuseColor.rgb * wash, dry);
        vec3 stone = mix(vec3(.34,.179,.088),vec3(.62,.482,.324),smoothstep(.1,.8,ink*.74 + lift));
        face = mix(face, stone * (.79 + .26 * broad.a + ink * .52), lane * dry * .97);
        // The shallows darken beyond the beach. Keep the original glazed rim.
        float sea = border * smoothstep(.72,1.,field) * (1. - dry);
        vec2 offset = at - vec2(9.,9.);
        float depth = smoothstep(5.2,12.8,length(offset) + broad.a * 1.6);
        face *= mix(vec3(1.),mix(vec3(.52,.88,.94),vec3(.16,.44,.59),depth),sea);
        diffuseColor.rgb = face + vec3(.19,.22,.19) * crest * border * (.47 + fine.b);
        float press = dry * (.022 * lift + .003 * ribs - .012 * lane);
        vec3 dx = dFdx(-vViewPosition), dy = dFdy(-vViewPosition);
        vec3 tu = cross(dy,normal), tv = cross(normal,dx);
        float area = dot(dx,tu);
        normal = normalize(abs(area)*normal - sign(area)*(dFdx(press)*tu + dFdy(press)*tv));
        roughnessFactor *= 1. - damp * .56;
      }`);
    if (night) {
      shader.fragmentShader = shader.fragmentShader.replace("#include <lights_fragment_end>", `#include <lights_fragment_end>
        // Illuminate the amber panes, not the white shutters or floating corks.
        if (onBeach < -.5) {
          float tower = step(1.5, -onBeach);
          float amber = smoothstep(.08,.30,diffuseColor.r - diffuseColor.b)
            * smoothstep(.08,.27,diffuseColor.g) * smoothstep(.34,.46,clayGlaze);
          float panes = step(mix(.53,2.8,tower),clayPosition.y)
            * (1. - step(mix(1.18,3.55,tower),clayPosition.y));
          totalEmissiveRadiance += vec3(1.,.42,.085) * amber * panes * mix(1.65,3.4,tower);
        }`);
    }
  };
  clay.needsUpdate = true;
  clay.addEventListener("dispose", () => stamp.dispose());
  return (state: boolean) => { show.value = state ? 1 : 0; };
}
