"""LR-03 offline diagnosis of the LR-02 and M14 captures (read only, no model call).

Usage, from the repository root:

    python docs/tasks/post-p3.5/evidence/LR-03/diagnose.py \
        F:/p35-w1/lr02/runs/lr02-starter-ella F:/p35-w1/ev06r3/runs/m14-ev06-ella \
        docs/tasks/post-p3.5/evidence/LR-03/diagnosis.json

It reads each capture's `resident.sqlite` facts and `packets/<tick>.json` only. Request
text is rebuilt from the prepared manifests: every manifest entry names the SHA-256 of
its part, and the part is stored as a fact under that name.
"""

from __future__ import annotations

import json
import re
import sqlite3
import sys
from collections import Counter
from pathlib import Path
from typing import Any

ACTOR = "ella"


class Capture:
    def __init__(self, path: Path) -> None:
        self.path = path
        uri = f"file:{(path / 'resident.sqlite').as_posix()}?mode=ro"
        connection = sqlite3.connect(uri, uri=True)
        self.facts = {
            name: (seq, body)
            for seq, name, body in connection.execute("select seq, name, body from facts")
        }
        self._packets: dict[int, dict[str, Any] | None] = {}

    def kind(self, suffix: str) -> list[dict[str, Any]]:
        rows = [(seq, body) for name, (seq, body) in self.facts.items() if name.endswith(suffix)]
        return [json.loads(body) for _, body in sorted(rows)]

    def text(self, sha: str) -> str:
        fact = self.facts.get(sha)
        return "" if fact is None else fact[1].decode("utf-8")

    def perception(self, tick: int) -> dict[str, Any] | None:
        if tick not in self._packets:
            file = self.path / "packets" / f"{tick}.json"
            view = None
            if file.exists():
                batch = json.loads(file.read_text(encoding="utf-8"))
                for packet in batch["packets"]:
                    if packet["actor_id"] == ACTOR:
                        view = packet["perception"]
            self._packets[tick] = view
        return self._packets[tick]

    def feedback(self, last_tick: int) -> dict[str, tuple[int, dict[str, Any]]]:
        found: dict[str, tuple[int, dict[str, Any]]] = {}
        for tick in range(last_tick + 1):
            view = self.perception(tick)
            for item in view["action_feedback"] if view else ():
                found.setdefault(item["intent_id"], (tick, item))
        return found

    def manifest(self, prepared: dict[str, Any]) -> dict[str, Any]:
        candidate = prepared.get("admitted_candidate") or 0
        manifest: dict[str, Any] = prepared["candidates"][candidate]["manifest"]
        return manifest


def gather_rows(capture: Capture, last_tick: int) -> list[dict[str, Any]]:
    """Every model gather: target, result, and whether the request carried the id."""
    feedback = capture.feedback(last_tick)
    prepared = {
        name: json.loads(body)
        for name, (_, body) in capture.facts.items()
        if name.endswith(".prepared.json")
    }
    rows = []
    for decision in capture.kind(".decision.json"):
        submission = decision.get("submission")
        if not submission or submission["action"]["kind"] != "intent":
            continue
        intent = submission["action"]["intent"]
        if intent.get("verb") != "gather":
            continue
        target = (intent.get("target") or {}).get("id")
        sight = carrying = ""
        log = []
        manifest = capture.manifest(prepared[decision["prepared_cursors"][-1]])
        for section in manifest["sections"]:
            for entry in section["entries"]:
                words = capture.text(entry["sha256"])
                source = entry["source"]["id"]
                if source.endswith("/sight"):
                    sight = words
                elif source.endswith("/inventory"):
                    carrying = words
                elif section["section"] == "day_log":
                    log.append(words)
        result = feedback.get(intent["intent_id"])
        view = capture.perception(decision["tick"])
        rows.append(
            {
                "tick": decision["tick"],
                "origin": decision["origin"],
                "target": target,
                "status": result[1]["status"] if result else None,
                "failure_code": result[1]["failure_code"] if result else None,
                "phenomena": result[1]["phenomena"] if result else None,
                "target_in_sight": bool(target) and f" {target} " in f" {sight} ",
                "target_carried": bool(target) and target in carrying,
                "target_in_day_log": bool(target) and any(target in words for words in log),
                "fruit_tree_in_sight": "fruit_tree" in sight,
                "carried_units": sum(item["quantity"] for item in view["inventory"])
                if view
                else None,
                "own_position": view["own_position"] if view else None,
            }
        )
    return rows


def classify(row: dict[str, Any]) -> str:
    target = row["target"] or ""
    if row["failure_code"] == "INVALID_TARGET":
        if row["target_carried"]:
            return "invalid: own carried item"
        if row["target_in_sight"]:
            return "invalid: item lying in sight (needs pick_up)"
        if "fruit" in target:
            return "invalid: mangled or invented fruit-tree id"
        return "invalid: stale id not in sight"
    if row["failure_code"]:
        return row["failure_code"]
    if row["phenomena"] and "hands_full" in row["phenomena"]:
        return "done: hands_full"
    return "done: " + ",".join(row["phenomena"] or [])


def decision_sizes(capture: Capture) -> list[dict[str, Any]]:
    """Counted tokens of each prepared decision request, by section and day-log type."""
    rows = []
    for prepared in capture.kind(".prepared.json"):
        manifest = capture.manifest(prepared)
        if manifest["call_kind"] not in ("decision", "decision_after_recall"):
            continue
        tokens: Counter[str] = Counter()
        for section in manifest["sections"]:
            for entry in section["entries"]:
                name = section["section"]
                if name == "prefix" and entry["source"]["kind"] == "memory":
                    name = "prefix_memory"
                elif name == "day_log":
                    match = re.match(r"\[[^|]*\|[^|]*\| ([a-z_]+)\]", capture.text(entry["sha256"]))
                    name = "log:" + (match.group(1) if match else "?")
                elif entry["source"]["id"].endswith("/map"):
                    name = "state_map"
                tokens[name] += entry["tokens"]
        call = prepared["call"]
        rows.append(
            {
                "tick": call["tick"],
                "period": call["period_id"],
                "kind": manifest["call_kind"],
                "total": sum(tokens.values()),
                "sections": dict(sorted(tokens.items())),
            }
        )
    return rows


def provider_inputs(capture: Capture) -> dict[str, dict[str, int]]:
    """Provider-reported input tokens per call kind (actual, not the upper-bound counter)."""
    by_kind: dict[str, list[int]] = {}
    for terminal in capture.kind(".terminal.json"):
        tokens = terminal.get("tokens") or {}
        if tokens.get("input") is not None:
            by_kind.setdefault(terminal["call_id"].split(":")[-1], []).append(tokens["input"])
    return {
        kind: {"n": len(v), "min": min(v), "max": max(v), "mean": sum(v) // len(v)}
        for kind, v in sorted(by_kind.items())
    }


def summarize(path: Path, last_tick: int) -> dict[str, Any]:
    capture = Capture(path)
    gathers = gather_rows(capture, last_tick)
    by_day: dict[str, Counter[str]] = {}
    for row in gathers:
        by_day.setdefault(str(row["tick"] // 144 + 1), Counter())[classify(row)] += 1
    sizes = decision_sizes(capture)
    return {
        "capture": path.as_posix(),
        "gathers_by_day": {day: dict(sorted(c.items())) for day, c in sorted(by_day.items())},
        "gathers": [{**row, "class": classify(row)} for row in gathers],
        "decision_sizes": sizes,
        "provider_input_tokens": provider_inputs(capture),
    }


def main() -> None:
    lr02, m14, out = (Path(arg) for arg in sys.argv[1:4])
    result = {"lr02": summarize(lr02, 432), "m14": summarize(m14, 576)}
    text = json.dumps(result, indent=1, sort_keys=True) + "\n"
    out.write_text(text, encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
