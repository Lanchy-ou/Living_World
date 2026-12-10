"""Total the LR-04 spend from the sanitized ledger bundles of the check and both arms.

Run from the repository root:

    uv run --directory backend python ../docs/tasks/post-p3.5/evidence/LR-04/spend_summary.py \
        ../runs/lr04-provider-check ../runs/lr04-five-on ../runs/lr04-five-off \
        --out ../docs/tasks/post-p3.5/evidence/LR-04/spend-summary.json

Each capture holds `sanitized-evidence.json`, the ledger bundle `publish_ledger` (or the
provider check) wrote from its own audit. The script projects each bundle with
`living_island.analysis.v2_spend` and adds the runs; it reads no capture database.
"""

import argparse
import json
from collections import Counter, defaultdict
from decimal import Decimal
from pathlib import Path

from living_island.analysis import v2_spend as spend

PICO = Decimal(10) ** 12


def cny(pico: int) -> str:
    return str((Decimal(pico) / PICO).normalize())


def resident(call_id: str) -> str:
    """`ella:t000008:decision` or a period call such as `p:ella:2:430:selection`."""
    parts = call_id.split(":")
    return parts[1] if parts[0] == "p" else parts[0]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("captures", nargs="+", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    runs: dict[str, object] = {}
    totals: Counter[str] = Counter()
    openings = set()
    for capture in args.captures:
        raw = (capture / "sanitized-evidence.json").read_bytes()
        ledger = spend.project(spend.read_evidence(raw))
        openings.add((ledger.opening.settled_cny, ledger.opening.source))
        if ledger.unbounded_attempts:
            raise SystemExit(f"{capture}: {ledger.unbounded_attempts} unbounded attempts")
        for run in ledger.runs:
            if run.run_id in runs:
                raise SystemExit(f"run {run.run_id} appears in two bundles")
            by_kind: dict[str, Counter[str]] = defaultdict(Counter)
            by_resident: dict[str, Counter[str]] = defaultdict(Counter)
            by_day: dict[str, Counter[str]] = defaultdict(Counter)
            outcomes: Counter[str] = Counter()
            dispositions: Counter[str] = Counter()
            for call in run.calls:
                outcomes[call.outcome] += 1
                rows = (by_kind[call.kind], by_resident[resident(call.call_id)])
                for row in rows:
                    row["calls"] += 1
                for attempt in call.attempts:
                    dispositions[attempt.disposition] += 1
                    tokens = attempt.tokens
                    figures = {
                        "attempts": 1,
                        "settled_pico": attempt.settled_pico or 0,
                        "reserve_pico": attempt.reserve_pico or 0,
                        "input": tokens.input or 0,
                        "cache_hit": tokens.cache_hit or 0,
                        "cache_miss": tokens.cache_miss or 0,
                        "output": tokens.output or 0,
                    }
                    for row in (*rows, by_day[str(attempt.date)]):
                        row.update(figures)
            settled = sum(row["settled_pico"] for row in by_kind.values())
            reserve = sum(row["reserve_pico"] for row in by_kind.values())
            totals.update(
                {
                    "settled_pico": settled,
                    "reserve_pico": reserve,
                    "calls": len(run.calls),
                    "attempts": sum(row["attempts"] for row in by_kind.values()),
                    **{
                        key: sum(row[key] for row in by_kind.values())
                        for key in ("input", "cache_hit", "cache_miss", "output")
                    },
                }
            )

            def table(rows: dict[str, Counter[str]]) -> dict[str, dict[str, object]]:
                return {
                    key: {
                        **{k: v for k, v in sorted(row.items()) if not k.endswith("_pico")},
                        "settled_cny": cny(row["settled_pico"]),
                        "reserve_cny": cny(row["reserve_pico"]),
                    }
                    for key, row in sorted(rows.items())
                }

            runs[run.run_id] = {
                "mode": run.mode,
                "date": str(run.date),
                "calls": len(run.calls),
                "settled_cny": cny(settled),
                "reserve_cny": cny(reserve),
                "call_outcomes": dict(sorted(outcomes.items())),
                "attempt_dispositions": dict(sorted(dispositions.items())),
                "by_kind": table(by_kind),
                "by_resident": table(by_resident),
                "by_date": table(by_day),
            }
    if len(openings) != 1:
        raise SystemExit("the bundles have different openings")
    ((opening_cny, _),) = openings
    report = {
        "opening_settled_cny": str(opening_cny),
        "cap_cny": "20",
        "runs": runs,
        "total": {
            "calls": totals["calls"],
            "attempts": totals["attempts"],
            "settled_cny": cny(totals["settled_pico"]),
            "outstanding_reserve_cny": cny(totals["reserve_pico"]),
            "headroom_cny": cny(20 * int(PICO) - totals["settled_pico"] - totals["reserve_pico"]),
            "input_tokens": totals["input"],
            "cache_hit_tokens": totals["cache_hit"],
            "cache_miss_tokens": totals["cache_miss"],
            "output_tokens": totals["output"],
            "cache_hit_ratio": round(totals["cache_hit"] / totals["input"], 4),
        },
    }
    args.out.write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n"
    )


if __name__ == "__main__":
    main()
