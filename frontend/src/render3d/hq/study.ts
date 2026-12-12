import * as THREE from "three";
import { YAW } from "../field.ts";
import { postProcess } from "./post.ts";

// The test rig and the dev server use the very same paths. No persistence,
// adapter selection, external environment file or replay-dependent switches.
export function experiment(search: string) {
  const query = new URLSearchParams(search);
  const has = (name: string) => query.has("hq-" + name);
  const effect = ["resolve", "noaa", "smaa", "fxaa", "taa", "contact",
    "sao", "sao-half", "gtao", "gtao-half"].find(has);
  const blur = has("off") ? 0 : has("gentle") ? .38 : 1;
  const msaa = has("msaa");
  let light: ((day: number) => void) | undefined;
  const key = new THREE.Vector3();

  return {
    post: effect || blur !== 1 || msaa ? postProcess(effect ?? "", key, blur, msaa) : undefined,
    setup(renderer: THREE.WebGLRenderer, scene: THREE.Scene, sun: THREE.DirectionalLight,
      hemi: THREE.HemisphereLight, clay: THREE.MeshStandardMaterial,
      sheet: THREE.MeshStandardMaterial, signal: AbortSignal) {
      if (has("dpr")) renderer.setPixelRatio(1.5);
      if (has("size")) sun.shadow.mapSize.setScalar(4096);
      if (has("bias")) sun.shadow.normalBias = .003;
      if (has("soft")) sun.shadow.radius = 4.8;
      if (has("vsm")) renderer.shadowMap.type = THREE.VSMShadowMap;
      if (has("agx")) renderer.toneMapping = THREE.AgXToneMapping;
      if (has("neutral")) renderer.toneMapping = THREE.NeutralToneMapping;
      if (has("exposure")) renderer.toneMappingExposure = 1.2;
      if (has("linear")) renderer.outputColorSpace = THREE.LinearSRGBColorSpace;

      if (has("aniso") || has("mip") || has("stamp")) {
        const filter = (stamp: THREE.DataTexture) => {
          if (has("stamp")) stamp.colorSpace = THREE.SRGBColorSpace;
          if (has("aniso")) stamp.anisotropy = 1;
          if (has("mip")) {
            stamp.generateMipmaps = false;
            stamp.minFilter = THREE.LinearFilter;
          }
        };
        filter(clay.userData.look.stamp);
        const compile = sheet.onBeforeCompile;
        sheet.onBeforeCompile = (shader, gl) => {
          compile.call(sheet, shader, gl);
          filter(shader.uniforms.clayMarks.value);
        };
      }
      if (has("sky") || has("replace")) {
        const env = watchSky(renderer);
        scene.environment = env.texture;
        const replace = has("replace");
        light = day => {
          // A fixed, diffuse studio above the island. Scale with daylight to
          // keep the reflection out of the moonlit shadows.
          scene.environmentIntensity = (replace ? .30 : .08) * (.19 + .81 * day);
          if (replace) hemi.intensity = 0;
        };
        signal.addEventListener("abort", () => env.dispose(), { once: true });
      }
    },
    light(day: number) {
      key.set(-.5, .74 - 1.2 * day * (1 - day), .45).normalize();
      light?.(day);
    },
    fit(camera: THREE.OrthographicCamera, x: THREE.Vector3, y: THREE.Vector3,
      width: number, depth: number) {
      if (!has("fit")) return;
      // Project the visible ground rectangle onto each sun axis. At 45°
      // every tile of height also shifts the footprint a tile toward us.
      // Leave headroom for the cottage and retain the stage's snapped centre.
      const c = Math.cos(YAW), s = Math.sin(YAW);
      const reach = (a: THREE.Vector3) => {
        const back = a.x * s + a.z * c;
        return Math.abs(a.x * c - a.z * s) * width / 2 + Math.abs(back) * depth / 2
          + Math.abs(back + a.y) * 3.5 + .25;
      };
      camera.right = reach(x); camera.left = -camera.right;
      camera.top = reach(y); camera.bottom = -camera.top;
    },
  };
}

function watchSky(renderer: THREE.WebGLRenderer) {
  const width = 256, height = 128;
  const pixels = new Float32Array(width * height * 4);
  const sky = new THREE.Color("#CFE6F2"), ground = new THREE.Color("#D8C3AA");
  const sun = new THREE.Color("#FFEBD0"), rim = new THREE.Color("#DCE9F7");
  const colour = new THREE.Color();
  for (let y = 0; y < height; y++) {
    const elevation = ((y + .5) / height - .5) * Math.PI;
    for (let x = 0; x < width; x++) {
      const azimuth = ((x + .5) / width - .5) * Math.PI * 2;
      const up = Math.sin(elevation);
      const strip = Math.exp(-(((up - .48) / .22) ** 2)) * Math.max(0, Math.cos(azimuth + 1.25)) ** 8;
      colour.copy(ground).lerp(sky, THREE.MathUtils.smoothstep(up, -.45, .6))
        .lerp(rim, .4 * Math.exp(-12 * up * up));
      const gain = 2.5 * strip;
      pixels.set([colour.r + gain * sun.r, colour.g + gain * sun.g, colour.b + gain * sun.b, 1],
        (y * width + x) * 4);
    }
  }
  const source = new THREE.DataTexture(pixels, width, height, THREE.RGBAFormat, THREE.FloatType);
  source.mapping = THREE.EquirectangularReflectionMapping;
  source.colorSpace = THREE.LinearSRGBColorSpace;
  source.needsUpdate = true;
  const generator = new THREE.PMREMGenerator(renderer);
  const map = generator.fromEquirectangular(source);
  generator.dispose();
  source.dispose();
  return map;
}
