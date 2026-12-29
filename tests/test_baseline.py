import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from gift_eval_ctx.baseline import mase


class BaselineTests(unittest.TestCase):
    def test_known_result(self):
        self.assertAlmostEqual(mase([2, 4], [6], [5], 1), 0.5)

    def test_invalid_input(self):
        with self.assertRaises(ValueError):
            mase([1, 1], [1], [1], 1)
