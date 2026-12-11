"""Per-call measures for the LR-04 captures: error classes, input size and cache hits.

Run from the repository root:

    uv run --directory backend python ../docs/tasks/post-p3.5/evidence/LR-04/call_summary.py \
        ../runs/lr04-five-on ../runs/lr04-five-off \
        --out ../docs/tasks/post-p3.5/evidence/LR-04/call-summary.json

Reads the dispatch and terminal facts of each attempt and the world events of each tick's
boundary. "Others in hearing" counts the other living residents on the same or an
adjacent tile (Chebyshev distance 1, the world file's `hearing_radius_tiles = 1`) when
the decision was dispatched.
"""

import argparse
import json
import statistics
import tomllib
from collections import Counter, defaultdict
from pathlib import Path

from living_island.agents.v2.calls.provider import Dispatch, Terminal
from living_island.persistence.v2.audit import AuditReader

ROSTER = Path(__file__).resolve().parents[5] / "content" / "worlds" / "five-residents.toml"
DAY = 144


def positions_by_tick(audit: AuditReader) -> dict[int, dict[str, tuple[int, int]]]:
    roster = tomllib.loads(ROSTER.read_text("utf-8"))["residents"]
    now = {row["id"]: tuple(row["position"]) for row in roster}
    by_tick = {0: dict(now)}
    for key in audit.keys(0, audit.cursor()):
        if not key.endswith(".boundary.json"):
            continue
        boundary = json.loads(audit.read(key))
        if not boundary["committed"]:
            continue
        for line in audit.read(boundary["events"]).splitlines():
            event = json.loads(line)
            if event["type"] == "resident_moved":
                to = event["payload"]["to"]
                now[event["actor_id"]] = (to["x"], to["y"])
            elif event["type"] == "resident_died":
                now.pop(event["payload"]["resident_id"], None)
        by_tick[boundary["tick"] + 1] = dict(now)
    return by_tick


def stats(values: list[int]) -> dict[str, int]:
    if not values:
        return {"n": 0}
    return {"n": len(values), "mean": round(statistics.fmean(values)), "max": max(values)}


def summarize(capture: Path) -> dict[str, object]:
    audit = AuditReader(capture / "resident.sqlite")
    keys = audit.keys(0, audit.cursor())
    claims: dict[tuple[str, int], Dispatch] = {}
    terminals: list[Terminal] = []
    for key in keys:
        if key.endswith(".dispatch.json"):
            claim = Dispatch.model_validate_json(audit.read(key))
            claims[claim.call.call_id, claim.n] = claim
        elif key.endswith(".terminal.json"):
            terminals.append(Terminal.model_validate_json(audit.read(key)))
    where = positions_by_tick(audit)
    ticks = sorted(where)
    errors: dict[str, Counter[str]] = defaultdict(Counter)
    by_day: dict[int, list[int]] = defaultdict(list)
    by_day_hit: Counter[str] = Counter()
    by_hearing: dict[int, list[int]] = defaultdict(list)
    by_resident: dict[str, list[int]] = defaultdict(list)
    for terminal in terminals:
        claim = claims[terminal.call_id, terminal.n]
        kind = claim.sent.manifest.call_kind
        errors[kind][terminal.error_class or "parsed"] += 1
        if kind not in ("decision", "decision_after_recall") or terminal.tokens.input is None:
            continue
        tick, resident = claim.call.tick, claim.call.resident_id
        size = terminal.tokens.input
        day = tick // DAY + 1
        by_day[day].append(size)
        by_day_hit[f"{day}:hit"] += terminal.tokens.cache_hit or 0
        by_day_hit[f"{day}:input"] += size
        by_resident[resident].append(size)
        seen = where[max(t for t in ticks if t <= tick)]
        x, y = seen[resident]
        near = sum(
            1
            for other, (ox, oy) in seen.items()
            if other != resident and max(abs(ox - x), abs(oy - y)) <= 1
        )
        by_hearing[near].append(size)
    return {
        "capture": capture.name,
        "outcomes_by_kind": {k: dict(sorted(v.items())) for k, v in sorted(errors.items())},
        "decision_input_by_game_day": {
            str(day): {
                **stats(values),
                "cache_hit_ratio": round(by_day_hit[f"{day}:hit"] / by_day_hit[f"{day}:input"], 4),
            }
            for day, values in sorted(by_day.items())
        },
        "decision_input_by_others_in_hearing": {
            str(n): stats(values) for n, values in sorted(by_hearing.items())
        },
        "decision_input_by_resident": {r: stats(v) for r, v in sorted(by_resident.items())},
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("captures", nargs="+", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    report = [summarize(capture) for capture in args.captures]
    args.out.write_text(
        json.dumps(report, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n"
    )


if __name__ == "__main__":
    main()
