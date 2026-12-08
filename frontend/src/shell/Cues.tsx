import { useEffect, useRef } from "react";
import { Glyph } from "../controls/glyphs.tsx";
import type { SceneFrame, WatchScene } from "../render3d/watch.ts";
import type { ResidentCue } from "../watch/cueModel.ts";
import { placeCues, type CueGroup, type Rect } from "../watch/cues.ts";
import { shirt, type People, type Person } from "./people.ts";

/** One resident's cue group: the optional bubble over the tag with its icons (§5.2). */
export function Cue({ cue, person, selected, onOpen }: {
  cue: ResidentCue; person: Person; selected: boolean; onOpen: (id: string) => void;
}) {
  const { bubble } = cue;
  return (
    <div className="cue" data-cue={cue.id} style={shirt(person)}>
      {bubble && (
        <div className="bubble" data-treatment={bubble.treatment} data-origin={bubble.origin}>
          <b>{bubble.speaker} · {bubble.actLabel}</b>
          {bubble.treatment === "verbatim" && <q className="bubble-words">{bubble.text}</q>}
          {bubble.treatment === "template" && (
            <span className="bubble-words"><span className="template-label">{bubble.templateLabel}</span>{bubble.text}</span>
          )}
        </div>
      )}
      <button type="button" className="cue-tag" data-dead={cue.dead} aria-label={cue.label} aria-pressed={selected}
        onClick={() => onOpen(cue.id)}>
        <span className="letter">{person.design.letter}</span>
        {cue.dead && <span className="dead-mark">×</span>}
        {cue.activity && <span className="cue-icon" data-activity={cue.activity.action} title={cue.activity.label}>
          <Glyph name={cue.activity.icon} />
        </span>}
        {cue.low.map(low => (
          <span className="low-pin" key={low.key} data-need={low.key} title={low.label}><Glyph name={low.icon} />!</span>
        ))}
        {cue.items.map(item => (
          <span className="cue-item" key={item.kind} data-item={item.kind} title={item.label}>
            <Glyph name={item.icon} /><code>{item.count}</code>
          </span>
        ))}
      </button>
    </div>
  );
}

const relative = (box: DOMRect, origin: DOMRect): Rect => ({
  left: box.left - origin.left, top: box.top - origin.top, right: box.right - origin.left, bottom: box.bottom - origin.top,
});

/**
 * Place the cue groups for one drawn frame. The pins keep clear of every head, of the
 * controls and open panels (elements marked `data-reserve`) and of the quantity badges.
 * A group with no free place for its bubble is tried again as its tag alone.
 */
function layout(layer: HTMLElement, frame: SceneFrame, scene: WatchScene) {
  const origin = layer.getBoundingClientRect();
  const panels = [...layer.closest(".watch")!.querySelectorAll("[data-reserve]")]
    .map(node => relative(node.getBoundingClientRect(), origin));
  scene.reserve(panels);
  const reserved = panels.concat(frame.badges);
  const nodes = new Map<string, HTMLElement>();
  for (const node of layer.querySelectorAll<HTMLElement>("[data-cue]")) {
    delete node.dataset.compact;
    nodes.set(node.dataset.cue!, node);
  }
  const viewport = { width: frame.width, height: frame.height };
  const measure = (): CueGroup[] => frame.heads.flatMap(({ id, x, y }) => {
    const node = nodes.get(id);
    return node ? [{ id, head: { x, y }, size: { width: node.offsetWidth, height: node.offsetHeight } }] : [];
  });
  let groups = measure();
  let pins = new Map(placeCues(groups, viewport, frame.pxPerTile, reserved).map(pin => [pin.id, pin]));
  const crowded = groups.filter(({ id, head }) =>
    !pins.has(id) && head.x >= 0 && head.y >= 0 && head.x < viewport.width && head.y < viewport.height);
  if (crowded.length) {
    for (const { id } of crowded) nodes.get(id)!.dataset.compact = "true";
    groups = measure();
    pins = new Map(placeCues(groups, viewport, frame.pxPerTile, reserved).map(pin => [pin.id, pin]));
  }
  for (const [id, node] of nodes) {
    const pin = pins.get(id), line = layer.querySelector<SVGLineElement>(`[data-leader="${CSS.escape(id)}"]`)!;
    node.dataset.placed = String(pin !== undefined);
    line.style.visibility = pin ? "visible" : "hidden";
    if (!pin) continue;
    // Whole pixels: a tag at a fraction of a pixel is drawn soft, and not the same way twice.
    node.style.transform = `translate(${Math.round(pin.box.left)}px, ${Math.round(pin.box.top)}px)`;
    const { from, to } = pin.leader;
    line.setAttribute("x1", String(from.x)); line.setAttribute("y1", String(from.y));
    line.setAttribute("x2", String(to.x)); line.setAttribute("y2", String(to.y));
  }
}

/** The cue layer over the map. Content comes from recorded values; only places move. */
export function Cues({ cues, people, selectedId, scene, onOpen }: {
  cues: readonly ResidentCue[]; people: People; selectedId: string | null; scene: WatchScene | undefined;
  onOpen: (id: string) => void;
}) {
  const layer = useRef<HTMLDivElement>(null);
  useEffect(() => scene?.onLayout(frame => layout(layer.current!, frame, scene)), [scene]);
  return (
    <div className="cue-layer" ref={layer}>
      <svg className="leaders" aria-hidden="true" focusable="false">
        {cues.map(cue => <line key={cue.id} data-leader={cue.id} />)}
      </svg>
      {cues.map(cue =>
        <Cue key={cue.id} cue={cue} person={people.get(cue.id)!} selected={cue.id === selectedId} onOpen={onOpen} />)}
    </div>
  );
}
