"""Rebuild every LR-02 decision request with the LR-03 versions during an offline replay.

The LR-02 capture replays unchanged with its own P3.5 versions. Beside it, a shadow day
log receives the same filtered deliveries and adopted outputs with `day-log/0.2`, and at
each model decision the request is assembled twice from the same inputs: once with the
P3.5 set and once with the LR-03 set (`prefix/0.2`, `state/0.2`, `state-map/0.4`,
`day-log/0.2`, `decision/0.5`). Both are counted with the harness's own wire framing.
No provider is called. Run it on a copy of the capture:

    uv run --directory backend python ../docs/tasks/post-p3.5/evidence/LR-03/shadow_requests.py \\
        <copy of runs/lr02-starter-ella> <output.json>
"""

import json
import sys
from pathlib import Path

from living_island.agents.v2.calls.contracts import LR03_WORDING, P35_WORDING, Contract, Wording
from living_island.agents.v2.calls.guard import Part
from living_island.agents.v2.calls.journal import Journal
from living_island.agents.v2.calls.wire import frame, part_tokens
from living_island.agents.v2.context.day_log import DayLog
from living_island.agents.v2.context.prefix import _verb_part
from living_island.agents.v2.context.state import render_current_state
from living_island.sim.v2.harness import live_resident as m14
from living_island.sim.v2.harness.loop import ResidentLoop
from living_island.sim.v2.harness.replay import continue_offline
from living_island.sim.v2.harness.starter_resident import StarterCase

TEXT_TICKS = (344, 372, 410, 416)
QUIET = Journal(lambda key, data: None, lambda key, data: None)


def main(capture_dir: Path, out: Path) -> None:
    case = StarterCase.load()
    phenomena = {key: row["text"] for key, row in case.pack.vocabulary.phenomena.items()}
    shadows: dict[str, DayLog] = {}
    copied: dict[str, int] = {}
    rows: list[dict[str, object]] = []
    texts: dict[int, dict[str, str]] = {}
    deliver, decide, publish = ResidentLoop.deliver, ResidentLoop.decide, ResidentLoop.publish

    def shadow(period_id: str) -> DayLog:
        if period_id not in shadows:
            shadows[period_id] = DayLog(period_id, QUIET, phenomena=phenomena, wording=LR03_WORDING)
        return shadows[period_id]

    def on_deliver(self, delivery, intents, agreements):  # type: ignore[no-untyped-def]
        before = self.period.log.period_id
        notified = deliver(self, delivery, intents, agreements)
        period = self.entries[0].id.rsplit(":", 1)[0][2:] if self.entries else before
        shadow(period).deliver(delivery)
        return notified

    def request(self, reasons, time_of_day, wording: Wording, log_parts) -> tuple[int, str]:  # type: ignore[no-untyped-def]
        context = self.period.context
        prefix = tuple(
            _verb_part(self.verbs, wording) if part.source.id == "verbs" else part
            for part in context.prefix.parts
        )
        _, view = self.memory()
        state = render_current_state(
            self.delivery.packet,
            reasons=reasons,
            time_of_day=time_of_day,
            mute=self.muted,
            intention=view.current_intention,
            dialogue=self.dialogue.sessions,
            wording=wording,
        )
        contract = Contract("decision", context.prefix.enabled_verbs, wording)
        parts: tuple[Part, ...] = (*prefix, *log_parts, *state.parts)
        user = "\n".join(part.text for part in parts)
        return frame("decision", contract.instructions, contract.schema, user).counted, "\n".join(
            p.text for p in state.parts
        )

    def on_decide(self, turn_id, reasons, time_of_day, act_ids):  # type: ignore[no-untyped-def]
        choice = decide(self, turn_id, reasons, time_of_day, act_ids)
        log = self.period.log
        mirror = shadow(log.period_id)
        # Recall entries have the same words in both versions; copy new ones in order.
        for entry in log.entries[copied.get(log.period_id, 0) :]:
            if entry.type == "recall":
                mirror._entries.append(entry)
        copied[log.period_id] = len(log.entries)
        if self.staged is None or self.period.context is None:
            return choice
        tick = self.delivery.packet.observed_tick
        stage = self.staged.stages[0].prepared.record
        old_entries = [entry.part for entry in log.entries]
        new_entries = [entry.part for entry in mirror.entries]
        before, old_state = request(self, reasons, time_of_day, P35_WORDING, old_entries)
        after, new_state = request(self, reasons, time_of_day, LR03_WORDING, new_entries)

        def own(entries):  # type: ignore[no-untyped-def]
            return sum(part_tokens(e.text) for e in entries if e.type == "own_response")

        rows.append(
            {
                "tick": tick,
                "period": log.period_id,
                "recorded_tokens": stage.candidates[0].manifest.tokens_total,
                "before_tokens": before,
                "after_tokens": after,
                "own_response_before": own(log.entries),
                "own_response_after": own(mirror.entries),
                "own_responses": sum(e.type == "own_response" for e in log.entries),
            }
        )
        if tick in TEXT_TICKS and tick not in texts:
            last = [e for e in log.entries if e.type == "own_response"][-1:]
            last_new = [e for e in mirror.entries if e.type == "own_response"][-1:]
            texts[tick] = {
                "state_before": old_state,
                "state_after": new_state,
                "last_own_response_before": last[0].text if last else "",
                "last_own_response_after": last_new[0].text if last_new else "",
                "last_results_after": "\n".join(
                    e.text
                    for e in mirror.entries[-12:]
                    if e.type in ("action_result", "body_change")
                ),
            }
        return choice

    def on_publish(self, turn_id, reasons, submission, fallback):  # type: ignore[no-untyped-def]
        record = publish(self, turn_id, reasons, submission, fallback)
        if record.output is not None:
            log = self.period.log
            raw = log.entries[-1].text if log.entries[-1].type == "own_response" else None
            shadow(log.period_id).response(record.tick, turn_id, raw, record.output)
            copied[log.period_id] = len(log.entries)
        return record

    ResidentLoop.deliver = on_deliver  # type: ignore[method-assign]
    ResidentLoop.decide = on_decide  # type: ignore[method-assign]
    ResidentLoop.publish = on_publish  # type: ignore[method-assign]
    capture = m14.Capture.open(capture_dir, case, write=False)
    world, runtime = capture.checkpoint(opening=True)
    # Re-runs the agent and binding logic and compares every emitted fact with the capture.
    continue_offline(
        world,
        runtime,
        capture.packets,
        capture.audit,
        case.session,
        boundaries=len(capture.boundaries()),
    )
    peak_before = max(rows, key=lambda row: row["before_tokens"])  # type: ignore[arg-type,return-value]
    peak_after = max(rows, key=lambda row: row["after_tokens"])  # type: ignore[arg-type,return-value]
    summary = {
        "decisions": len(rows),
        "peak_before": peak_before,
        "peak_after": peak_after,
        "mean_before": round(sum(r["before_tokens"] for r in rows) / len(rows)),  # type: ignore[misc]
        "mean_after": round(sum(r["after_tokens"] for r in rows) / len(rows)),  # type: ignore[misc]
    }
    body = {"summary": summary, "texts": texts, "rows": rows}
    with out.open("w", encoding="utf-8", newline="\n") as handle:
        json.dump(body, handle, ensure_ascii=False, indent=1)
        handle.write("\n")
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
