import json
import sys
import unittest
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from gift_eval_ctx.rules import Strength, apply
from gift_eval_ctx.scoring import KEYS, bootstrap, leaderboard

HISTORY = np.array([0.0, 10.0])          # so level 50 means the value 5
WIDE = {"level_range": [-1000, 1000]}


class RuleTests(unittest.TestCase):
    def test_cut_never_makes_an_error_larger(self):
        random = np.random.default_rng(0)
        for _ in range(200):
            truth, base = random.normal(5, 3, 20), random.normal(5, 6, 20)
            macro = {"level_range": [truth.min() * 10, truth.max() * 10]}
            y = apply(base, HISTORY, macro, [], Strength())
            self.assertTrue((abs(y - truth) <= abs(base - truth) + 1e-9).all())

    def test_shift_reaches_the_named_level_only_inside_its_interval(self):
        effect = {"family": "mean_shift", "subtype": None, "start": 2, "end": 4, "intensity": 80}
        y = apply(np.ones(5), HISTORY, WIDE, [effect], Strength(shift=1))
        np.testing.assert_allclose(y, [1, 1, 8, 8, 8])

    def test_peak_reaches_the_named_height_and_returns(self):
        effect = {"family": "excursion", "subtype": "impulse", "start": 0, "end": 4, "intensity": 90}
        y = apply(np.ones(5), HISTORY, WIDE, [effect], Strength(bump=1))
        np.testing.assert_allclose(y[[0, 2, 4]], [1, 9, 1])

    def test_everything_off_changes_nothing(self):
        base = np.array([1.0, 2.0, 50.0])
        np.testing.assert_allclose(apply(base, HISTORY, WIDE, [], Strength(clip=False)), base)


class ScoringTests(unittest.TestCase):
    def setUp(self):
        index = pd.MultiIndex.from_tuples([("a/H", "short", "1", 0), ("a/H", "short", "2", 0), ("b/H", "short", "1", 0)], names=KEYS)
        self.scores = pd.DataFrame({"seasonal_naive": [1.0, 3.0, 1.0], "x": [2.0, 2.0, 0.25]}, index=index)

    def test_group_means_first_then_geometric_mean(self):
        self.assertAlmostEqual(leaderboard(self.scores)["x"], 0.5)      # groups: 2/2 = 1 and 0.25/1

    def test_naive_is_one_in_every_draw(self):
        np.testing.assert_allclose(bootstrap(self.scores, draws=50)["seasonal_naive"], 1)


class PageTests(unittest.TestCase):
    def test_readme_numbers_match_the_saved_result(self):
        result, text = json.loads((ROOT / "results/rules.json").read_text()), (ROOT / "README.md").read_text()
        for key in ("rules", "average", "rules_wrong_effects", "gpt_6_3_astra_hist_macro_micro"):
            self.assertIn(f"{result['score'][key]['value']:.3f}", text)

    def test_the_success_rule_is_met(self):
        minus = json.loads((ROOT / "results/rules.json").read_text())["rules_minus"]
        for control in ("average", "rules_wrong_effects"):
            self.assertLess(minus[control]["ci95"][1], 0)

    def test_no_source_was_used_twice(self):
        chosen, final = (json.loads((ROOT / f"results/{n}.json").read_text()) for n in ("rules_chosen", "rules"))
        self.assertFalse(set(chosen["development_sources"]) & set(final["sources"]))


if __name__ == "__main__":
    unittest.main()
