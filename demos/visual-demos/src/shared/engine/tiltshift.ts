// Shared tilt-shift lens: a screen-space blur that grows with distance from a horizontal
// focus band. Two separable passes. Text and markers live in the DOM above the canvas, so
// they are never blurred.
import * as THREE from "three";
import { ShaderPass } from "three/examples/jsm/postprocessing/ShaderPass.js";

const TiltShiftShader = {
  uniforms: {
    tDiffuse: { value: null as THREE.Texture | null },
    uDir: { value: new THREE.Vector2(1, 0) },
    uResolution: { value: new THREE.Vector2(1, 1) },
    uFocus: { value: 0.5 },
    uBand: { value: 0.2 },
    uFade: { value: 0.25 },
    uMax: { value: 6.0 },
  },
  vertexShader: /* glsl */ `
    varying vec2 vUv;
    void main() { vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }
  `,
  fragmentShader: /* glsl */ `
    uniform sampler2D tDiffuse;
    uniform vec2 uDir; uniform vec2 uResolution;
    uniform float uFocus; uniform float uBand; uniform float uFade; uniform float uMax;
    varying vec2 vUv;
    void main() {
      float dist = abs(vUv.y - uFocus);
      float r = uMax * smoothstep(uBand, uBand + uFade, dist);
      if (r < 0.15) { gl_FragColor = texture2D(tDiffuse, vUv); return; }
      vec2 stepUv = uDir * (r / 4.0) / uResolution;
      vec4 sum = texture2D(tDiffuse, vUv) * 0.1964825501511404;
      sum += texture2D(tDiffuse, vUv + stepUv * 1.411764705882353) * 0.2969069646728344;
      sum += texture2D(tDiffuse, vUv - stepUv * 1.411764705882353) * 0.2969069646728344;
      sum += texture2D(tDiffuse, vUv + stepUv * 3.2941176470588234) * 0.09447039785044732;
      sum += texture2D(tDiffuse, vUv - stepUv * 3.2941176470588234) * 0.09447039785044732;
      sum += texture2D(tDiffuse, vUv + stepUv * 5.176470588235294) * 0.010381362401148057;
      sum += texture2D(tDiffuse, vUv - stepUv * 5.176470588235294) * 0.010381362401148057;
      gl_FragColor = sum;
    }
  `,
};

export class TiltShift {
  readonly h = new ShaderPass(TiltShiftShader);
  readonly v = new ShaderPass(TiltShiftShader);

  constructor() {
    this.v.uniforms.uDir.value = new THREE.Vector2(0, 1);
  }

  set enabled(on: boolean) {
    this.h.enabled = on;
    this.v.enabled = on;
  }

  setSize(w: number, h: number): void {
    for (const p of [this.h, this.v]) p.uniforms.uResolution.value.set(w, h);
  }

  /** focus: 0 bottom .. 1 top in screen space; maxPx: blur radius in device pixels at the edges. */
  set(focus: number, band: number, maxPx: number): void {
    for (const p of [this.h, this.v]) {
      p.uniforms.uFocus.value = focus;
      p.uniforms.uBand.value = band;
      p.uniforms.uMax.value = maxPx;
    }
  }
}
