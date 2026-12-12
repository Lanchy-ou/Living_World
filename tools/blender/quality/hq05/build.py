"""Build the original four seafront subjects and three village neighbours."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from kit import cockle
from publish import build

if __name__ == "__main__":
    build(
        "hq05",
        "Cockle House · shared kit",
        "Seafront pilot and west bank",
        {
            "shore_cottage": cockle,
        },
    )
