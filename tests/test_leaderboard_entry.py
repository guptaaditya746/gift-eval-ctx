"""Checks of the official-metric port in scripts/leaderboard_entry.py. Skipped when numpy or pandas is missing (CI)."""
import sys
import unittest
from pathlib import Path

try:
    import numpy as np
    import pandas as pd
except ImportError:
    np = pd = None

ROOT = Path(__file__).resolve().parents[1]


@unittest.skipIf(np is None or pd is None, "needs numpy and pandas")
class OfficialMetricPort(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        sys.path.insert(0, str(ROOT / "scripts"))
        import leaderboard_entry
        cls.m = leaderboard_entry

    def test_seasonal_lags_from_the_official_docstring(self):
        for frequency, lag in {"H": 24, "10T": 144, "15T": 96, "5T": 288, "10S": 360, "D": 1}.items():
            self.assertEqual(self.m.seasonality(frequency), lag)

    def test_mase_drops_missing_history_and_targets(self):
        scale = self.m.scale([1.0, float("nan"), 2.0, 4.0], 1)          # NaN removed first: |2-1|, |4-2| -> 1.5
        self.assertAlmostEqual(scale, 1.5)
        self.assertAlmostEqual(self.m.mase([1.0, float("nan")], [2.5, 0.0], scale), 1.0)

    def test_wrong_partner_never_keeps_own_effects_in_groups_of_two_or_more(self):
        index = pd.MultiIndex.from_tuples([("a/H", "short", str(i), 0) for i in range(5)] + [("b/H", "short", "x", 0)],
                                          names=["dataset", "term", "item_id", "window_id"])
        partner = self.m.wrong_partner(pd.DataFrame({"v": range(6)}, index=index))
        self.assertTrue(all(partner[i] != i and partner[i] < 5 for i in range(5)))
        self.assertEqual(partner[5], 5)                                   # a group of one has no other example


if __name__ == "__main__":
    unittest.main()
