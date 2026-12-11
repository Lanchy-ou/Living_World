"""Rebuild each registered clay asset family from any working directory."""
import argparse
from pathlib import Path
import subprocess
import sys

#: Families only the dev-only specimen gallery reads. Their files go outside
#: `frontend/public/`, so the production build does not copy them. The library and the
#: poses are not among them: Watch draws them for a file that has entities (FE-06). Nor is
#: `island`, the scatter Watch draws, built from the landform kit's sculpts (FE-07).
SPECIMEN_FAMILIES = {"biomes", "lands", "town", "village"}


def main():
    root = Path(__file__).resolve().parent
    frontend = root.parents[1] / "frontend"
    parser = argparse.ArgumentParser()
    parser.add_argument("--blender", required=True, type=Path)
    parser.add_argument("--out", type=Path, default=frontend / "public/clay")
    parser.add_argument("--specimens-out", type=Path, default=frontend / "specimens/clay")
    args = parser.parse_args()
    for script in sorted(root.glob("*/build.py")):
        out = args.specimens_out if script.parent.name in SPECIMEN_FAMILIES else args.out
        subprocess.run([sys.executable, script, "--blender", args.blender, "--out", out], check=True)


if __name__ == "__main__":
    main()
