import * as THREE from "three";
import { noise } from "./field.ts";

// A small, tileable height stamp. Fine pores sit in curved ridges left by a thumb.
// Mipmaps naturally remove the impression at map distance.
function makeStamp(): THREE.DataTexture {
  const size = 128;
  const data = new Uint8Array(size * size * 4);
  for (let y = 0; y < size; y++) for (let x = 0; x < size; x++) {
    const u = 2 * Math.PI * x / size, v = 2 * Math.PI * y / size;
    const ridges = Math.sin(12 * u + 2.8 * Math.sin(v) + 1.1 * Math.cos(u + v));
    const grain = noise(x, y, 23) - 0.5;
    const h = Math.round(128 + 40 * ridges + 85 * grain);
    data.set([h, h, h, 255], (x + y * size) * 4);
  }
  const tex = new THREE.DataTexture(data, size, size);
  tex.wrapS = tex.wrapT = THREE.RepeatWrapping;
  tex.generateMipmaps = true;
  tex.magFilter = THREE.LinearFilter;
  tex.minFilter = THREE.LinearMipmapLinearFilter;
  tex.needsUpdate = true;
  return tex;
}



export function clayMaterial(): THREE.MeshStandardMaterial {
  const mat = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.94, metalness: 0 });
  const stamp = makeStamp();
  mat.addEventListener("dispose", () => stamp.dispose());
  mat.onBeforeCompile = (shader) => {
    shader.uniforms.clayStamp = { value: stamp };
    shader.vertexShader = shader.vertexShader
      .replace("#include <common>", "#include <common>\nvarying vec3 clayPosition;")
      .replace("#include <begin_vertex>", "#include <begin_vertex>\nclayPosition = position;");
    shader.fragmentShader = shader.fragmentShader
      .replace("#include <common>", `#include <common>
        uniform sampler2D clayStamp;
        varying vec3 clayPosition;`)
      .replace("#include <normal_fragment_maps>", `#include <normal_fragment_maps>
        // Two oblique projections avoid stretching on vertical or horizontal faces.
        vec3 p = clayPosition * 2.8;
        float grain = texture2D(clayStamp, p.xy + p.z * vec2(.52,.74)).r
                    + texture2D(clayStamp, p.zx + p.y * vec2(-.67,.31)).r - 1.;
        vec3 dx = dFdx(-vViewPosition), dy = dFdy(-vViewPosition);
        vec3 tx = cross(dy,normal), ty = cross(normal,dx);
        float det = dot(dx,tx);
        vec3 slope = (tx*dFdx(grain) + ty*dFdy(grain))*sign(det);
        normal = normalize(abs(det)*normal - .0009*slope);
        diffuseColor.rgb *= 1. + .045*grain;`)
      .replace("#include <lights_fragment_end>", `#include <lights_fragment_end>
        // A warm, broad grazing response approximates light scattered in the clay.
        float rim = pow(1. - max(dot(normal, normalize(vViewPosition)), 0.), 2.);
        reflectedLight.indirectDiffuse += diffuseColor.rgb * vec3(.19,.085,.043) * rim;`);
  };
  return mat;
}
