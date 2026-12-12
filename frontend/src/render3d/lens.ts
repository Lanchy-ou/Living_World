import * as THREE from "three";
import { FullScreenQuad } from "three/examples/jsm/postprocessing/Pass.js";
import type { experiment } from "./hq/study.ts";

export function makeLens(samples: 2 | 4 = 2) {
  const target = new THREE.WebGLRenderTarget(1, 1, { type: THREE.HalfFloatType, samples });
  const lens = new THREE.ShaderMaterial({
    uniforms: {
      sceneColor: { value: target.texture }, pixel: { value: new THREE.Vector2() },
      radius: { value: 0 }, band: { value: 0.32 }
    },
    depthTest: false, depthWrite: false,
    vertexShader: `varying vec2 vUv;
      void main(){ vUv=uv; gl_Position=vec4(position.xy,0.,1.); }`,
    fragmentShader: `uniform sampler2D sceneColor; uniform vec2 pixel;
      uniform float radius, band; varying vec2 vUv;
      void main(){
        float r=radius*smoothstep(band,band+.25,abs(vUv.y-.5));
        vec4 center=texture2D(sceneColor,vUv);
        if(r>.15){
          vec2 d=.66*r*pixel;
          center=.36*center+.16*(texture2D(sceneColor,vUv+d)+texture2D(sceneColor,vUv-d)
                   +texture2D(sceneColor,vUv+vec2(d.x,-d.y))+texture2D(sceneColor,vUv+vec2(-d.x,d.y)));
        }
        gl_FragColor=center;
        #include <tonemapping_fragment>
        #include <colorspace_fragment>
      }`,
  });
  const output = new FullScreenQuad(lens);
  const api = {
    resize(w: number, h: number) {
      target.setSize(w, h);
      lens.uniforms.pixel.value.set(1 / w, 1 / h);
    },
    draw(renderer: THREE.WebGLRenderer, scene: THREE.Scene, camera: THREE.Camera, strength: number) {
      if (strength > 0) {
        lens.uniforms.radius.value = strength * renderer.getPixelRatio();
        renderer.setRenderTarget(target);
        renderer.render(scene, camera);
        renderer.setRenderTarget(null);
        output.render(renderer);
      } else {
        renderer.render(scene, camera);
      }
    },
    dispose() { target.dispose(); lens.dispose(); output.dispose(); },
  };
  type Post = NonNullable<ReturnType<typeof experiment>["post"]>;
  const lensApi: typeof api & { configure?: (post: Post) => void } = api;
  if (import.meta.env.DEV) {
    lensApi.configure = post => Object.assign(api, post(target, lens, output));
  }
  return lensApi;
}
