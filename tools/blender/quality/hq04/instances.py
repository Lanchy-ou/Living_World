"""Compare 48 clones with 48 instances on the HQ-00 Vite page, one LOD at a time."""

import argparse
import json
from pathlib import Path

from timing import check_sample, session

PROBE = r"""
async id => {
  // Reuse Vite's loaded modules, including its versioned URL for Three.js.
  const urls = performance.getEntriesByType("resource").map(entry => entry.name);
  const load = pattern => import(urls.find(url => pattern.test(new URL(url).pathname)));
  const T = await load(/\/three(?:\.module)?\.js$/);
  const { build } = await load(/\/quality\/models\.ts$/);
  const { stage } = await load(/\/quality\/stage\.ts$/);
  const { resources } = await load(/\/quality\/resources\.ts$/);
  const canvas = document.createElement("canvas");
  canvas.style.cssText = "position:fixed; inset:0";
  document.body.append(canvas);
  const { renderer, scene, frame, paint } = stage(canvas);
  const gl = renderer.getContext();
  const { benchmark } = await load(/\/quality\/timing\.ts$/);
  const settings = { id, context:"studio", mode:"material", light:"day",
    view:"map", dpr:1.25, lens:false, count:48 };

  async function sample(origin, bytes, look) {
    frame(settings, origin, look);
    const time = await benchmark(gl, () => {
      renderer.shadowMap.needsUpdate = true;
      paint();
    });
    const { calls, triangles } = renderer.info.render;
    // Separate the colour pass from totals including the refreshed shadow.
    paint();
    return { calls, triangles, colourCalls:renderer.info.render.calls, ...bytes, ...time };
  }

  function pixels() {
    paint();
    const rgba = new Uint8Array(canvas.width * canvas.height * 4);
    gl.readPixels(0, 0, canvas.width, canvas.height, gl.RGBA, gl.UNSIGNED_BYTE, rgba);
    return rgba;
  }

  function compare(a, b) {
    let changedPixels = 0, maxDelta = 0, sum = 0;
    for (let i = 0; i < a.length; i += 4) {
      let largest = 0;
      for (let j = i; j < i + 3; j++) {
        const diff = Math.abs(a[j] - b[j]);
        sum += diff;
        largest = Math.max(largest, diff);
      }
      if (largest) changedPixels++;
      maxDelta = Math.max(maxDelta, largest);
    }
    return { changedPixels, maxDelta, meanAbsoluteRGB:sum / (a.length / 4 * 3) };
  }

  const measurements = [];
  for (const lod of ["close", "mid", "map"]) {
    settings.lod = lod;
    const { root, origin, data, look } = await build(settings);
    scene.add(root);
    frame(settings, origin, look);
    paint();
    const cloneBytes = resources(root, false).bytes;
    // models.build appends the copies after Ella and the floor. The warmed
    // render has already computed their world matrices under the identity root.
    const copies = root.children.slice(-settings.count);
    const batches = [];
    copies.forEach((copy, index) => {
      let slot = 0;
      copy.traverseVisible(node => {
        if (!(node instanceof T.Mesh)) return;
        if (!index) {
          const mesh = new T.InstancedMesh(node.geometry, node.material, settings.count);
          mesh.castShadow = node.castShadow;
          mesh.receiveShadow = node.receiveShadow;
          batches.push(mesh);
        }
        batches[slot++].setMatrixAt(index, node.matrixWorld);
      });
    });
    root.remove(...copies);
    root.add(...batches);
    const assets = resources(root, false);
    const trials = [];
    for (let repeat = 1; repeat <= 3; repeat++) {
      const row = { repeat };
      const order = repeat === 2 ? ["instanced", "clones"] : ["clones", "instanced"];
      const images = {};
      for (const mode of order) {
        root.remove(...copies, ...batches);
        root.add(...(mode === "clones" ? copies : batches));
        row[mode] = await sample(origin, mode === "clones" ? cloneBytes : assets.bytes, look);
        images[mode] = pixels();
      }
      const { clones, instanced } = row;
      if (!batches.length || clones.triangles !== instanced.triangles ||
          clones.colourCalls - instanced.colourCalls !== batches.length * (settings.count - 1)) {
        throw Error("Incomplete grid at " + lod);
      }
      trials.push({ ...row, difference:compare(images.clones, images.instanced) });
    }
    measurements.push({ ...data, houseCalls:batches.length, trials });
    assets.dispose();
  }
  const size = { cssWidth:canvas.clientWidth, cssHeight:canvas.clientHeight,
    width:canvas.width, height:canvas.height };
  renderer.dispose();
  canvas.remove();
  return { ...settings, lod:"forced per row", ...size, measurements };
}
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--url", default="http://127.0.0.1:5270")
    parser.add_argument(
        "--idle-gpu", action="store_true", help="operator verified <10%% for 30 s before launch"
    )
    parser.add_argument("--candidate", default="hq04")
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    with session(args.url, args.idle_gpu) as (page, report):
        result = page.evaluate(PROBE, args.candidate)
        result.update(report)
        for row in result["measurements"]:
            for trial in row["trials"]:
                check_sample(trial["clones"])
                check_sample(trial["instanced"])
    args.out.mkdir(parents=True, exist_ok=True)
    output = json.dumps(result, indent=2)
    (args.out / "measurements.json").write_text(output + "\n", encoding="utf8")
    print(output)


if __name__ == "__main__":
    main()
