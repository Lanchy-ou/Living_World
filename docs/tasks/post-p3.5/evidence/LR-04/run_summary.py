"""Summarize LR-04 captures (fake or paid) from their audit and display files.

Usage, from the repository root:

    uv run --directory backend python ../docs/tasks/post-p3.5/evidence/LR-04/run_summary.py \
        ../runs/lr04-fake-on ../runs/lr04-fake-on-display.json \
        ../runs/lr04-fake-off ../runs/lr04-fake-off-display.json \
        --out ../docs/tasks/post-p3.5/evidence/LR-04/fake-pilot-summary.json

Counts come from the facts the harness writes for each attempt (prepared, dispatch and
terminal records) and from the verified display file, never from text search.
"""

import argparse
import json
import statistics
from collections import Counter, defaultdict
from pathlib import Path

from living_island.agents.v2.calls.provider import Dispatch, Terminal
from living_island.contract.display_v3 import DisplayReplay
from living_island.persistence.v2.audit import AuditReader
from living_island.sim.v2.harness.loop import DecisionRecord


def summarize(capture: Path, display_path: Path) -> dict[str, object]:
    audit = AuditReader(capture / "resident.sqlite")
    keys = audit.keys(0, audit.cursor())
    by_kind: Counter[str] = Counter()
    by_resident: Counter[str] = Counter()
    invalid: Counter[str] = Counter()
    decision_inputs: dict[str, list[int]] = defaultdict(list)
    peak: dict[str, tuple[int, int]] = {}
    tokens = Counter[str]()
    fallbacks: Counter[str] = Counter()
    origins: Counter[str] = Counter()
    consolidations: list[dict[str, object]] = []
    for key in keys:
        if key.endswith(".dispatch.json"):
            claim = Dispatch.model_validate_json(audit.read(key))
            kind = claim.sent.manifest.call_kind
            resident = claim.call.resident_id
            by_kind[kind] += 1
            by_resident[resident] += 1
            counted = claim.sent.manifest.tokens_total
            if kind in ("decision", "decision_after_recall"):
                decision_inputs[resident].append(counted)
                if counted > peak.get(resident, (0, 0))[0]:
                    peak[resident] = (counted, claim.call.tick)
        elif key.endswith(".terminal.json"):
            terminal = Terminal.model_validate_json(audit.read(key))
            if terminal.error_class is not None:
                invalid[terminal.error_class] += 1
            for field in ("input", "cache_hit", "cache_miss", "output"):
                value = getattr(terminal.tokens, field)
                if value is not None:
                    tokens[field] += value
        elif key.endswith(".consolidation.json"):
            # The summary reads only plain fields of the consolidation record.
            row = json.loads(audit.read(key))
            consolidations.append(
                {
                    "resident": row["resident_id"],
                    "arm": row["arm"],
                    "boundary_tick": row["boundary_tick"],
                    "outcome": row["outcome"],
                    "reason": row["reason"],
                    "verdicts": dict(
                        Counter(f"{v['result']}:{v['reason']}" for v in row["verdicts"])
                    ),
                }
            )
        elif key.endswith(".decision.json"):
            record = DecisionRecord.model_validate_json(audit.read(key))
            if record.origin is not None:
                origins[record.origin] += 1
            if record.fallback.used:
                fallbacks[record.resident_id] += 1
    replay = DisplayReplay.model_validate_json(display_path.read_bytes())
    final = replay.frames[-1]
    spoken = [e for e in replay.events if e.type == "utterance_spoken"]
    return {
        "run_id": replay.run_id,
        "result": json.loads((capture / "result.json").read_text("utf-8"))
        if (capture / "result.json").exists()
        else None,
        "frames": len(replay.frames),
        "controls": {r.id: r.control for r in replay.residents},
        "attempts_by_kind": dict(sorted(by_kind.items())),
        "attempts_by_resident": dict(sorted(by_resident.items())),
        "attempts_total": sum(by_kind.values()),
        "error_classes": dict(sorted(invalid.items())),
        "decision_origins": dict(sorted(origins.items())),
        "fallback_turns_by_resident": dict(sorted(fallbacks.items())),
        "decision_counted_input": {
            resident: {
                "attempts": len(values),
                "mean": round(statistics.fmean(values)),
                "min": min(values),
                "max": max(values),
                "max_at_tick": peak[resident][1],
            }
            for resident, values in sorted(decision_inputs.items())
        },
        "reported_tokens": dict(tokens),
        "consolidations": consolidations,
        "spoken_lines_by_resident": dict(sorted(Counter(e.actor_id for e in spoken).items())),
        "self_reports_by_resident": dict(
            sorted(Counter(r.resident_id for r in replay.self_reports).items())
        ),
        "final_residents": {
            r.id: {
                "alive": r.alive,
                "position": [r.position.x, r.position.y],
                "satiety": r.satiety,
                "hydration": r.hydration,
                "stamina": r.stamina,
                "health": r.health,
            }
            for r in final.residents
        },
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pairs", nargs="+", type=Path, help="capture and display, per arm")
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    pairs = list(zip(args.pairs[::2], args.pairs[1::2], strict=True))
    body = {"arms": [summarize(capture, display) for capture, display in pairs]}
    args.out.write_text(
        json.dumps(body, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n"
    )


if __name__ == "__main__":
    main()
