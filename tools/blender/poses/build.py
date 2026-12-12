"""Build the pose GLB and its record from the triangles actually exported.

The committed files live in frontend/public/clay/: Watch draws the stances for a replay
whose frames carry entity rows (FE-06), and the dev-only specimen gallery shows them all.
"""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import catalogue  # noqa: E402

# The residents family counts the triangles under each root; a posed figure is counted the same way.
_spec = importlib.util.spec_from_file_location("residents_build", HERE.parent / "residents/build.py")
_residents = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_residents)
triangle_counts = _residents.triangle_counts

#: The resident budget of frontend-design-v0.2 §3.3, with the flask where the pose shows it.
BUDGET = 15_000


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--blender", required=True, type=Path)
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("--only", nargs="*", default=list(catalogue.FIGURES),
                        help="Figures to build, for a quick look (the committed file holds all)")
    parser.add_argument("--detail", choices=("standard", "hi"), default="standard")
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    asset = args.out.resolve() / catalogue.FILE
    subprocess.run([args.blender, "--background", "--factory-startup", "--threads", "1",
                    "--python-exit-code", "1", "--python", str(HERE / "sculpt.py"), "--", str(asset), *args.only],
                   env={**os.environ, "LI_CLAY_DETAIL": args.detail}, check=True)
    data = asset.read_bytes()
    total, roots = triangle_counts(data)
    figures = catalogue.rows(roots.get, args.only)
    budget = 40_000 if args.detail == "hi" else BUDGET
    for row in figures:
        assert row["triangles"] <= budget, f"{row['node']}: {row['triangles']} triangles, budget {budget}"
    record = [{"file": asset.name, "script": catalogue.SCRIPT, "sha256": hashlib.sha256(data).hexdigest(),
               "triangles": total, "licence": catalogue.LICENCE, "figures": figures}]
    asset.with_suffix(".record.json").write_text(json.dumps(record, indent=2) + "\n", encoding="utf8", newline="\n")
    print({key: value for key, value in record[0].items() if key != "figures"}, len(data), "bytes")


if __name__ == "__main__":
    main()
