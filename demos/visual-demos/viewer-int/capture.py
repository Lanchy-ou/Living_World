"""Exercise the live viewer on port 5198 and photograph the fixture at CSS-pixel scale."""
import argparse
import json
import sys
from io import BytesIO
from pathlib import Path
from urllib.parse import urlsplit

from PIL import Image
from playwright.sync_api import sync_playwright

BASE = "http://127.0.0.1:5198"
OUT = Path(__file__).resolve().parents[3] / "docs/tasks/post-p3.5/evidence/INT-01"
TIMES = [480, 845, 860, 1170, 1320]


def shot(page, name):
    page.evaluate("document.fonts.ready")
    page.evaluate("new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)))")
    frame = Image.open(BytesIO(page.screenshot())).convert("RGB")
    frame.save(OUT / (name + ".webp"), quality=88, method=4)


def seek(page, t):
    page.locator("input[type=range]").fill(str(t))
    page.wait_for_function("t => window.scene.stats.minute === t", arg=t)


def zoom(page, view):
    page.locator(".zoom button").nth(["full", "mid", "close"].index(view)).click()
    page.wait_for_function("v => scene.inspect().level === v", arg=view)


def start(page, problems):
    def local(route):
        url = route.request.url
        if urlsplit(url).netloc == urlsplit(BASE).netloc or url.startswith("blob:" + BASE + "/"):
            route.continue_()
        else:
            problems.append("External request " + url)
            route.abort()

    page.route("**/*", local)
    page.on("pageerror", lambda e: problems.append(str(e)))
    page.on("console", lambda m: problems.append(m.text) if m.type == "error" else None)
    page.on("response", lambda r: problems.append(f"{r.status} {r.url}") if r.status >= 400 else None)
    page.on("websocket", lambda ws: problems.append(ws.url) if urlsplit(ws.url).netloc != urlsplit(BASE).netloc else None)
    page.goto(BASE + "/viewer-int/", wait_until="domcontentloaded")
    page.wait_for_selector(".cue-ella", timeout=90000)
    page.evaluate("""async () => {
      window.scene = window.viewerInspection;
      window.fixture = await import('/src/shared/scenario.ts');

    }""")
    page.wait_for_function("scene.stats.frames > 2")
    page.evaluate("document.fonts.ready")


def world_check(page):
    result = page.evaluate("""() => {
      const obstacles = scene.inspect().obstacles;
      let minClearance = Infinity;
      for(let t=0;t<1440;t++) for(const {id} of fixture.RESIDENTS) {
        const p=fixture.poseAt(id,t);
        if(fixture.terrainAt(Math.floor(p.x),Math.floor(p.y))==='sea') throw Error(id+' in sea at '+t);
        for(const o of obstacles) {
          const clear=Math.hypot(p.x-o.x,p.y-o.z)-o.radius-(p.action==='sleeping'?.75:.28);
          minClearance=Math.min(clear,minClearance);
          if(clear < 0) throw Error(id+' in obstacle at '+t+' clearance '+clear);
        }
      }
      return {minutes:1440,residentMinutes:4320,obstacles:obstacles.length,minClearance};
    }""")
    for t in (599, 600, 759, 760, 859, 860, 919, 920, 1320):
        seek(page, t)
        page.evaluate("""t => {
          const live=scene.inspect();
          for(const {id} of fixture.RESIDENTS) {
            const actual=live.residents[id],p=fixture.poseAt(id,t),carry=fixture.carryAt(id,t);
            if(actual.x!==p.x || actual.y!==p.y || actual.apples!==carry.apples ||
               actual.sleep!==(p.action==='sleeping')) throw Error(id+' at '+t);
          }
          for(const tree of fixture.FRUIT_TREES)
            if(live.trees[tree.id]!==fixture.treeStock(tree.id,t)) throw Error('stock at '+t);
          if(live.groundApples!==fixture.GROUND_APPLES.quantity) throw Error('ground apples');
        }""", t)
    for t in (859, 860, 920):
        seek(page, t)
        for resident in ("ella", "mia"):
            page.locator(f".watch-hand [data-resident={resident}]").click()
            panel = page.locator(".inventory")
            panel.wait_for()
            page.evaluate("""([id,t])=>{
              const carry=fixture.carryAt(id,t);
              const raw=document.querySelector('.inventory').textContent;
              if((raw.includes('×2'))!==(carry.apples===2)) throw Error('inventory count');
              const expected=carry.canteen==='full'?'已装满':'空';
              if((raw.includes(expected))!==(carry.canteen!==null)) throw Error('canteen at '+t);
            }""", [resident,t])
            page.locator(".map-return").click()
    return result


def collisions(page):
    return page.evaluate("""async () => {
      const next=()=>new Promise(requestAnimationFrame);
      let count=0;
      for(let t=810;t<=870;t++) {
        const input=document.querySelector('input[type=range]');
        Object.getOwnPropertyDescriptor(HTMLInputElement.prototype,'value').set.call(input,String(t));
        input.dispatchEvent(new Event('input',{bubbles:true}));
        await next(); await next();
        const cues=[...document.querySelectorAll('.cue')];
        if(scene.stats.minute!==t || document.querySelector('input[type=range]').value!==String(t))
          throw Error('unsynchronised clock at '+t);
        const boxes=[...document.querySelectorAll('.cue button')].map(e=>e.getBoundingClientRect());
        const overlap=(a,b)=>a.left<b.right && a.right>b.left && a.top<b.bottom && a.bottom>b.top;
        for(const cue of cues) {
          if(getComputedStyle(cue).visibility!=='visible') throw Error('missing '+cue.dataset.id+' at '+t);
          const [x,y,r]=cue.dataset.head.split(',').map(Number);
          if(boxes.some(b=>overlap(b,{left:x-r,right:x+r,top:y-r,bottom:y+r}))) throw Error('covered head '+t);
        }
        boxes.forEach((b,i)=>{if(boxes.slice(i+1).some(c=>overlap(b,c))) throw Error('cue overlap '+t);});
        if(document.querySelector('[data-kind=draft]')) throw Error('draft in Watch');
        count++;
      }
      return count;
    }""")


def controls(page):
    zoom(page, "mid")
    before = page.evaluate("scene.inspect().cameraTarget")
    page.mouse.move(550, 300)
    page.mouse.down()
    page.mouse.move(600, 315, steps=5)
    page.mouse.up()
    assert before != page.evaluate("scene.inspect().cameraTarget")
    h = page.evaluate("scene.inspect().cameraHeight")
    page.mouse.wheel(0,-160)
    page.wait_for_function("h => scene.inspect().cameraHeight<h", arg=h)
    zoom(page,"close")
    seek(page,1439)
    page.locator(".transport button").last.click()
    assert page.locator(".clock").inner_text() == "24:00"
    page.locator(".play").click()
    page.wait_for_function("scene.stats.minute < 3")
    page.locator(".play").click()
    seek(page,1200)
    page.locator(".transport button").first.click()
    assert page.locator(".clock").inner_text() == "19:59"
    # Revisit dusk and both sides of the transfer from different caster/light states.
    for minute, detour in ((1170, 845), (845, 599), (860, 1320)):
        seek(page,minute)
        image = page.locator("#island").screenshot()
        seek(page,detour)
        seek(page,minute)
        assert page.locator("#island").screenshot() == image


def motion_strip(page, view):
    # Photograph real elapsed-time playback. Each row has six consecutive samples,
    # with the clock in the frame; timing may vary slightly between machines.
    zoom(page,view)
    seek(page,830)
    page.locator(".rates button").nth(1).click()
    page.locator(".play").click()
    frames=[]
    for t in (830,840,850,860,870,880):
        page.wait_for_function("t=>scene.stats.minute>=t",arg=t)
        frames.append(Image.open(BytesIO(page.screenshot())).convert("RGB").resize((640,400),Image.Resampling.LANCZOS))
    page.locator(".play").click()
    sheet=Image.new("RGB",(1920,800))
    for i,frame in enumerate(frames):
        sheet.paste(frame,(640*(i%3),400*(i//3)))
    sheet.save(OUT / ("playback-"+view+".webp"),quality=88,method=4)


def performance_sample(page):
    zoom(page, "full")
    seek(page, 760)
    page.locator(".rates button").last.click()
    page.locator(".play").click()
    page.wait_for_function("scene.stats.minute > 765")
    sample = page.evaluate("""() => new Promise(resolve=>{
      const before=scene.stats.frames, start=performance.now(),t=scene.stats.minute;
      const poll=()=>{
        if(performance.now()-start<6000) return requestAnimationFrame(poll);
        const elapsed=performance.now()-start,frames=scene.stats.frames-before;
        const gl=document.querySelector('canvas').getContext('webgl2'),ext=gl.getExtension('WEBGL_debug_renderer_info');
        resolve({fps:frames*1000/elapsed,frames,elapsedMs:elapsed,startMinute:t,endMinute:scene.stats.minute,
          drawCalls:scene.stats.calls,triangles:scene.stats.triangles,renderer:gl.getParameter(ext.UNMASKED_RENDERER_WEBGL),
          drawingBuffer:[gl.drawingBufferWidth,gl.drawingBufferHeight],dpr:devicePixelRatio,speed:16});
      };requestAnimationFrame(poll);
    })""")
    page.locator(".play").click()
    return sample


def run(pilot):
    OUT.mkdir(parents=True, exist_ok=True)
    problems = []
    measures = {"origin": BASE, "checks": {}}
    with sync_playwright() as p:
        browser = p.chromium.launch(channel="chrome", args=["--use-angle=d3d11", "--enable-gpu"] if sys.platform == "win32" else [])
        measures["browser"] = browser.version
        for width, height in ((1600, 1000), (1280, 800)):
            page = browser.new_page(viewport={"width": width, "height": height}, device_scale_factor=1)
            start(page, problems)
            if width == 1600:
                controls(page)
                measures["landAndStock"] = world_check(page)
                measures["fullPlayback"] = performance_sample(page)
                print(measures["fullPlayback"], flush=True)
            for lang in (("en",) if pilot else ("zh", "en")):
                key = f"{width}x{height}-{lang}"
                page.locator(".languages button[lang="+lang+"]").click()
                for view in ("full", "mid", "close"):
                    zoom(page, view)
                    for t in ([845] if view == "close" or pilot else TIMES):
                        seek(page, t)
                        shot(page, f"{key}-{view}-{t//60:02d}{t%60:02d}")
                    if not pilot:
                        measures["checks"][key+"-"+view] = collisions(page)
                zoom(page, "mid")
                seek(page, 845)
                for resident in (("ella",) if pilot else ("ella", "mia", "ryan")):
                    page.locator(f".watch-hand [data-resident={resident}]").click()
                    page.locator(".resident-face").wait_for()
                    shot(page, key+"-"+resident)
                    page.locator(".map-return").click()
                seek(page, 860)
                page.locator(".read-pair").click()
                page.locator(".record-board").wait_for()
                assert page.locator(".record-side [data-minute]").evaluate_all("es=>es.map(e=>+e.dataset.minute)") == [830,840,841,860]
                shot(page, key+"-record")
                page.locator(".map-return").click()
                seek(page, 850)
                page.locator(".switch button").nth(1).click()
                page.locator(".watch-pile .draft").wait_for()
                shot(page, key+"-debug")
                page.locator(".switch button").first.click()
                assert page.locator(".draft").count() == 0
                if not pilot and width == 1280 and lang == "en":
                    for t in range(810,871,10):
                        seek(page,t)
                        shot(page, f"sequence-{t//60:02d}{t%60:02d}")
                    for view in ("full","mid","close"):
                        motion_strip(page,view)
                print(key, "complete", flush=True)
            page.close()
            if pilot:
                break
        browser.close()
    measures["browserProblems"] = problems
    if not pilot:
        (OUT / "measurements.json").write_text(json.dumps(measures,indent=2)+"\n",encoding="utf8")
    if problems:
        raise RuntimeError(problems)
    if not pilot:
        perf = measures["fullPlayback"]
        assert perf["fps"] >= 60 and perf["drawingBuffer"] == [1600,1000], perf


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true", help="short first-pass capture for visual review")
    run(parser.parse_args().pilot)
