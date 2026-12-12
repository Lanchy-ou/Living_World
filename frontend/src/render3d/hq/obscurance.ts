import * as THREE from "three";
import { FullScreenQuad } from "three/examples/jsm/postprocessing/Pass.js";
import { generateMagicSquareNoise, GTAOShader } from "three/examples/jsm/shaders/GTAOShader.js";
import { SAOShader } from "three/examples/jsm/shaders/SAOShader.js";

// A short ray towards the key light. Orthographic depth grows linearly
// away from the eye. Reject both self hits and unrelated foreground layers.
const contact = {
  defines: {},
  uniforms: {
    tDepth: { value: null }, cameraNear: { value: 0 }, cameraFar: { value: 0 },
    cameraProjectionMatrix: { value: new THREE.Matrix4() }, ray: { value: new THREE.Vector3() },
  },
  vertexShader: GTAOShader.vertexShader,
  fragmentShader: `uniform highp sampler2D tDepth; varying vec2 vUv;
    uniform vec3 ray; uniform float cameraNear, cameraFar;
    uniform mat4 cameraProjectionMatrix;
    void main() {
      float span=cameraFar-cameraNear, start=texture2D(tDepth,vUv).r;
      vec2 stepUV=(cameraProjectionMatrix*vec4(ray,0.)).xy*.5;
      float hit=0.;
      for(int i=1; i<=10; i++) {
        float t=float(i)*.022;
        vec2 uv=vUv+stepUV*t;
        float gap=(start-texture2D(tDepth,uv).r)*span-ray.z*t;
        if(gap>.012 && gap<.10) hit=max(hit,1.-t/.23);
      }
      gl_FragColor=vec4(vec3(1.-.55*hit),1.);
    }`,
};

export function obscurance(effect: string, scene: THREE.WebGLRenderTarget, key: THREE.Vector3) {
  const depth = new THREE.DepthTexture(1, 1);
  scene.depthTexture = depth;
  const gtao = effect.startsWith("gtao"), sao = effect.startsWith("sao");
  const scale = effect.endsWith("-half") ? .5 : 1;
  const shader = gtao ? GTAOShader : sao ? SAOShader : contact;
  const noise = gtao && generateMagicSquareNoise();
  // Reuse the beauty pass depth. GTAO already supports depth normals. Give
  // SAO view-space derivatives instead of redrawing the scene for tNormal.
  const pass = new THREE.ShaderMaterial({
    vertexShader: shader.vertexShader,
    fragmentShader: shader.fragmentShader.replace(
      "return unpackRGBToNormal( texture2D( tNormal, screenPosition ).xyz );",
      "return normalize(cross(dFdx(viewPosition),dFdy(viewPosition)));"),
    uniforms: THREE.UniformsUtils.clone(shader.uniforms),
    defines: { ...shader.defines, PERSPECTIVE_CAMERA: 0, NORMAL_VECTOR_TYPE: 0 },
    depthTest: false, depthWrite: false,
  });
  const u = pass.uniforms;
  u.tDepth.value = depth;
  if (gtao) {
    u.tNoise.value = noise;
    u.radius.value = .4;
    u.thickness.value = .45;
    u.scale.value = .85;
  }
  const mask = new THREE.WebGLRenderTarget(1, 1, {
    depthBuffer: false, format: THREE.RedFormat,
    minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter,
  });
  // Depth-aware reconstruction at the full drawing resolution. Gather at
  // mask centres so half resolution doesn't blur the far side across a lip.
  const resolve = new THREE.ShaderMaterial({
    uniforms: { mask: { value: mask.texture }, beauty: { value: scene.texture },
      depth: { value: depth }, span: { value: 0 } },
    depthTest: false, depthWrite: false,
    vertexShader: shader.vertexShader,
    fragmentShader: `uniform sampler2D mask,beauty; uniform highp sampler2D depth;
      uniform float span; varying vec2 vUv;
      void main() {
        vec2 size=vec2(textureSize(mask,0)), p=vUv*size-.5;
        float z=texture2D(depth,vUv).r, shade=0., weight=.01;
        for(int i=-1;i<=1;i++) for(int j=-1;j<=1;j++){
          vec2 q=floor(p+.5)+vec2(i,j);
          vec2 uv=(q+.5)/size;
          float delta=(texture2D(depth,uv).r-z)*span;
          float w=1./(1.+dot(q-p,q-p)+1200.*delta*delta);
          shade+=w*(1.-texture2D(mask,uv).r);
          weight+=w;
        }
        vec4 source=texture2D(beauty,vUv);
        gl_FragColor=vec4(source.rgb*(1.-.8*shade/weight),source.a);
      }`,
  });
  const quad = new FullScreenQuad(pass);
  const saved = new THREE.Color();
  return {
    resize(w: number, h: number) {
      mask.setSize(Math.ceil(w * scale), Math.ceil(h * scale));
      if (gtao) u.resolution.value.set(mask.width, mask.height);
      if (sao) u.size.value.set(mask.width, mask.height);
    },
    draw(renderer: THREE.WebGLRenderer, camera: THREE.OrthographicCamera, result: THREE.WebGLRenderTarget) {
      u.cameraProjectionMatrix.value = camera.projectionMatrix;
      u.cameraNear.value = camera.near;
      u.cameraFar.value = camera.far;
      if (gtao) u.cameraProjectionMatrixInverse.value = camera.projectionMatrixInverse;
      else if (sao) {
        u.cameraInverseProjectionMatrix.value = camera.projectionMatrixInverse;
        u.kernelRadius.value = .4 * mask.height / (camera.top - camera.bottom);
        u.scale.value = 3 * camera.far;
        u.minResolution.value = .008 / camera.far;
        u.bias.value = .02;
        u.intensity.value = 3.5;
      } else u.ray.value.copy(key).transformDirection(camera.matrixWorldInverse);
      resolve.uniforms.span.value = camera.far - camera.near;
      renderer.getClearColor(saved);
      const alpha = renderer.getClearAlpha();
      renderer.setClearColor(0xffffff);
      renderer.setRenderTarget(mask);
      quad.material = pass;
      quad.render(renderer);
      renderer.setClearColor(saved, alpha);
      renderer.setRenderTarget(result);
      quad.material = resolve;
      quad.render(renderer);
    },
    dispose() {
      if (noise) noise.dispose();
      mask.dispose(); pass.dispose(); resolve.dispose(); quad.dispose();
    },
  };
}
