"""F2: consolidation verdicts by reason, and the place witness rule before and after LR-03.

For each recorded consolidation, count operation verdicts by reason. For each operation
dropped for `provenance`, bind its observed sources with memory formation's own
`bind_sources`, first with the entries' recorded witness keys and then with the keys
`day-log/0.2` adds: the resident's own position for own perceptions, and an entity
target's position when the same packet shows it in sight. Positions come from the
recorded packets. Inferred and told sources are left out, so the check isolates the
witness rule. No provider is called.

    cd docs/tasks/post-p3.5/evidence/LR-03
    uv run --directory ../../../../../backend python \\
        ../docs/tasks/post-p3.5/evidence/LR-03/witness_counterfactual.py \\
        <capture> [<capture> ...] <output.json>
"""

import json
import sys
from collections import Counter
from pathlib import Path
from typing import Any

from diagnose import Capture

from living_island.agents.v2.calls.changes import NewRecord
from living_island.memory.v2.kinds import KindRegistry
from living_island.memory.v2.provenance import PerceptionEntry, SentInput, bind_sources
from living_island.memory.v2.records import Observed
from living_island.memory.v2.validation import InvalidOp, new_content

LOCATED = {"action_result", "body_change", "sleep", "progress", "inspection"}


def entries(capture: Capture) -> dict[str, dict[str, Any]]:
    found = {}
    for _, body in capture.facts.values():
        if body[:1] != b"{" or b'"member_paths"' not in body or b'"about"' not in body:
            continue
        try:
            entry = json.loads(body)
        except ValueError:
            continue
        if isinstance(entry, dict) and str(entry.get("id", "")).startswith("d:"):
            found[entry["id"]] = entry
    return found


def located(capture: Capture, entry: dict[str, Any]) -> set[str]:
    """The place keys day-log/0.2 gives this recorded entry."""
    if entry["type"] not in LOCATED or entry.get("delivery_id") is None:
        return set()
    view = capture.perception(entry["tick"])
    if view is None:
        return set()
    own = view["own_position"]
    keys = {f"place:{own['x']},{own['y']}"}
    if entry["type"] == "action_result":
        ids = {key.split(":", 1)[1] for key in entry["about"] if key.startswith("entity:")}
        for seen in view["visible_entities"]:
            if seen["entity_id"] in ids:
                keys.add(f"place:{seen['position']['x']},{seen['position']['y']}")
    return keys


def binds(
    content: Any, sources: list[Observed], recorded: dict[str, dict[str, Any]], extra: Any
) -> bool:
    sent = SentInput(
        "ella",
        "call",
        entries=tuple(
            PerceptionEntry(
                owner_id="ella",
                id=entry["id"],
                delivery_id=entry["delivery_id"],
                member_paths=tuple(entry["member_paths"]),
                type=entry["type"],
                about=frozenset(entry["about"]) | extra(entry),
            )
            for entry in recorded.values()
            if entry["type"] in PerceptionEntry.__dataclass_fields__["type"].type.__args__
            and entry.get("delivery_id")
        ),
    )
    return not bind_sources(sources, content, sent, {}, {}).provenance_error


def summarize(path: Path) -> dict[str, Any]:
    capture = Capture(path)
    recorded = entries(capture)
    registry = KindRegistry()
    consolidations = []
    for record in capture.kind(".consolidation.json"):
        verdicts = {v["op_id"]: v for v in record["verdicts"]}
        reasons = Counter(v["reason"] or v["result"] for v in record["verdicts"])
        rows = []
        for op in record["change_set"]["ops"]:
            verdict = verdicts.get(op.get("op_id"))
            if verdict is None or verdict["reason"] != "provenance":
                continue
            new = op.get("record") or {}
            # Subject keys come from the content alone; the recorded range uses field names.
            fields = {key: value for key, value in new.items() if key != "about_tick"}
            try:
                content = new_content(registry, NewRecord.model_validate(fields))
            except (InvalidOp, ValueError):
                continue
            sources = [
                Observed(entry_id=s["entry_id"])
                for s in new.get("sources", [])
                if s.get("kind") == "observed"
            ]
            if not sources:
                continue
            cited = {s.entry_id: recorded[s.entry_id] for s in sources if s.entry_id in recorded}
            rows.append(
                {
                    "op_id": op["op_id"],
                    "kind": new.get("kind"),
                    "gist": new.get("gist"),
                    "observed_bind_before": binds(content, sources, cited, lambda e: set()),
                    "observed_bind_after": binds(
                        content, sources, cited, lambda e: located(capture, e)
                    ),
                    "other_sources": sorted(
                        {s.get("kind") for s in new.get("sources", [])} - {"observed"}
                    ),
                }
            )
        consolidations.append(
            {
                "period": record["period_id"],
                "boundary_tick": record.get("boundary_tick"),
                "outcome": record.get("outcome"),
                "verdicts_by_reason": dict(sorted(reasons.items())),
                "provenance_drops": rows,
            }
        )
    drops = [row for c in consolidations for row in c["provenance_drops"]]
    return {
        "capture": path.name,
        "consolidations": consolidations,
        "provenance_drops_checked": len(drops),
        "bind_before": sum(row["observed_bind_before"] for row in drops),
        "bind_after": sum(row["observed_bind_after"] for row in drops),
    }


def main() -> None:
    *paths, out = sys.argv[1:]
    body = [summarize(Path(path)) for path in paths]
    with Path(out).open("w", encoding="utf-8", newline="\n") as handle:
        json.dump(body, handle, ensure_ascii=False, indent=1)
        handle.write("\n")
    for row in body:
        print(
            row["capture"], row["provenance_drops_checked"], row["bind_before"], row["bind_after"]
        )
        for c in row["consolidations"]:
            print("  ", c["period"], c["outcome"], c["verdicts_by_reason"])


if __name__ == "__main__":
    main()
