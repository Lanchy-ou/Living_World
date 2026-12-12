"""Compare 48 clones with 48 instances on the HQ-00 Vite page, one LOD at a time."""

import argparse
import json
from pathlib import Path

from playwright.sync_api import sync_playwright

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
  const timer = gl.getExtension("EXT_disjoint_timer_query_webgl2");
  const next = () => new Promise(resolve => requestAnimationFrame(resolve));
  const mean = a => a.reduce((s, x) => s + x, 0) / a.length;
  const settings = { id, context:"studio", mode:"material", light:"day",
    view:"map", dpr:1.25, lens:false, count:48 };

  // Sample the cached-shadow draw separately. Keep readbacks out of both windows.
  async function gpuTime() {
    if (!timer) return null;
    const query = gl.createQuery(), times = [];
    try {
      gl.getParameter(timer.GPU_DISJOINT_EXT);
      for (let i = 0; i < 8; i++) {
        gl.beginQuery(timer.TIME_ELAPSED_EXT, query);
        paint();
        gl.endQuery(timer.TIME_ELAPSED_EXT);
        while (!gl.getQueryParameter(query, gl.QUERY_RESULT_AVAILABLE)) {
          if (gl.isContextLost()) throw Error("WebGL context lost");
          await next();
        }
        if (gl.getParameter(timer.GPU_DISJOINT_EXT)) return null;
        times.push(gl.getQueryParameter(query, gl.QUERY_RESULT) / 1e6);
      }
      return mean(times);
    } finally {
      gl.deleteQuery(query);
    }
  }

  async function sample(origin, bytes) {
    frame(settings, origin);
    paint();
    await next();
    const start = await next(), times = [];
    let last = start;
    while (last - start < 6000) {
      paint();
      const now = await next();
      times.push(now - last);
      last = now;
    }
    times.sort((a, b) => a - b);
    const { calls, triangles } = renderer.info.render;
    return { calls, triangles, ...bytes, ...renderer.info.memory, frames:times.length, elapsedMs:last - start,
      frameMs:mean(times), p95Ms:times[Math.floor(0.95 * times.length)],
      fps:1000 / mean(times), gpuMs:await gpuTime() };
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
    const { root, origin, data } = await build(settings);
    scene.add(root);
    const clones = await sample(origin, resources(root).bytes);
    const original = pixels();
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
    const assets = resources(root);
    const instanced = await sample(origin, assets.bytes);
    if (!batches.length || clones.triangles !== instanced.triangles ||
        clones.calls - instanced.calls !== batches.length * (settings.count - 1)) {
      throw Error("Incomplete grid at " + lod);
    }
    measurements.push({ ...data, clones, instanced, houseCalls:batches.length,
      difference:compare(original, pixels()) });
    assets.dispose();
  }
  const size = { cssWidth:canvas.clientWidth, cssHeight:canvas.clientHeight,
    width:canvas.width, height:canvas.height };
  renderer.dispose();
  canvas.remove();
  return { ...settings, lod:"forced per row", ...size, gpuTimerAvailable:!!timer, measurements };
}
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--url", default="http://127.0.0.1:5270")
    parser.add_argument("--candidate", default="hq04")
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    errors = []
    with sync_playwright() as pw:
        browser = pw.chromium.launch(
            channel="chrome",
            headless=True,
            args=["--force_high_performance_gpu", "--disable-background-networking"],
        )
        try:
            page = browser.new_page(
                viewport={"width": 1600, "height": 1000},
                device_scale_factor=1.25,
                reduced_motion="reduce",
            )
            page.on("pageerror", lambda error: errors.append(str(error)))
            page.on("console", lambda msg: errors.append(msg.text) if msg.type == "error" else None)
            page.goto(args.url.rstrip("/") + "/quality.html?bare=1")
            page.wait_for_selector('body[data-ready="1"]', timeout=60000)
            result = page.evaluate(PROBE, args.candidate)
            result.update(
                chrome=browser.version, gpu=page.evaluate("quality.stats().gpu"), timingStatus="CONTENDED"
            )
        finally:
            browser.close()
    if errors:
        raise RuntimeError("\n".join(errors))
    args.out.mkdir(parents=True, exist_ok=True)
    report = json.dumps(result, indent=2)
    (args.out / "measurements.json").write_text(report + "\n", encoding="utf8")
    print(report)


if __name__ == "__main__":
    main()
