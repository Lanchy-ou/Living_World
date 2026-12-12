/** Visual tile units per recorded level. This is a display scale, not a physical unit. */
export const LEVEL_HEIGHT = 0.42;
type Elevations = readonly (readonly number[])[];

// A shared derivative at each centre. Stop at extrema and plateaux. The two inner
// Bezier handles each travel at most half a neighbour's height difference, so even
// the sum of the x and z handles stays within the four corner heights.
function tangent(a: number, b: number) {
  if (a * b <= 0) return 0;
  return Math.sign(a) * Math.min(Math.abs(a + b) / 2, 1.5 * Math.min(Math.abs(a), Math.abs(b)));
}

/** C1 bicubic Hermite patches between tile centres, with zero mixed derivatives. */
export function relief(rows: readonly string[], elevations?: Elevations) {
  let low = Infinity, high = -Infinity;
  const levels = elevations?.map((row, j) => row.map((h, i) => {
    if (rows[j][i] === "~") return 0;
    low = Math.min(low, h);
    high = Math.max(high, h);
    return h;
  }));
  const at = (i: number, j: number) => levels?.[j]?.[i] ?? 0;
  const knots = levels?.map((row, j) => row.map((h, i) => ({
    h, dx: tangent(h - at(i - 1, j), at(i + 1, j) - h), dz: tangent(h - at(i, j - 1), at(i, j + 1) - h),
  })));
  function lift(x: number, z: number, sea: number) {
    if (!knots || sea >= 0.46) return 0;
    const left = Math.floor(x - 0.5), top = Math.floor(z - 0.5);
    let level = 0;
    for (let j = top; j <= top + 1; j++) for (let i = left; i <= left + 1; i++) {
      const knot = knots[j]?.[i];
      if (!knot) continue;
      const u = x - i - 0.5, v = z - j - 0.5;
      const a = 1 - Math.abs(u), b = 1 - Math.abs(v);
      level += a * a * b * b * ((3 - 2 * a) * (3 - 2 * b) * knot.h
        + u * (3 - 2 * b) * knot.dx + v * (3 - 2 * a) * knot.dz);
    }
    // Fade at the rolled bank, beyond every land centre and before the waterline.
    const t = Math.max(0, (sea - 0.3) / 0.16);
    return LEVEL_HEIGHT * level * (1 - t * t * (3 - 2 * t));
  }
  const minY = low === Infinity ? 0 : LEVEL_HEIGHT * low, maxY = high === -Infinity ? 0 : LEVEL_HEIGHT * high;
  return { minY, maxY, hasRelief: minY !== 0 || maxY !== 0, lift };
}

interface Profile {
  width: number;
  height: number;
  sample(x: number, z: number): { y: number; bank: number; cover: number[]; rgb: number[] };
}

/** Lattice units per tile. Leaves are squares of a whole tile, a quarter or an eighth. */
const UNIT = 16;

/**
 * The island sheet. A level tile whose cover is one clay throughout is a single fan; other tiles
 * are 4 x 4 cells, and cells on slopes or crossing the waterline are split again so the bank keeps a
 * smooth outline. Every point a neighbour puts on a leaf's border is a corner of its fan,
 * so the sheet has no T-junctions.
 */
export function groundSheet(field: Profile) {
  const stride = (field.width + 3) * UNIT;
  const index = new Map<number, number>();
  const position: number[] = [], color: number[] = [], coverA: number[] = [], coverB: number[] = [];
  const heights: number[] = [], banks: number[] = [], pure: number[] = [];
  function vertex(x: number, z: number) {
    const key = (z + UNIT) * stride + x + UNIT;
    let at = index.get(key);
    if (at === undefined) {
      const sample = field.sample(x / UNIT, z / UNIT);
      index.set(key, at = heights.length);
      position.push(x / UNIT, sample.y, z / UNIT);
      color.push(...sample.rgb);
      coverA.push(...sample.cover.slice(0, 4));
      coverB.push(...sample.cover.slice(4));
      heights.push(sample.y);
      banks.push(sample.bank);
      const lead = sample.cover.findIndex(share => share > 0.9999);
      pure.push(lead);
    }
    return at;
  }
  const leaves: number[][] = [], corners = new Set<number>();
  const leaf = (x: number, z: number, size: number) => {
    leaves.push([x, z, size]);
    for (const [cx, cz] of [[x, z], [x + size, z], [x, z + size], [x + size, z + size]]) corners.add((cz + UNIT) * stride + cx + UNIT);
  };
  const quarter = UNIT / 4, eighth = UNIT / 8;
  for (let j = -1; j <= field.height; j++) for (let i = -1; i <= field.width; i++) {
    const x = i * UNIT, z = j * UNIT;
    const grid: number[] = [];
    for (let b = 0; b <= 4; b++) for (let a = 0; a <= 4; a++) grid.push(vertex(x + a * quarter, z + b * quarter));
    const first = grid[0];
    if (pure[first] >= 0 && grid.every(at => pure[at] === pure[first] && heights[at] === heights[first])) {
      leaf(x, z, UNIT);
      continue;
    }
    for (let b = 0; b < 4; b++) for (let a = 0; a < 4; a++) {
      const quad = [grid[b * 5 + a], grid[b * 5 + a + 1], grid[b * 5 + a + 5], grid[b * 5 + a + 6]];
      const ys = quad.map(at => banks[at]);
      const slope = quad.some(at => heights[at] - banks[at] !== heights[quad[0]] - banks[quad[0]]);
      const cx = x + a * quarter, cz = z + b * quarter;
      if (slope || (Math.min(...ys) < -0.2 && Math.max(...ys) > -0.65)) {
        for (const [dx, dz] of [[0, 0], [eighth, 0], [0, eighth], [eighth, eighth]]) leaf(cx + dx, cz + dz, eighth);
      } else leaf(cx, cz, quarter);
    }
  }
  const faces: number[] = [];
  // One lookup per eighth of a tile. Even a fan abutting a finer leaf has a
  // short, contiguous range of triangles. No cover sampling or scene raycasts.
  const stride8 = (field.width + 2) * 8;
  const starts = new Uint32Array(stride8 * (field.height + 2) * 8);
  const counts = new Uint8Array(starts.length);
  for (const [x, z, size] of leaves) {
    const start = faces.length;
    const ring: number[] = [];
    const walk = (fx: number, fz: number, dx: number, dz: number) => {
      for (let step = 0; step < size; step += eighth) {
        const px = fx + dx * step, pz = fz + dz * step;
        if (corners.has((pz + UNIT) * stride + px + UNIT)) ring.push(vertex(px, pz));
      }
    };
    walk(x, z, 0, 1); walk(x, z + size, 1, 0); walk(x + size, z + size, 0, -1); walk(x + size, z, -1, 0);
    if (ring.length === 4 && size < UNIT) faces.push(ring[0], ring[1], ring[2], ring[0], ring[2], ring[3]);
    else {
      const centre = vertex(x + size / 2, z + size / 2);
      ring.forEach((at, k) => faces.push(centre, at, ring[(k + 1) % ring.length]));
    }
    for (let dz = 0; dz < size; dz += eighth) for (let dx = 0; dx < size; dx += eighth) {
      const cell = ((z + dz) / eighth + 8) * stride8 + (x + dx) / eighth + 8;
      starts[cell] = start;
      counts[cell] = faces.length - start;
    }
  }
  const points = new Float32Array(position), indices = new Uint32Array(faces);
  function groundY(x: number, z: number) {
    if (x < -1 || x >= field.width + 1 || z < -1 || z >= field.height + 1) return field.sample(x, z).y;
    const cell = (Math.floor(z * 8) + 8) * stride8 + Math.floor(x * 8) + 8;
    const start = starts[cell], last = start + counts[cell] - 3;
    // Barycentric weights, in the upward winding order used by the mesh. The xz
    // coordinates are dyadic. Keep y in double precision for exact centre values.
    for (let k = start; ; k += 3) {
      const a = indices[k], b = indices[k + 1], c = indices[k + 2];
      const ax = points[3 * a], az = points[3 * a + 2];
      const bx = points[3 * b] - ax, bz = points[3 * b + 2] - az;
      const cx = points[3 * c] - ax, cz = points[3 * c + 2] - az;
      const det = bz * cx - bx * cz;
      const u = ((z - az) * cx - (x - ax) * cz) / det;
      const v = ((x - ax) * bz - (z - az) * bx) / det;
      if (k === last || (u >= 0 && v >= 0 && u + v <= 1)) return (1 - u - v) * heights[a] + u * heights[b] + v * heights[c];
    }
  }
  return { groundY, position: points, indices, color: new Float32Array(color),
    coverA: new Float32Array(coverA), coverB: new Float32Array(coverB) };
}
