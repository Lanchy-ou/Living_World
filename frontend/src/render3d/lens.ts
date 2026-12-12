import * as THREE from "three";
import { FXAAPass } from "three/examples/jsm/postprocessing/FXAAPass.js";
import { GTAOPass } from "three/examples/jsm/postprocessing/GTAOPass.js";
import { OutputPass } from "three/examples/jsm/postprocessing/OutputPass.js";
import { FullScreenQuad } from "three/examples/jsm/postprocessing/Pass.js";
import { SMAAPass } from "three/examples/jsm/postprocessing/SMAAPass.js";
import { quality } from "./quality.ts";
import { noise } from "./field.ts";
import { study } from "./study.ts";
import { WATER_LEVEL } from "./surface.ts";

export function makeLens(seed = 0) {
  const { samples, occlusion, smoothing, focus } = quality.post;
  const day = { value: 1 };
  // Three r187 generates a random simplex texture in the constructor. Supply
  // the denoiser's rotations from the map instead, including on a fresh load.
  class MapOcclusion extends GTAOPass {
    _generateNoise(side = 64) {
      const data = Uint8Array.from({ length: side * side * 4 }, (_, i) => 256 * noise(i, 51, seed));
      const texture = new THREE.DataTexture(data, side, side);
      texture.wrapS = texture.wrapT = THREE.RepeatWrapping;
      texture.needsUpdate = true;
      return texture;
    }
  }
  // QX-01: with occlusion, a smoothing pass or depth focus the frame goes through the target
  // at every stop.
  const staged = occlusion !== undefined || smoothing !== null || focus !== undefined || study.air || study.grade;
  const depth = focus || study.air ? new THREE.DepthTexture(1, 1) : undefined;
  const target = new THREE.WebGLRenderTarget(1, 1, { type: THREE.HalfFloatType, samples, ...depth && { depthTexture: depth } });
  const lens = new THREE.ShaderMaterial({
    uniforms: {
      sceneColor: { value: target.texture }, pixel: { value: new THREE.Vector2() },
      radius: { value: 0 }, band: { value: 0.32 },
      sceneDepth: { value: depth ?? null }, focus: { value: new THREE.Vector3() },
      day, air: { value: new THREE.Vector3() },
    },
    defines: { ...focus && { DEPTH_FOCUS: "" }, ...study.air && { AIR: "" }, ...study.grade && { GRADE: "" } },
    depthTest: false, depthWrite: false,
    vertexShader: `varying vec2 vUv;
      void main(){ vUv=uv; gl_Position=vec4(position.xy,0.,1.); }`,
    fragmentShader: `uniform sampler2D sceneColor; uniform vec2 pixel;
      uniform float radius, band; varying vec2 vUv;
      uniform sampler2D sceneDepth;
      uniform vec3 air;
      uniform float day;
      #ifdef DEPTH_FOCUS
        // QX-01: blur grows with the distance, along the view, from the plane in focus.
        // focus: depth-buffer value in focus, in-focus half range, radius in pixels per unit.
        uniform vec3 focus;
        vec4 gather(float r){
          vec4 sum=.2*texture2D(sceneColor,vUv);
          for(int i=0;i<8;i++){
            float a=float(i)*2.39996+.5;
            sum+=.1*texture2D(sceneColor,vUv+r*sqrt((float(i)+.5)/8.)*vec2(cos(a),sin(a))*pixel);
          }
          return sum;
        }
      #endif
      void main(){
        #ifdef DEPTH_FOCUS
          float away=max(0.,abs(texture2D(sceneDepth,vUv).r-focus.x)-focus.y);
          float r=min(focus.z*away,radius*4.);
          vec4 center=r>.15?gather(r):texture2D(sceneColor,vUv);
        #else
        float r=radius*smoothstep(band,band+.25,abs(vUv.y-.5));
        vec4 center=texture2D(sceneColor,vUv);
        if(r>.15){
          vec2 d=.66*r*pixel;
          center=.36*center+.16*(texture2D(sceneColor,vUv+d)+texture2D(sceneColor,vUv-d)
                   +texture2D(sceneColor,vUv+vec2(d.x,-d.y))+texture2D(sceneColor,vUv+vec2(-d.x,d.y)));
        }
        #endif
        #ifdef AIR
          // Orthographic depth relative to the target. At 45 degrees the
          // vertical screen component minus this depth recovers world height.
          float dz=texture2D(sceneDepth,vUv).r*air.y-air.x;
          // Transparent resin doesn't write depth. Stop at its plane, even
          // beyond the seabed mesh, so the sheet edge never shows in the fog.
          float vertical=(vUv.y-.5)*air.z;
          dz=min(dz,vertical+${(-WATER_LEVEL * Math.SQRT2).toFixed(6)});
          float height=(vertical-dz)*.707107;
          float farSide=smoothstep(-.18,.62,dz/air.z);
          float haze=farSide*mix(.045,.19,smoothstep(12.,40.,air.z))
                     *mix(1.,.58,smoothstep(0.,2.6,height));
          center.rgb=mix(center.rgb,mix(vec3(.069,.115,.22),vec3(.51,.69,.82),day),haze);
          vec2 edge=vUv-.5;
          center.rgb*=1.-.20*smoothstep(.09,.49,dot(edge,edge));
        #endif
        #ifdef GRADE
          float y=dot(center.rgb,vec3(.2126,.7152,.0722));
          center.rgb=mix(vec3(y),center.rgb,1.08)*mix(vec3(.93,1.,1.12),vec3(1.04,1.,.93),day)
                     +vec3(.014,.021,.038)*(1.-smoothstep(.04,.3,y));
        #endif
        gl_FragColor=center;
        #include <tonemapping_fragment>
        #include <colorspace_fragment>
      }`,
  });
  const output = new FullScreenQuad(lens);
  // QX-01 passes, three's own. Occlusion multiplies the lit frame; SMAA works on the linear
  // frame before the lens; FXAA works on the finished picture, so the lens then writes a
  // linear frame that OutputPass tone-maps for it.
  const plain = () => new THREE.WebGLRenderTarget(1, 1, { type: THREE.HalfFloatType, depthBuffer: false });
  const shaded = occlusion && plain(), smoothed = smoothing && plain();
  const finished = smoothing === "fxaa" ? new THREE.WebGLRenderTarget(1, 1, { depthBuffer: false }) : undefined;
  const smaa = smoothing === "smaa" ? new SMAAPass() : undefined;
  const fxaa = finished && new FXAAPass(), develop = finished && new OutputPass();
  if (fxaa) fxaa.renderToScreen = true;
  let gtao: GTAOPass | undefined;
  const size = new THREE.Vector2(1, 1), toward = new THREE.Vector3();
  return {
    day,
    resize(w: number, h: number) {
      size.set(w, h);
      target.setSize(w, h);
      lens.uniforms.pixel.value.set(1 / w, 1 / h);
      shaded?.setSize(w, h); smoothed?.setSize(w, h); finished?.setSize(w, h);
      smaa?.setSize(w, h); fxaa?.setSize(w, h);
      if (occlusion) gtao?.setSize(Math.round(w * occlusion.scale), Math.round(h * occlusion.scale));
    },
    draw(renderer: THREE.WebGLRenderer, scene: THREE.Scene, camera: THREE.Camera, strength: number) {
      if (strength > 0 || staged) {
        lens.uniforms.radius.value = strength * renderer.getPixelRatio();
        renderer.setRenderTarget(target);
        renderer.render(scene, camera);
        let frame = target;
        if (occlusion && shaded) {
          if (!gtao) {
            const Pass = study.ao ? MapOcclusion : GTAOPass;
            gtao = new Pass(scene, camera, Math.round(size.x * occlusion.scale), Math.round(size.y * occlusion.scale));
            gtao.updateGtaoMaterial({ radius: occlusion.radius });
            gtao.blendIntensity = occlusion.strength;
          }
          gtao.render(renderer, shaded, frame, 0, false);
          frame = shaded;
        }
        if (smaa && smoothed) {
          smaa.render(renderer, smoothed, frame, 0, false);
          frame = smoothed;
        }
        lens.uniforms.sceneColor.value = frame.texture;
        if (focus || study.air) {
          // In focus: the ground at the middle of the frame.
          const ortho = camera as THREE.OrthographicCamera, range = ortho.far - ortho.near;
          const at = ortho.position.y / -ortho.getWorldDirection(toward).y;
          lens.uniforms.air.value.set(at - ortho.near, range, 2 * ortho.top);
          if (focus) lens.uniforms.focus.value.set((at - ortho.near) / range, focus.range / range,
            focus.strength * range * renderer.getPixelRatio());
        }
        if (fxaa && develop && smoothed && finished) {
          renderer.setRenderTarget(smoothed);
          output.render(renderer);
          develop.render(renderer, finished, smoothed, 0, false);
          fxaa.render(renderer, finished, finished, 0, false);
        } else {
          renderer.setRenderTarget(null);
          output.render(renderer);
        }
      } else {
        renderer.render(scene, camera);
      }
    },
    dispose() {
      target.dispose(); lens.dispose(); output.dispose();
      depth?.dispose(); shaded?.dispose(); smoothed?.dispose(); finished?.dispose();
      gtao?.dispose(); smaa?.dispose(); fxaa?.dispose(); develop?.dispose();
    },
  };
}
