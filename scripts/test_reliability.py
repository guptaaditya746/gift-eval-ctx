import unittest

import pandas as pd

from reliability import mismatches


class Corruption(unittest.TestCase):
    def test_strata(self):
        index = pd.MultiIndex.from_product([["a", "b"], ["short", "long"], range(4)],
                                           names=["dataset", "term", "id"])
        order = mismatches(index, 31)
        self.assertEqual(sorted(order), list(range(len(index))))
        for i,j in enumerate(order):
            self.assertNotEqual(i,j)
            self.assertEqual(index[i][:2], index[j][:2])

    def test_singleton(self):
        index = pd.MultiIndex.from_tuples([("a", "short", 0)], names=["dataset","term","id"])
        with self.assertRaises(ValueError):
            mismatches(index, 31)


if __name__ == "__main__":
    unittest.main()
