"""Exercise the Blender host's rejection path without rewriting the exported kit."""

import unittest

import build
import catalogue


class TestLandBudgets(unittest.TestCase):
    def test_distance_limits(self):
        # A synthetic triangle reader stands in for the GLB index counts. The same
        # catalogue and host checker run before the real build writes its record.
        counts = {
            "cover_tidepool_a": (400, 120, 24),
            "seastack_a": (3000, 800, 45),
            "kelp_a": (3000, 800, 45),
            "reef_a": (3000, 800, 45),
            "marram_a": (3000, 800, 45),
            "shells_a": (3000, 800, 45),
            "firspire_a": (3000, 800, 70),
            "bracken_a": (3000, 800, 45),
            "toadstools_a": (3000, 800, 45),
            "crag_a": (3000, 800, 45),
            "ledge_a": (3000, 800, 45),
            "scree_a": (3000, 800, 45),
            "cascade_a": (3000, 800, 45),
            "riffle_a": (3000, 800, 45),
            "iris_a": (3000, 800, 45),
        }
        measured = {
            node + suffix: limit
            for node, limits in counts.items()
            for suffix, limit in zip(catalogue.STOPS.values(), limits, strict=True)
        }
        rows = [row for row in catalogue.rows(measured.get) if row["landform"] in ("coast", "valley")]
        self.assertEqual([row["node"] for row in rows], list(counts))
        build.check_budgets(rows)
        for row in rows:
            for stop, limit in row["triangles"].items():
                with self.subTest(node=row["node"], stop=stop):
                    bad = {**row, "triangles": {**row["triangles"], stop: limit + 1}}
                    with self.assertRaisesRegex(AssertionError, f"{row['node']} {stop}: {limit + 1} triangles, budget {limit}"):
                        build.check_budgets([bad])

    def test_subset_skips_an_absent_piece_but_rejects_an_incomplete_one(self):
        rows = catalogue.rows({"kelp_a": 2941, "kelp_a_mid": 719}.get)
        with self.assertRaisesRegex(AssertionError, "kelp_a: no map copy"):
            build.check_budgets(rows, only="kelp")


if __name__ == "__main__":
    unittest.main()
