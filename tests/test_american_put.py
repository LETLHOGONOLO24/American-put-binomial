
import unittest
import sys

from pathlib import Path
src_path = Path(__file__).resolve().parent.parent / "src"
sys.path.append(str(src_path))

from american_put import american_put_binomial


class TestAmericanPut(unittest.TestCase):

    def setUp(self):
        self.results = american_put_binomial(
            S0=100,
            K=100,
            r=0.05,
            sigma=0.20,
            T=1,
            N=3
        )

    def test_price_matches_manual_example(self):
        self.assertAlmostEqual(
            self.results["price"],
            6.49956,
            places=4
        )

    def test_option_price_is_nonnegative(self):
        self.assertGreaterEqual(self.results["price"], 0)

    def test_price_is_at_least_intrinsic_value(self):
        intrinsic_value = max(100 - 100, 0)

        self.assertGreaterEqual(
            self.results["price"],
            intrinsic_value
        )

    def test_tree_has_correct_number_of_levels(self):
        self.assertEqual(len(self.results["stock_tree"]), 4)
        self.assertEqual(len(self.results["option_tree"]), 4)

    def test_terminal_payoffs_are_nonnegative(self):
        for payoff in self.results["option_tree"][-1]:
            self.assertGreaterEqual(payoff, 0)

    def test_invalid_number_of_steps(self):
        with self.assertRaises(ValueError):
            american_put_binomial(
                S0=100,
                K=100,
                r=0.05,
                sigma=0.20,
                T=1,
                N=0
            )


if __name__ == "__main__":
    unittest.main()
