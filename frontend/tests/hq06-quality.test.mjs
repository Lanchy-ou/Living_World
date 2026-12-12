import assert from "node:assert/strict";
import { test } from "node:test";
import { Matrix4, Vector2, Vector3 } from "three";
import { lensStrength } from "../src/render3d/description.ts";
import { YAW } from "../src/render3d/field.ts";
import { fitSun, readRenderOptions } from "../src/render3d/quality.ts";

test("only the production High option changes the Watch look", () => {
  for (const query of ["", "?quality", "?quality=standard", "?quality=High", "?other=high", "?hq-fit"]) {
    assert.deepEqual(readRenderOptions(new URLSearchParams(query)), { high: false, samples: 2, blur: 1 });
  }
  const high = readRenderOptions(new URLSearchParams("?lang=en&quality=high"));
  assert.deepEqual(high, { high: true, samples: 4, blur: 0.38 });
  for (const view of ["Watch", "Debug", "Portrait"]) {
    for (const reduced of [false, true]) {
      for (const level of ["Island", "Mid", "Close"]) {
        const radius = lensStrength(view, level, reduced) * high.blur;
        const enabled = view === "Watch" && !reduced && level !== "Island";
        assert.ok(Math.abs(radius - (enabled ? level === "Mid" ? .57 : .76 : 0)) < 1e-12);
      }
    }
  }
});

const up = new Vector3(0, 1, 0);
const size = new Vector2(2048, 2048);
const target = new Vector3(8.2, 0, 4.1);
const centre = new Vector3();
function axes(elevation) {
  const basis = new Matrix4().lookAt(new Vector3(-.5, elevation, .45), new Vector3(), up);
  return [0, 1].map(i => new Vector3().setFromMatrixColumn(basis, i));
}

test("standard keeps the original square map and snap on relief", () => {
  const [x, y] = axes(.74);
  const span = fitSun(false, target, centre, x, y, 12, 16, size, { minY: -2, maxY: 3 });
  assert.deepEqual(span, { right: 12.5, top: 12.5, distance: 12.5 });
  const texel = 25 / 2048;
  for (const axis of [x, y]) {
    assert.ok(Math.abs(centre.dot(axis) / texel - Math.round(target.dot(axis) / texel)) < 1e-10);
  }
});

test("High keeps relief corners and tall props in the sun map and pans by complete texels", () => {
  const across = new Vector3(Math.cos(YAW), 0, -Math.sin(YAW));
  const back = new Vector3(Math.sin(YAW), 0, Math.cos(YAW));
  const field = { minY: -.84, maxY: 1.68 };
  for (const elevation of [.44, .74]) {
    const [x, y] = axes(elevation);
    for (const height of [6.5, 15, 60]) {
      const width = height * 1600 / 924, depth = height * Math.SQRT2;
      let prior;
      for (const rise of [-.84, 0, 1.68]) {
        const point = target.clone().addScaledVector(across, rise / 3).setY(rise);
        const bounds = fitSun(true, point, centre, x, y, width, depth, size, field);
        if (prior) assert.deepEqual(bounds, prior);
        prior = bounds;
        for (const [axis, span] of [[x, bounds.right], [y, bounds.top]]) {
          const texels = centre.dot(axis) * 2048 / (2 * span);
          assert.ok(Math.abs(texels - Math.round(texels)) < 1e-10);
          for (const u of [-width / 2, width / 2]) for (const v of [-depth / 2, depth / 2]) {
            for (const level of [field.minY, field.maxY + 3.5]) {
              const corner = point.clone().addScaledVector(across, u)
                .addScaledVector(back, v + level - rise).setY(level);
              assert.ok(Math.abs(corner.sub(centre).dot(axis)) < span);
            }
          }
        }
      }
    }
  }
});
