"""Rebuild each registered clay asset family from any working directory."""
import argparse
from pathlib import Path
import subprocess
import sys


def main():
    root = Path(__file__).resolve().parent
    parser = argparse.ArgumentParser()
    parser.add_argument("--blender", required=True, type=Path)
    parser.add_argument("--out", type=Path, default=root.parents[1] / "frontend/public/clay")
    args = parser.parse_args()
    for script in sorted(root.glob("*/build.py")):
        subprocess.run([sys.executable, script, "--blender", args.blender, "--out", args.out], check=True)


if __name__ == "__main__":
    main()
