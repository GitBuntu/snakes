import unittest

from justpython.overfitting_demo import evaluate_tree_depths


class OverfittingDemoTests(unittest.TestCase):
    def test_unrestricted_tree_has_a_larger_generalization_gap(self):
        scores = evaluate_tree_depths()
        shallow_gap = scores["shallow"]["training"] - scores["shallow"]["testing"]
        unrestricted_gap = (
            scores["unrestricted"]["training"] - scores["unrestricted"]["testing"]
        )

        self.assertGreater(
            scores["unrestricted"]["training"], scores["shallow"]["training"]
        )
        self.assertGreater(unrestricted_gap, shallow_gap)


if __name__ == "__main__":
    unittest.main()
