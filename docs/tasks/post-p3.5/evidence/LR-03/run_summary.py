"""Summarize resident survival and eating from verified Watch display files.

python docs/tasks/post-p3.5/evidence/LR-03/run_summary.py <display.json> [...] <output.json>
"""

import json
import sys
from collections import Counter
from pathlib import Path
from typing import Any


def summarize(path: Path) -> dict[str, Any]:
    replay = json.loads(path.read_text(encoding="utf-8"))
    frames = replay["frames"]
    residents: dict[str, dict[str, Any]] = {}
    urgent = replay["need_thresholds"]["urgent_satiety_below"]
    for frame in frames:
        for row in frame["residents"]:
            state = residents.setdefault(
                row["id"],
                {"died_tick": None, "min_satiety": row["satiety"], "ticks_satiety_urgent": 0},
            )
            if not row["alive"] and state["died_tick"] is None:
                state["died_tick"] = frame["tick"]
            if row["alive"]:
                state["min_satiety"] = min(state["min_satiety"], row["satiety"])
                state["ticks_satiety_urgent"] += row["satiety"] < urgent
            state["alive_at_end"] = row["alive"]
            state["last_satiety"] = row["satiety"]
    eats: Counter[str] = Counter()
    gathers: Counter[str] = Counter()
    for event in replay["events"]:
        if event["type"] == "act_settled":
            verb = event["payload"].get("verb")
            if verb == "eat":
                eats[event["actor_id"]] += 1
            elif verb == "gather":
                gathers[event["actor_id"]] += 1
    for actor, state in residents.items():
        state["eat_settled"] = eats[actor]
        state["gather_settled"] = gathers[actor]
    return {
        "display": path.name,
        "run_id": replay["run_id"],
        "last_tick": frames[-1]["tick"],
        "urgent_satiety_below": urgent,
        "residents": residents,
    }


def main() -> None:
    *paths, out = sys.argv[1:]
    body = [summarize(Path(path)) for path in paths]
    with Path(out).open("w", encoding="utf-8", newline="\n") as handle:
        json.dump(body, handle, ensure_ascii=False, indent=1)
        handle.write("\n")
    print(json.dumps(body, indent=1))


if __name__ == "__main__":
    main()
