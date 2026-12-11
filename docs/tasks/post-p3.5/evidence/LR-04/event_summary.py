"""Summarize what each LR-04 resident did, from the world events each tick's boundary holds.

Run from the repository root:

    uv run --directory backend python ../docs/tasks/post-p3.5/evidence/LR-04/event_summary.py \
        ../runs/lr04-five-on ../runs/lr04-five-off \
        --out ../docs/tasks/post-p3.5/evidence/LR-04/event-summary.json

Every committed tick writes one boundary fact whose `events` blob is the tick's engine
events (JSON lines). The script reads only those blobs and the decision records, so it
counts what the world resolved, not what the residents said they would do.
"""

import argparse
import json
from collections import Counter, defaultdict
from pathlib import Path

from living_island.persistence.v2.audit import AuditReader
from living_island.sim.v2.harness.loop import DecisionRecord

NEEDS = ("hydration", "satiety", "health", "stamina")
SAMPLE_EVERY = 24


def events(audit: AuditReader) -> list[dict]:
    rows = []
    for key in audit.keys(0, audit.cursor()):
        if key.endswith(".boundary.json"):
            boundary = json.loads(audit.read(key))
            if boundary["committed"]:
                rows += [json.loads(line) for line in audit.read(boundary["events"]).splitlines()]
    return rows


def summarize(capture: Path) -> dict[str, object]:
    audit = AuditReader(capture / "resident.sqlite")
    rows = events(audit)
    per: dict[str, dict[str, object]] = defaultdict(
        lambda: {
            "started": Counter(),
            "failed": Counter(),
            "settled_verbs": Counter(),
            "stopped": Counter(),
            "unmatched": Counter(),
            "drinks": [],
            "eats": [],
            "sleeps": [],
            "spoken": 0,
            "heard": 0,
            "fallbacks": Counter(),
            "needs_min": {},
            "first_zero": {},
            "ticks_at_zero": Counter(),
            "track": {},
            "death": None,
        }
    )
    last_tick = 0
    for row in rows:
        tick, kind, payload = row["tick"], row["type"], row["payload"]
        last_tick = max(last_tick, tick)
        actor = row["actor_id"]
        if kind == "action_started":
            per[actor]["started"][payload["verb"] or payload["action"]] += 1
        elif kind == "action_failed":
            label = f"{payload['verb'] or payload['action']}:{payload['failure_code']}"
            per[actor]["failed"][label] += 1
        elif kind == "action_stopped":
            per[actor]["stopped"][
                f"{payload['verb'] or payload['action']}:{payload['reason']}"
            ] += 1
        elif kind == "act_settled":
            per[actor]["settled_verbs"][f"{payload['verb']}:{payload['kind']}"] += 1
        elif kind == "attempt_unmatched":
            per[actor]["unmatched"][payload["verb"]] += 1
        elif kind == "utterance_spoken":
            per[actor]["spoken"] += 1
        elif kind == "utterance_heard":
            per[payload["listener_id"]]["heard"] += 1
        elif kind == "agent_fallback_used":
            per[payload["resident_id"]]["fallbacks"][payload["reason"]] += 1
        elif kind == "resident_fell_asleep":
            per[payload["resident_id"]]["sleeps"].append([tick, payload["duration_ticks"]])
        elif kind == "resident_died":
            per[payload["resident_id"]]["death"] = {
                "tick": tick,
                "cause": payload["cause"],
                "position": [payload["position"]["x"], payload["position"]["y"]],
            }
        elif kind == "resident_moved":
            to = payload["to"]
            per[actor]["position"] = [to["x"], to["y"]]
        elif kind == "needs_changed":
            resident = per[payload["resident_id"]]
            for change in payload["changes"]:
                need, before, after = change["need_id"], change["before"], change["after"]
                if need not in NEEDS:
                    continue
                resident.setdefault("now", {})[need] = after
                low = resident["needs_min"]
                low[need] = min(low.get(need, after), after)
                if after == 0:
                    resident["ticks_at_zero"][need] += 1
                    resident["first_zero"].setdefault(need, tick)
                if need == "hydration" and after - before >= 1000:
                    resident["drinks"].append(tick)
                if need == "satiety" and after - before >= 1000:
                    resident["eats"].append(tick)
        for resident in per.values():
            if tick % SAMPLE_EVERY == 0 and "now" in resident:
                resident["track"].setdefault(
                    str(tick), {**resident["now"], "position": resident.get("position")}
                )
    decisions: Counter[str] = Counter()
    origins: dict[str, Counter[str]] = defaultdict(Counter)
    for key in audit.keys(0, audit.cursor()):
        if key.endswith(".decision.json"):
            record = DecisionRecord.model_validate_json(audit.read(key))
            decisions[record.resident_id] += 1
            origins[record.resident_id][str(record.origin)] += 1
    out = {}
    for resident_id, resident in sorted(per.items()):
        if resident_id in (None, "world"):
            continue
        resident.pop("now", None)
        out[resident_id] = {
            key: dict(sorted(value.items())) if isinstance(value, Counter) else value
            for key, value in resident.items()
        }
        out[resident_id]["decision_records"] = decisions[resident_id]
        out[resident_id]["decision_origins"] = dict(sorted(origins[resident_id].items()))
    return {"capture": capture.name, "last_tick": last_tick, "residents": out}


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
