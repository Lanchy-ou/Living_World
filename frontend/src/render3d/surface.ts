import * as THREE from "three";
import type { TerrainField } from "./field.ts";

export function buildGround(field: TerrainField, material: THREE.Material) {
  const w = field.width + 2, h = field.height + 2;
  const geo = new THREE.PlaneGeometry(w, h, w * 4, h * 4);
  geo.rotateX(-Math.PI / 2);
  geo.translate(field.width / 2, 0, field.height / 2);
  const positions = geo.attributes.position;
  const colors = new Float32Array(positions.count * 3);
  for (let i = 0; i < positions.count; i++) {
    const x = positions.getX(i), z = positions.getZ(i);
    const sample = field.sample(x, z);
    positions.setY(i, sample.y);
    colors.set(sample.rgb, i * 3);
  }
  geo.setAttribute("color", new THREE.BufferAttribute(colors, 3));
  geo.computeVertexNormals();
  const mesh = new THREE.Mesh(geo, material);
  mesh.receiveShadow = true;
  return mesh;
}

export function buildWater(field: TerrainField) {
  const w = (field.width + 2) * 4, h = (field.height + 2) * 4;
  const depths = new Uint8Array(w*h);
  for (let z = 0; z < h; z++) for (let x = 0; x < w; x++) {
    const sea = field.sample((x + 0.5) / 4 - 1, (z + 0.5) / 4 - 1).sea;
    depths[z*w+x] = Math.round(255*sea);
  }
  const tex = new THREE.DataTexture(depths,w,h,THREE.RedFormat);
  tex.minFilter = tex.magFilter = THREE.LinearFilter;
  tex.needsUpdate = true;
  const time = {value: 0};
  const light = {value: 1};
  const mat = new THREE.ShaderMaterial({
    transparent: true, depthWrite: false,
    uniforms: {depthField: {value: tex}, span: {value: new THREE.Vector2(field.width+2, field.height+2)}, time, light},
    vertexShader: `varying vec3 world;
      void main(){ world=(modelMatrix*vec4(position,1.)).xyz;
        gl_Position=projectionMatrix*viewMatrix*vec4(world,1.); }`,
    fragmentShader: `uniform sampler2D depthField; uniform vec2 span; uniform float time, light; varying vec3 world;
      void main(){
        vec2 p=world.xz;
        float depth=texture2D(depthField,(p+1.)/span).r - .425;
        float body=smoothstep(-.01,.32,depth);
        vec2 ripple=vec2(sin(p.x*.71+p.y*.29+time*.24),cos(p.y*.65-p.x*.19+time*.21));
        vec3 n=normalize(vec3(ripple.x*.036,1.,ripple.y*.052));
        vec3 eye=isOrthographic ? vec3(viewMatrix[0][2],viewMatrix[1][2],viewMatrix[2][2])
                                : normalize(cameraPosition-world);
        vec3 refl=reflect(-eye,n);
        float gloss=pow(max(dot(refl,normalize(vec3(-.38,.73,-.59))),0.),95.);
        float lip=exp(-80.*abs(depth-.016));
        vec3 edge=mix(vec3(.033,.112,.15),vec3(.095,.34,.32),light);
        vec3 deep=mix(vec3(.009,.029,.056),vec3(.014,.085,.101),light);
        vec3 col=mix(edge,deep,body);
        float glint = sin(p.x*1.35+p.y*2.61+1.8*sin(p.x*.66-p.y*.41+time*.15));
        float shelf = exp(-12.*abs(depth-.085));
        col+=(vec3(.033,.042,.045)*gloss + vec3(.18,.21,.18)*lip
              + vec3(.035,.06,.055)*pow(max(glint,0.),10.)*shelf)*mix(.3,1.,light);
        gl_FragColor=vec4(col,mix(.72,1.,smoothstep(.0,.22,depth)));
        #include <tonemapping_fragment>
        #include <colorspace_fragment>
      }`,
  });
  const geo = new THREE.PlaneGeometry(field.width * 4 + 100, field.height * 4 + 100);
  geo.rotateX(-Math.PI/2);
  geo.translate(field.width / 2,-.42,field.height / 2);
  return {texture: tex, mesh: new THREE.Mesh(geo,mat), light, tick: (t: number) => { time.value=t; }};
}
