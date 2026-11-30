import type { ResidentId } from "../../shared/scenario";

interface Head { id: ResidentId; x: number; y: number; radius: number; inside: boolean }
interface Box { left: number; top: number; right: number; bottom: number }
const overlaps = (a: Box, b: Box) => a.left < b.right + 4 && a.right > b.left - 4 && a.top < b.bottom + 4 && a.bottom > b.top - 4;

// Reserve all heads first, then the actual HUD and each whole speech/tag
// assembly. All measurements are in CSS pixels irrespective of canvas DPR.
export function placeCues(heads: Head[]) {
  const pins = Array.from(document.querySelectorAll<HTMLElement>(".cue"));
  if (!pins.length) return;
  const reserved: Box[] = heads.filter(h => h.inside).map(h => ({
    left: h.x - h.radius, right: h.x + h.radius, top: h.y - h.radius, bottom: h.y + h.radius
  }));
  document.querySelectorAll(".brand,.mast-tools,.watch-hand,.watch-pile,.zoom,.clock-bar").forEach(el => {
    reserved.push(el.getBoundingClientRect());
  });
  const sizes = pins.map(p => [p.offsetWidth, p.offsetHeight]);
  heads.forEach((h, i) => {
    const pin = pins[i];
    const line = document.querySelector<SVGLineElement>("#lead-" + h.id)!;
    const [w, height] = sizes[i];
    const leftFirst = h.id !== "mia";
    const above = h.y - h.radius - height - 12;
    const below = h.y + h.radius + 12;
    const left = h.x - w - 12, right = h.x + 12;
    const xs = leftFirst ? [left, right] : [right, left];
    let chosen: Box | undefined;
    function tryAt(x: number, y: number) {
      x = Math.round(Math.max(7, Math.min(innerWidth - w - 7, x)));
      y = Math.round(Math.max(7, Math.min(innerHeight - height - 7, y)));
      const box = { left: x, right: x + w, top: y, bottom: y + height };
      if (!reserved.some(r => overlaps(box, r))) chosen = box;
    }
    if (h.inside) {
      for (const y of [above, below, h.y - height / 2]) {
        for (const x of xs) { tryAt(x, y); if (chosen) break; }
        if (chosen) break;
      }
      // If an edge or a tall history pile blocks the near slots, search
      // progressively further up and down, still rooted on the same figure.
      for (let delta = 24; !chosen && delta < innerHeight; delta += 24) {
        for (const y of [above - delta, below + delta]) {
          for (const x of xs) { tryAt(x, y); if (chosen) break; }
          if (chosen) break;
        }
      }
    }
    pin.style.visibility = chosen ? "visible" : "hidden";
    line.style.visibility = pin.style.visibility;
    if (!chosen) return;
    const box: Box = chosen;
    reserved.push(box);
    pin.style.transform = "translate(" + box.left + "px," + box.top + "px)";
    const x = Math.max(box.left + 6, Math.min(box.right - 6, h.x));
    const y = Math.max(box.top, Math.min(box.bottom, h.y));
    const length = Math.hypot(x - h.x, y - h.y) || 1;
    line.setAttribute("x1", String(h.x + (x - h.x) * h.radius / length));
    line.setAttribute("y1", String(h.y + (y - h.y) * h.radius / length));
    line.setAttribute("x2", String(x));
    line.setAttribute("y2", String(y));
    pin.dataset.head = [h.x, h.y, h.radius].join(",");
  });
}
