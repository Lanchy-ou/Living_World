interface Point {
  x: number;
  y: number;
}
interface Size {
  width: number;
  height: number;
}
export interface Rect {
  left: number;
  top: number;
  right: number;
  bottom: number;
}
export interface CueGroup {
  id: string;
  head: Point;
  size: Size;
}
export interface CuePin {
  id: string;
  box: Rect;
  leader: { from: Point; to: Point };
}

const gap = 4;
const clamp = (value: number, min: number, max: number) => Math.max(min, Math.min(value, max));
const conflicts = (a: Rect, b: Rect) =>
  a.left < b.right + gap && a.right > b.left - gap && a.top < b.bottom + gap && a.bottom > b.top - gap;

// All coordinates are viewport-relative CSS pixels. Include offscreen residents in
// the roster so a change of camera never changes a visible resident's side preference.
export function placeCues(
  roster: readonly CueGroup[],
  viewport: Size,
  tilePixels: number,
  controls: readonly Rect[],
): CuePin[] {
  const radius = 0.3 * tilePixels;
  const visible = ({ x, y }: Point) => x >= 0 && y >= 0 && x < viewport.width && y < viewport.height;
  const reserved: Rect[] = [...controls];
  for (const { head } of roster) {
    if (visible(head))
      reserved.push({
        left: head.x - radius,
        right: head.x + radius,
        top: head.y - radius,
        bottom: head.y + radius,
      });
  }
  const pins: CuePin[] = [];
  for (const [index, { id, head, size }] of roster.entries()) {
    const { width, height } = size;
    if (!visible(head) || width > viewport.width || height > viewport.height) continue;
    function tryAt(x: number, y: number): Rect | undefined {
      const left = clamp(x, 0, viewport.width - width);
      const top = clamp(y, 0, viewport.height - height);
      const box = { left, top, right: left + width, bottom: top + height };
      if (!reserved.some((other) => conflicts(box, other))) return box;
    }
    const centre = head.x - width / 2;
    const above = head.y - radius - gap - height;
    const below = head.y + radius + gap;
    const sides = [head.x - radius - gap - width, head.x + radius + gap];
    if (index % 2 === 1) sides.reverse();
    const beside = head.y - height / 2;
    let box = tryAt(centre, above) ?? tryAt(centre, below) ?? tryAt(sides[0], beside);
    for (let delta = 24; !box && delta <= viewport.height + 24; delta += 24) {
      for (const x of [centre, ...sides]) {
        box = tryAt(x, above - delta) ?? tryAt(x, below + delta);
        if (box) break;
      }
    }
    if (!box) continue;
    reserved.push(box);
    const to = { x: clamp(head.x, box.left, box.right), y: clamp(head.y, box.top, box.bottom) };
    const dx = to.x - head.x,
      dy = to.y - head.y;
    const scale = radius / Math.max(Math.abs(dx), Math.abs(dy));
    pins.push({ id, box, leader: { from: { x: head.x + dx * scale, y: head.y + dy * scale }, to } });
  }
  return pins;
}
