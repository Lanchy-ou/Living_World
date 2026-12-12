import * as THREE from "three";
import type { TerrainField } from "./field.ts";
import type { Look } from "./material.ts";

/** Share the field's indexed sheet with CPU ground queries. */
export function buildGround(field: TerrainField, material: THREE.Material) {
  const { position, color, coverA, coverB, indices } = field.sheet();
  const geo = new THREE.BufferGeometry();
  geo.setAttribute("position", new THREE.BufferAttribute(position, 3));
  geo.setAttribute("color", new THREE.BufferAttribute(color, 3));
  // The ground material inlays the covers from these weights; `color` is their plain blend.
  geo.setAttribute("coverA", new THREE.BufferAttribute(coverA, 4));
  geo.setAttribute("coverB", new THREE.BufferAttribute(coverB, 3));
  geo.setIndex(new THREE.BufferAttribute(indices, 1));
  geo.computeVertexNormals();
  const mesh = new THREE.Mesh(geo, material);
  mesh.receiveShadow = true;
  return mesh;
}

/** Still water level, and the sea margin the depth field covers around the map, in tiles. */
const LEVEL = -0.42, MARGIN = 8;

/**
 * Poured resin: clear over the sand at the bank, tinted deeper with the bed and with the
 * distance from land. The surface carries a meniscus line at the shore and slow sheen.
 */
export function buildWater(field: TerrainField, look: Look) {
  const w = (field.width + 2 * MARGIN) * 4, h = (field.height + 2 * MARGIN) * 4;
  const data = new Uint8Array(w * h * 2), far = new Float32Array(w * h);
  for (let z = 0; z < h; z++) for (let x = 0; x < w; x++) {
    const sea = field.sample((x + 0.5) / 4 - MARGIN, (z + 0.5) / 4 - MARGIN).sea;
    data[(z * w + x) * 2] = Math.round(255 * sea);
    far[z * w + x] = sea < 0.5 ? 0 : 1e9;
  }
  // Two chamfer passes give the distance from land in texels.
  const reach = (x: number, z: number) => x < 0 || z < 0 || x >= w || z >= h ? 1e9 : far[z * w + x];
  for (const dir of [1, -1]) for (let k = 0; k < w * h; k++) {
    const i = dir > 0 ? k : w * h - 1 - k, x = i % w, z = (i - x) / w;
    far[i] = Math.min(far[i], reach(x - dir, z) + 1, reach(x, z - dir) + 1,
      reach(x - dir, z - dir) + 1.414, reach(x + dir, z - dir) + 1.414);
  }
  for (let i = 0; i < w * h; i++) data[i * 2 + 1] = Math.round(255 * Math.min(1, far[i] / 4 / MARGIN));
  const tex = new THREE.DataTexture(data, w, h, THREE.RGFormat);
  tex.minFilter = tex.magFilter = THREE.LinearFilter;
  tex.needsUpdate = true;
  const time = { value: 0 };
  const light = { value: 1 };
  const mat = new THREE.ShaderMaterial({
    transparent: true, depthWrite: false,
    uniforms: { depthField: { value: tex }, stamp: { value: look.stamp }, sky: look.sky, time, light,
      span: { value: new THREE.Vector2(w / 4, h / 4) } },
    vertexShader: `varying vec3 world;
      void main(){ world=(modelMatrix*vec4(position,1.)).xyz;
        gl_Position=projectionMatrix*viewMatrix*vec4(world,1.); }`,
    fragmentShader: `uniform sampler2D depthField, stamp; uniform vec2 span; uniform vec3 sky;
      uniform float time, light; varying vec3 world;
      void main(){
        vec2 p=world.xz;
        vec2 f=texture2D(depthField,(p+${MARGIN}.)/span).rg;
        // Low inland clay can lie below the water plane. Keep the resin offshore.
        ${field.minY < 0 ? "if (f.r < .45) discard;" : ""}
        // The bank profile of the terrain field gives the depth of resin over the bed.
        float t=clamp((f.r-.32)/.36,0.,1.);
        float depth=max(0.,${LEVEL}+1.09*t*t*(3.-2.*t));
        float shelf=smoothstep(.12,.9,f.g);
        // Slow kneaded noise, drifting two ways, tilts the surface in swells several tiles
        // wide. It stays faint: the depth carries the colour, not the swell.
        vec2 a=texture2D(stamp,p/27.+time*vec2(.0008,.0005)).ba-.5;
        vec2 b=texture2D(stamp,vec2(.8*p.x-.6*p.y,.6*p.x+.8*p.y)/19.-time*vec2(.0006,.0009)).ba-.5;
        vec2 wide=texture2D(stamp,vec2(.6*p.x+.8*p.y,.8*p.x-.6*p.y)/61.+time*vec2(.0004,-.0003)).ba-.5;
        vec2 tilt=.6*(a+b)+wide;
        vec3 n=normalize(vec3(tilt.x*.22,1.,tilt.y*.22));
        vec3 eye=isOrthographic ? vec3(viewMatrix[0][2],viewMatrix[1][2],viewMatrix[2][2])
                                : normalize(cameraPosition-world);
        float sheen=smoothstep(-.5,.9,tilt.x*.8-tilt.y*.6)*(.5+.5*pow(max(dot(n,normalize(eye+vec3(-.2,.9,-.38))),0.),40.));
        // Absorption: turquoise over the sand, teal over the bank, a deeper blue offshore.
        vec3 shallow=mix(vec3(.04,.15,.2),vec3(.15,.5,.45),light);
        vec3 body=mix(vec3(.012,.047,.085),vec3(.021,.158,.19),light);
        vec3 deep=mix(vec3(.008,.028,.06),vec3(.012,.086,.131),light);
        vec3 col=mix(mix(shallow,body,smoothstep(.0,.5,depth)),deep,shelf*smoothstep(.4,.66,depth));
        col*=1.+.04*(tilt.x-tilt.y);
        col+=sky*(.015+.014*sheen)*mix(.35,1.,light);
        // The meniscus where the resin climbs the bank, then two faint rings that drift out.
        float lip=exp(-pow(depth/max(.07,2.*fwidth(depth)),2.));
        float rings=0.;
        for(int i=0;i<2;i++){
          float phase=fract(time*.011+.5*float(i)+.6*a.x);
          float at=mix(.07,.4,phase);
          rings+=exp(-pow((depth-at)/.016,2.))*sin(3.1416*phase)*smoothstep(-.05,.2,b.y+.1*a.y);
        }
        col=mix(col,mix(vec3(.3,.42,.5),vec3(.86,.95,.9),light),min(1.,lip+.22*rings));
        // The flat bed is hidden, so the sheet may end one tile past the map.
        float alpha=mix(1.-.92*exp(-5.5*depth),1.,smoothstep(.45,.65,depth));
        gl_FragColor=vec4(col,max(alpha,.9*lip));
        #include <tonemapping_fragment>
        #include <colorspace_fragment>
      }`,
  });
  const geo = new THREE.PlaneGeometry(field.width * 4 + 100, field.height * 4 + 100);
  geo.rotateX(-Math.PI / 2);
  geo.translate(field.width / 2, LEVEL, field.height / 2);
  return { texture: tex, mesh: new THREE.Mesh(geo, mat), light, tick: (t: number) => { time.value = t; } };
}
