"""Capture matched local Chrome views, expression and fruit studies, and frame timings."""

import argparse
import json
import sys
from collections import defaultdict
from io import BytesIO
from pathlib import Path
from statistics import median
from urllib.parse import urlsplit

from PIL import Image, ImageDraw, ImageFont
from playwright.sync_api import sync_playwright

VIEWS = ("full", "mid", "close", "portrait")
MOODS = ("calm", "happy", "hungry", "tired", "worried")
SIZES = ((1600, 1000), (1280, 800))
HERE = Path(__file__).resolve().parent
PAPER = "#f5efe3"
INK = "#493c33"


def font(size):
    for file in (
        "DejaVuSans.ttf",
        "arial.ttf",
        "/System/Library/Fonts/Supplemental/Arial.ttf",
    ):
        try:
            return ImageFont.truetype(file, size)
        except OSError:
            continue
    return ImageFont.load_default(size=size)


BASELINE = HERE.parents[2] / "docs/tasks/post-p3.5/evidence/SL-02"
TIMES = {"day": 845, "dusk": 1170, "night": 1320}


def comparison(out, dimensions, view):
    # Compare the exact same shared camera against the accepted SL-02 frame.
    w, h = 800, 500
    sheet = Image.new("RGB", (w * 2 + 36, h + 56), PAPER)
    draw = ImageDraw.Draw(sheet)
    for i, (label, frame) in enumerate([
        ("SL-02", BASELINE / f"{view}-{dimensions}.png"),
        ("ENV-01", out / dimensions / f"{view}-day.webp"),
    ]):
        x = 12 + i * (w + 12)
        draw.text((x, 8), f"{label}   /   {view.capitalize()}   /   14:05",
                  font=font(19), fill=INK)
        with Image.open(frame) as im:
            sheet.paste(im.resize((w, h), Image.Resampling.LANCZOS), (x, 44))
    sheet.save(out / dimensions / f"compare-{view}.webp", lossless=True, method=2)


def studies(folder):
    with Image.open(folder / "portrait-day.webp") as im:
        h = im.height
    face_box = tuple(round(n * h) for n in (0.58, 0.18, 1.02, 0.62))
    tree_box = tuple(round(n * h) for n in (0.35, 0.18, 0.76, 0.59))
    for filename, names, labels, box, size in [
        ("faces", [f"face-{m}" for m in MOODS], MOODS, face_box, 230),
        (
            "fruit",
            ["tree-stocked", "tree-picked"],
            ["Stock at 14:05", "Picked"],
            tree_box,
            360,
        ),
    ]:
        sheet = Image.new("RGB", (12 + (12 + size) * len(names), size + 53), PAPER)
        draw = ImageDraw.Draw(sheet)
        for i, (name, label) in enumerate(zip(names, labels)):
            x = 12 + i * (size + 12)
            with Image.open(folder / f"{name}.png") as im:
                sheet.paste(
                    im.crop(box).resize((size, size), Image.Resampling.LANCZOS), (x, 12)
                )
            draw.text((x, size + 21), label.capitalize(), font=font(16), fill=INK)
        sheet.save(folder / f"{filename}-sheet.png")


def measure(page):
    # Count presented animation callbacks over a wall-time window after camera settling.
    return page.evaluate("""() => new Promise(resolve => {
      let first, frames = 0;
      function sample(now) {
        if (first === undefined) first = now;
        else frames++;
        if (now - first < 4000 || frames < 5) requestAnimationFrame(sample);
        else resolve({fps: +(frames * 1000 / (now - first)).toFixed(2), frames,
          milliseconds: Math.round(now - first), ...window.__clayStats});
      }
      requestAnimationFrame(sample);
    })""")


def full_view_samples(page):
    # Reconstruct the shared overview camera to sample actual pixels at fixture tiles.
    return page.evaluate("""async () => {
      const {MAP_W, MAP_H, terrainAt} = await import('/src/shared/scenario.ts');
      const {OrthoRig} = await import('/src/shared/engine/camera.ts');
      const rig = new OrthoRig();
      rig.setSize(innerWidth, innerHeight);
      const land = [], tiles = [];
      for (let y=0; y<MAP_H; y++) for (let x=0; x<MAP_W; x++) {
        const type = terrainAt(x,y), pos = rig.target.clone().set(x+.5,0,y+.5);
        if (type !== "sea") land.push(pos);
        if ([[1,0],[-1,0],[0,1],[0,-1]].every(([dx,dy]) => terrainAt(x+dx,y+dy) === type))
          tiles.push({type,pos});
      }
      rig.frame(land, 1.12);
      rig.goTo(rig.fullTarget, rig.fullHeight, true);
      return {
        tiles: tiles.map(({type,pos}) => ({type, ...rig.project(pos)})),
        coast: rig.project(rig.target.clone().set(41,0,18.5))
      };
    }""")


def grey_values(grey, samples):
    values = defaultdict(list)
    for sample in samples:
        x, y = round(sample["x"]), round(sample["y"])
        # Keep controls and the outside of the viewport out of the sea sample.
        if 0 <= x < grey.width and 60 <= y < grey.height - 60:
            values[sample["type"]].append(grey.getpixel((x, y)))
    return {tile: median(pixels) for tile, pixels in sorted(values.items())}


def check_fixture(page, minute, picked=False):
    return page.evaluate("""async ([minute, picked]) => {
      const {RESIDENTS, FRUIT_TREES, poseAt, treeStock} = await import('/src/shared/scenario.ts');
      const scene = window.islandScene, stock = [];
      for (const {id} of RESIDENTS) {
        const pos = scene.getObjectByName('char_' + id).position, expected = poseAt(id, minute);
        if (pos.x !== expected.x || pos.z !== expected.y) throw Error(id + ' position');
      }
      for (const {id, x, y} of FRUIT_TREES) {
        const tree = scene.children.find(o => o.name === 'tree_fruit' &&
          o.position.x === x+.5 && o.position.z === y+.5);
        const n = tree.children.filter(o => o.name.startsWith('apple_') && o.visible).length;
        if (n !== (picked ? 0 : treeStock(id, minute))) throw Error(id + ' stock');
        stock.push(n);
      }
      return {minute, stock, residentPositionsChecked: RESIDENTS.length};
    }""", [minute, picked])


def capture(browser, base, out, resolution, problems):
    w, h = resolution
    dims = f"{w}x{h}"
    folder = out / dims
    folder.mkdir(parents=True, exist_ok=True)
    page = browser.new_page(viewport={"width": w, "height": h}, device_scale_factor=1)
    origin = urlsplit(base).netloc

    def local(route):
        if urlsplit(route.request.url).netloc != origin:
            problems.append(f"External request: {route.request.url}")
            route.abort()
        else:
            route.continue_()

    page.route("**/*", local)
    page.on(
        "websocket",
        lambda ws: (
            problems.append(f"External WebSocket: {ws.url}")
            if urlsplit(ws.url).netloc != origin
            else None
        ),
    )
    page.on("pageerror", lambda e: problems.append(str(e)))
    page.on(
        "console",
        lambda msg: (
            problems.append(msg.text)
            if msg.type == "error"
            and not urlsplit(msg.location.get("url", "")).path.endswith("/favicon.ico")
            else None
        ),
    )
    page.on(
        "response",
        lambda r: (
            problems.append(f"{r.status} {r.url}")
            if r.status >= 400 and urlsplit(r.url).path != "/favicon.ico"
            else None
        ),
    )
    page.add_init_script("""
      window.__THREE_DEVTOOLS__ = new EventTarget();
      window.__THREE_DEVTOOLS__.addEventListener('observe', ({detail}) => {
        if (detail.isScene && !window.islandScene) window.islandScene = detail;
      });
    """)
    page.goto(f"{base}/style-slice-clay/#full")
    page.wait_for_function("window.__ready === true", timeout=90000)
    coast = page.evaluate("""async () => {
      const {terrainAt, COAST_ROCKS, inBlob} = await import('/src/shared/scenario.ts');
      const counts = {}, invalid = [];
      for (const name of ["coast_wood", "coast_shell"]) {
        const mesh = window.islandScene.getObjectByName(name);
        const matrix = mesh.matrix.clone(), vertex = mesh.position.clone();
        const vertices = mesh.geometry.attributes.position;
        for (let i=0; i<mesh.count; i++) {
          mesh.getMatrixAt(i, matrix);
          const tx = Math.floor(matrix.elements[12]), ty = Math.floor(matrix.elements[14]);
          const tile = terrainAt(tx, ty);
          if (!(tile === "beach" || (tile === "rock" && inBlob(tx+.5, ty+.5, COAST_ROCKS)<1)))
            invalid.push({name, tx, ty, tile});
          for (let j=0; j<vertices.count; j++) {
            vertex.fromBufferAttribute(vertices, j).applyMatrix4(matrix);
            if (Math.floor(vertex.x) !== tx || Math.floor(vertex.z) !== ty) {
              invalid.push({name, tx, ty, reason: "footprint crosses tile boundary"});
              break;
            }
          }
          counts[name + "/" + tile] = (counts[name + "/" + tile] || 0) + 1;
        }
      }
      return {counts, invalid};
    }""")
    assert coast["counts"] and not coast["invalid"], coast
    centres, colour_hash = page.evaluate("""async () => {
      const {terrainAt, islandField, SHORE} = await import('/src/shared/scenario.ts');
      const {position: pos, color} = window.islandScene.getObjectByName('island_ground').geometry.attributes;
      const rgb = [];
      let checked = 0;
      for (let i=0; i<pos.count; i++) {
        const x=pos.getX(i), z=pos.getZ(i), h=pos.getY(i);
        if (x%1 !== .5 || z%1 !== .5) continue;
        if ((h < -.42) !== (terrainAt(Math.floor(x),Math.floor(z)) === "sea") ||
            (islandField(x,z) < SHORE-.027 && h !== 0)) throw Error('Terrain at ' + [x,z]);
        rgb.push(color.getX(i), color.getY(i), color.getZ(i));
        checked++;
      }
      const digest = await crypto.subtle.digest('SHA-256', new Float32Array(rgb));
      return [checked, Array.from(new Uint8Array(digest), b => b.toString(16).padStart(2, '0')).join('')];
    }""")
    assert centres == 4096
    # Exact RGB buffer at the tile centres of the reviewed ENV-01 mesh (711d533).
    assert colour_hash == "03eb8145b4ab797a417ed6064ac1e85b98353b3eceba246044ea2471147ad980", colour_hash
    info = {"coast": coast, "tileCentresChecked": centres, "tileCentreRgbSha256": colour_hash, "fixture": {}}
    for view in VIEWS:
        page.click(f"[data-view={view}]")
        page.wait_for_timeout(1700)
        for period, minute in TIMES.items():
            page.click(f"[data-minute='{minute}']")
            page.mouse.move(w - 2, h - 2)
            page.evaluate("() => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)))")
            if view == "portrait":
                assert page.locator(".tag:visible").count() == 0
            elif view == "full" or (view == "close" and period == "day"):
                assert page.locator(".tag:visible").count() == 3
            if view == "full":
                info["fixture"][period] = check_fixture(page, minute)
            frame = Image.open(BytesIO(page.screenshot())).convert("RGB")
            frame.save(folder / f"{view}-{period}.webp", lossless=True, method=2)
            if view == "full" and period == "day":
                grey = frame.convert("L")
                grey.save(folder / "full-grey.webp", lossless=True, method=2)
                samples = full_view_samples(page)
                info["greyscale_medians"] = grey_values(grey, samples["tiles"])
            if period == "day" and view in ("full", "close"):
                info[view] = measure(page)
        comparison(out, dims, view)
        page.click("[data-minute='845']")
        if view == "full":
            # Move the northern shell and driftwood into the centre, then zoom normally.
            focus = samples["coast"]
            page.mouse.move(w / 2, h / 2)
            page.mouse.down()
            page.mouse.move(w - focus["x"], h - focus["y"], steps=4)
            page.mouse.up()
            page.mouse.move(w / 2, h / 2)
            page.mouse.wheel(0, -1400)
            page.mouse.move(w - 2, h - 2)
            page.wait_for_timeout(250)
            frame = Image.open(BytesIO(page.screenshot())).convert("RGB")
            frame.save(folder / "coast-detail.webp", lossless=True, method=2)
        if view == "close":
            page.click("[data-lens]")
            page.click("[data-lens]")
            page.mouse.move(w * 0.52, h * 0.40)
            page.mouse.down()
            page.mouse.move(w * 0.52, h * 0.66, steps=4)
            page.mouse.up()
            page.screenshot(path=folder / "tree-stocked.png")
            page.click("[data-picked]")
            info["fixture"]["picked"] = check_fixture(page, TIMES["day"], picked=True)
            page.mouse.move(w - 2, h - 2)
            page.screenshot(path=folder / "tree-picked.png")
            page.click("[data-picked]")
        if view == "portrait":
            assert page.locator("[data-lens]").is_disabled()
            for mood in MOODS:
                page.click(f"[data-mood={mood}]")
                page.mouse.move(w - 2, h - 2)
                page.screenshot(path=folder / f"face-{mood}.png")
    studies(folder)
    info["renderer"] = page.evaluate("""() => {
      const gl = document.querySelector("canvas").getContext("webgl2");
      const ext = gl.getExtension("WEBGL_debug_renderer_info");
      return ext ? gl.getParameter(ext.UNMASKED_RENDERER_WEBGL) : gl.getParameter(gl.RENDERER);
    }""")
    print(dims, info, flush=True)
    page.close()
    return info


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base-url", default="http://127.0.0.1:5193")
    parser.add_argument("--out", type=Path, default=HERE / "renders")
    args = parser.parse_args()
    base = args.base_url.rstrip("/")
    if urlsplit(base).hostname not in ("localhost", "127.0.0.1", "::1"):
        parser.error("Use a loopback dev server URL.")
    problems = []
    with sync_playwright() as p:
        browser = p.chromium.launch(
            channel="chrome",
            args=["--use-angle=d3d11", "--enable-gpu"]
            if sys.platform == "win32"
            else [],
        )
        result = {"chrome": browser.version, "sizes": {}}
        for res in SIZES:
            dims = f"{res[0]}x{res[1]}"
            result["sizes"][dims] = capture(browser, base, args.out, res, problems)
        browser.close()
    result["errors"] = problems
    full = result["sizes"]["1600x1000"]["full"]
    result["overviewBudget"] = {
        "maxTriangles": 400_000,
        "minFps": 60,
        "met": full["triangles"] <= 400_000 and full["fps"] >= 60,
    }
    (args.out / "measurements.json").write_text(
        json.dumps(result, indent=2) + "\n", encoding="utf-8"
    )
    if problems:
        raise RuntimeError("\n".join(problems))
    if not result["overviewBudget"]["met"]:
        raise RuntimeError(f"Overview missed its budget at 1600x1000: {full}")


if __name__ == "__main__":
    main()
