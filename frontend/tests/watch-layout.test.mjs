import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { test } from "node:test";
import { placeCues } from "../src/watch/cues.ts";
import { fanMarks, seekMarks } from "../src/watch/seek.ts";

const fixture = JSON.parse(readFileSync(new URL("./fixtures/display-v2/dialogue.json", import.meta.url)));
const viewports = [
  { width: 1280, height: 800 },
  { width: 1600, height: 1000 },
];
const group = (id, x, y, width, height) => ({ id, head: { x, y }, size: { width, height } });
const separated = (a, b) =>
  a.right + 4 <= b.left || b.right + 4 <= a.left || a.bottom + 4 <= b.top || b.bottom + 4 <= a.top;

test("CV-T07 every resident in every recorded dialogue frame has a clear, connected pin at both sizes", () => {
  for (const viewport of viewports) {
    const { width: w, height: h } = viewport;
    const panels = [
      { left: w - 325, right: w, top: 70, bottom: h * 0.65 },
      { left: 0, right: w, top: h - 64, bottom: h },
    ];
    for (const frame of fixture.frames) {
      for (const scale of [18, 52, 120]) {
        const radius = 0.3 * scale;
        // A fixed test projection centred on the recorded meeting tile. The two
        // residents sharing that tile deliberately project to the very same head.
        const roster = frame.residents.map((r) =>
          group(r.id, w / 2 + (r.position.x - 33) * scale, h / 2 + (r.position.y - 32) * scale, 224, 80),
        );
        const reserved = [
          ...panels,
          ...roster.map(({ head }) => ({
            left: head.x - radius,
            right: head.x + radius,
            top: head.y - radius,
            bottom: head.y + radius,
          })),
        ];
        const pins = placeCues(roster, viewport, scale, panels);
        assert.deepEqual(
          pins.map((p) => p.id),
          roster.map((r) => r.id),
        );
        assert.deepEqual(placeCues(roster, viewport, scale, panels), pins);
        for (const [i, { box, leader }] of pins.entries()) {
          assert.ok(box.left >= 0 && box.right <= w && box.top >= 0 && box.bottom <= h);
          assert.ok(reserved.every((r) => separated(r, box)));
          reserved.push(box);
          const { head } = roster[i];
          assert.ok(
            Math.abs(Math.max(Math.abs(leader.from.x - head.x), Math.abs(leader.from.y - head.y)) - radius) <
              1e-8,
          );
          assert.ok(
            leader.to.x === box.left ||
              leader.to.x === box.right ||
              leader.to.y === box.top ||
              leader.to.y === box.bottom,
          );
        }
      }
    }
  }
});

test("CV-T07 priority, roster parity, vertical search, viewport edges and exhausted space", () => {
  const viewport = { width: 400, height: 300 };
  const resident = group("a", 200, 150, 60, 24);
  const above = { left: 170, right: 230, top: 110, bottom: 134 };
  const below = { left: 170, right: 230, top: 166, bottom: 190 };
  const left = { left: 124, right: 184, top: 138, bottom: 162 };
  const right = { left: 216, right: 276, top: 138, bottom: 162 };
  const layout = (roster, panels) => placeCues(roster, viewport, 40, panels);
  assert.deepEqual(layout([resident], [])[0].box, above);
  assert.deepEqual(layout([resident], [above])[0].box, below);
  assert.deepEqual(layout([resident], [above, below])[0].box, left);
  const hidden = group("offscreen", -1, 150, 50, 30);
  const odd = layout([hidden, resident], [above, below]);
  assert.deepEqual(
    odd.map((pin) => pin.box),
    [right],
  );
  const stacked = layout([resident], [above, below, left]);
  assert.equal(stacked.length, 1);
  const displacement = Math.min(Math.abs(above.top - stacked[0].box.top), Math.abs(below.top - stacked[0].box.top));
  assert.ok(displacement >= 24);
  assert.equal(displacement % 24, 0);
  assert.deepEqual(layout([resident], [{ left: 0, right: 400, top: 0, bottom: 300 }]), []);
  assert.deepEqual(layout([group("too large", 5, 5, 410, 30)], []), []);
  const edge = layout([group("corner", 0, 0, 50, 20)], []);
  assert.equal(edge[0].box.left, 0);
  assert.ok(edge[0].box.top >= 16);
});

test("D9 marks use public event identity and exact seek ticks with separate shapes, including after rewind", () => {
  const marks = (tick, mode) => seekMarks(fixture.events, tick, mode);
  const all = marks(0, "debug");
  assert.deepEqual(
    all.map((m) => [m.tick, m.kind]),
    [
      [1, "talk"],
      [1, "talk"],
      [2, "talk"],
      [2, "agreement"],
      [3, "delivery"],
      [4, "talk"],
      [5, "talk"],
    ],
  );
  assert.equal(new Set(all.map((m) => m.shape)).size, 3);
  for (const tick of [0, 5, 2, 1]) {
    assert.deepEqual(
      marks(tick, "watch"),
      all.filter((mark) => mark.tick <= tick),
    );
    assert.deepEqual(marks(tick, "debug"), all);
    for (const m of marks(tick, "watch"))
      assert.equal(fixture.events.find((e) => e.event_id === m.id).tick, m.tick);
  }
});

test("fan-out keeps collocated targets individually hittable with leaders to exact ticks at both sizes", () => {
  const all = seekMarks(fixture.events, 0, "debug");
  for (const { width } of viewports) {
    // Space left for the actual track after playback and clock controls.
    const track = width - 640,
      hit = 20,
      last = 1008;
    const crowded = Array.from({ length: 86 }, (_, i) => ({
      ...all[i % all.length],
      id: String(i),
      tick: i < 25 ? 0 : i < 62 ? 501 : last,
    }));
    const placed = fanMarks(crowded, last, track, hit);
    assert.deepEqual(placed, fanMarks(crowded, last, track, hit));
    assert.deepEqual(
      placed.map((m) => [m.id, m.tick]),
      crowded.map((m) => [m.id, m.tick]),
    );
    for (const [index, m] of placed.entries()) {
      assert.ok(m.x >= hit / 2 && m.x <= track - hit / 2);
      assert.deepEqual(m.leader, {
        from: { x: (track * m.tick) / last, y: 0 },
        to: { x: m.x, y: m.y - hit / 2 },
      });
      assert.ok(
        placed.slice(0, index).every((p) => Math.abs(p.x - m.x) >= hit || Math.abs(p.y - m.y) >= hit),
      );
    }
    assert.equal(fanMarks([{ ...all[0], tick: 0 }], 0, track, hit)[0].leader.from.x, 0);
    assert.deepEqual(fanMarks([], 0, track, hit), []);
  }
});
