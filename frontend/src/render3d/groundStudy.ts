import * as THREE from "three";
import { frameEntities, type DisplayFrame } from "../replay/types.ts";
import { noise } from "./field.ts";

/** One continuous impression across the map. R is kneaded pigment, G the
 * water margin, B the darker margin round woods and rock, A deposit wear.
 * The first three never depend on a run. A is replaced on a seek. */
export function groundStudy(rows: readonly string[], seed: number) {
  const density = 5, w = rows[0].length * density, h = rows.length * density;
  const pixels = new Uint8Array(w * h * 4);
  const texture = new THREE.DataTexture(pixels, w, h);
  texture.magFilter = texture.minFilter = THREE.LinearFilter;
  const ease = (v: number) => v * v * (3 - 2 * v);
  function wash(x: number, z: number, span: number, salt: number) {
    const u = x / span, v = z / span, i = Math.floor(u), j = Math.floor(v);
    const a = ease(u - i), b = ease(v - j);
    const at = (dx: number, dz: number) => noise(i + dx, j + dz, seed ^ salt);
    return (1 - b) * ((1 - a) * at(0, 0) + a * at(1, 0)) + b * ((1 - a) * at(0, 1) + a * at(1, 1));
  }
  for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) {
    const x = (i + 0.5) / density, z = (j + 0.5) / density;
    const bend = 3 * wash(x, z, 4, 991);
    const value = 0.54 * wash(x + bend, z, 6, 101) + 0.31 * wash(x, z + bend, 2.8, 223)
      + 0.15 * wash(x, z, 1.3, 445);
    pixels[4 * (j * w + i)] = Math.round(255 * ease(value));
  }
  function press(x: number, z: number, channel: number, radius: number) {
    const left = Math.max(0, Math.floor((x - radius) * density));
    const top = Math.max(0, Math.floor((z - radius) * density));
    for (let j = top; j < Math.min(h, (z + radius) * density); j++) {
      for (let i = left; i < Math.min(w, (x + radius) * density); i++) {
        const r = Math.hypot((i + 0.5) / density - x, (j + 0.5) / density - z) / radius;
        if (r >= 1) continue;
        const k = 4 * (j * w + i) + channel;
        pixels[k] = Math.max(pixels[k], Math.round(255 * ease(1 - r)));
      }
    }
  }
  rows.forEach((row, z) => [...row].forEach((tile, x) => {
    if (tile === "~" || tile === "M" || tile === "S") press(x + 0.5, z + 0.5, 1, 3.8);
    if (tile === "W" || tile === "^" || tile === "C") press(x + 0.5, z + 0.5, 2, 2.8);
  }));
  texture.needsUpdate = true;
  let last = "";
  function update(frame: DisplayFrame) {
    const deposits = frameEntities(frame).filter(row => row.archetype_id === "deposit" && row.where.kind === "tile");
    const key = deposits.map(row => row.where.id).join("|");
    if (key === last) return;
    last = key;
    for (let k = 3; k < pixels.length; k += 4) pixels[k] = 0;
    for (const { position } of deposits) press(position.x + 0.5, position.y + 0.5, 3, 1.18);
    texture.needsUpdate = true;
  }
  return { texture, span: new THREE.Vector2(rows[0].length, rows.length), update };
}
