import * as THREE from "three";
import { FullScreenQuad } from "three/examples/jsm/postprocessing/Pass.js";
import { SMAAPass } from "three/examples/jsm/postprocessing/SMAAPass.js";
import { OutputPass } from "three/examples/jsm/postprocessing/OutputPass.js";
import { ShaderPass } from "three/examples/jsm/postprocessing/ShaderPass.js";
import { FXAAShader } from "three/examples/jsm/shaders/FXAAShader.js";
import { obscurance } from "./obscurance.ts";

const buffer = () => new THREE.WebGLRenderTarget(1, 1, { type: THREE.HalfFloatType, depthBuffer: false });

// A four-frame box filter deliberately exposes the cost of missing motion
// vectors. One jittered draw per frame. All samples expire after four draws.
function history(first: THREE.WebGLRenderTarget) {
  const frames = [first, first.clone(), first.clone(), first.clone()];
  const offsets = [[-.375, -.125], [.125, -.375], [.375, .125], [-.125, .375]];
  const material = new THREE.ShaderMaterial({
    depthTest: false, depthWrite: false,
    uniforms: { frames: { value: frames.map(f => f.texture) }, count: { value: 0 } },
    vertexShader: `varying vec2 vUv;
      void main(){ vUv=uv; gl_Position=vec4(position.xy,0.,1.); }`,
    fragmentShader: `uniform sampler2D frames[4]; uniform float count; varying vec2 vUv;
      void main() {
        vec4 sum=texture2D(frames[0],vUv);
        if(count>1.) sum+=texture2D(frames[1],vUv);
        if(count>2.) sum+=texture2D(frames[2],vUv);
        if(count>3.) sum+=texture2D(frames[3],vUv);
        gl_FragColor=sum/count;
      }`,
  });
  const quad = new FullScreenQuad(material);
  let next = 0;
  return {
    resize(w: number, h: number) {
      for (const frame of frames.slice(1)) frame.setSize(w, h);
      material.uniforms.count.value = next = 0;
    },
    draw(renderer: THREE.WebGLRenderer, scene: THREE.Scene, camera: THREE.OrthographicCamera,
      result: THREE.WebGLRenderTarget) {
      const [x, y] = offsets[next];
      camera.setViewOffset(first.width, first.height, x, y, first.width, first.height);
      renderer.setRenderTarget(frames[next]);
      renderer.render(scene, camera);
      camera.clearViewOffset();
      next = (next + 1) % frames.length;
      material.uniforms.count.value = Math.min(4, material.uniforms.count.value + 1);
      renderer.setRenderTarget(result);
      quad.render(renderer);
    },
    dispose() {
      for (const frame of frames.slice(1)) frame.dispose();
      material.dispose(); quad.dispose();
    },
  };
}

export function postProcess(effect: string, key: THREE.Vector3, amount: number, msaa: boolean) {
  return (target: THREE.WebGLRenderTarget, lens: THREE.ShaderMaterial, output: FullScreenQuad) => {
    const smaa = effect === "smaa" ? new SMAAPass() : undefined;
    const fxaa = effect === "fxaa" ? new ShaderPass(FXAAShader) : undefined;
    const encode = fxaa && new OutputPass();
    const encoded = fxaa && new THREE.WebGLRenderTarget(1, 1, { depthBuffer: false });
    if (fxaa) fxaa.renderToScreen = true;
    if (msaa) target.samples = 4;
    if (smaa || fxaa || effect === "taa" || effect === "noaa") target.samples = 0;
    const taa = effect === "taa" ? history(target) : undefined;
    const ao = /^(sao|gtao|contact)/.test(effect) ? obscurance(effect, target, key) : undefined;
    const result = smaa || fxaa || taa || ao ? buffer() : undefined;
    // 'off' nulls just the blur. Preserve linear resolve, MSAA and output transfer.
    return {
      resize(w: number, h: number) {
        target.setSize(w, h);
        lens.uniforms.pixel.value.set(1 / w, 1 / h);
        result?.setSize(w, h);
        encoded?.setSize(w, h);
        fxaa?.uniforms.resolution.value.set(1 / w, 1 / h);
        smaa?.setSize(w, h);
        taa?.resize(w, h);
        ao?.resize(w, h);
      },
      draw(renderer: THREE.WebGLRenderer, scene: THREE.Scene, camera: THREE.OrthographicCamera, strength: number) {
        if (!strength && !effect) {
          renderer.render(scene, camera);
          return;
        }
        lens.uniforms.radius.value = strength * renderer.getPixelRatio() * amount;
        if (taa) {
          taa.draw(renderer, scene, camera, result!);
        } else {
          renderer.setRenderTarget(target);
          renderer.render(scene, camera);
          smaa?.render(renderer, result!, target, 0, false);
          ao?.draw(renderer, camera, result!);
        }
        if (fxaa) {
          // FXAA works on encoded sRGB. Tone map once, after the linear lens.
          renderer.setRenderTarget(result!);
          output.render(renderer);
          encode!.render(renderer, encoded!, result!, 0, false);
          fxaa.render(renderer, result!, encoded!, 0, false);
        } else {
          lens.uniforms.sceneColor.value = (result ?? target).texture;
          renderer.setRenderTarget(null);
          output.render(renderer);
        }
      },
      dispose() {
        ao?.dispose(); taa?.dispose(); smaa?.dispose(); fxaa?.dispose(); encode?.dispose();
        result?.dispose(); encoded?.dispose(); target.dispose(); lens.dispose(); output.dispose();
      },
    };
  };
}
