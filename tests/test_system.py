"""Run from the repository root: python -m unittest discover -s tests -v"""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from capstone import ai_guidance, allocation, cross_check, handoff, p2_analysis, valuation

GOOD = {"government_q2_2026": 990032, "government_q2_2025": 552983,
        "government_h1_2026": 1848442, "government_h1_2025": 1039946,
        "commercial_q2_2026": 945432, "commercial_q2_2025": 450714,
        "commercial_h1_2026": 1719605, "commercial_h1_2025": 847606}


class KnownAnswers(unittest.TestCase):
    def test_dcf_reproduces_project1(self):
        """Live engine matches Project 1's frozen results.json to the cent."""
        cases = valuation.run_dcf()["cases"]
        for name, expected in (("low", 16.6572), ("base", 30.1183), ("high", 65.9104)):
            self.assertAlmostEqual(cases[name]["per_share"], expected, places=3)

    def test_project2_baseline_unchanged(self):
        """Reused Project 2 engine still gives 60/0/0/40 on the four ETFs."""
        sleeves, corr, _ = p2_analysis.load()
        _, found = p2_analysis.portfolios(sleeves, corr)
        self.assertEqual([round(w * 100) for w in found["weights"]], [60, 0, 0, 40])

    def test_implied_return_by_hand(self):
        # Value 2x price over 1 year doubles: +100%. Value = price: 0%.
        self.assertAlmostEqual(handoff.implied_return(200, 100, 1), 1.0)
        self.assertAlmostEqual(handoff.implied_return(100, 100, 5), 0.0)
        # (121/100)^(1/2) - 1 = 10%.
        self.assertAlmostEqual(handoff.implied_return(121, 100, 2), 0.10)

    def test_price_does_not_change_dcf_value(self):
        """Interface rule: price sets the action, not the cash flows."""
        a = valuation.run_dcf(189.40)["cases"]["base"]["per_share"]
        b = valuation.run_dcf(150.00)["cases"]["base"]["per_share"]
        self.assertAlmostEqual(a, b, places=9)


class Integration(unittest.TestCase):
    def test_pltr_input_reaches_optimizer(self):
        """The DCF hand-off, not PLTR's trailing average, is the return the optimizer sees."""
        dcf = valuation.run_dcf()
        implied = handoff.handoff(dcf)["expected_return"]
        run = allocation.run(implied)
        self.assertAlmostEqual(dict((n, r) for n, r, _ in run["sleeves"])["PLTR"], implied)
        self.assertNotAlmostEqual(run["pltr_trailing_return"], implied, places=2)

    def test_cap_and_full_investment(self):
        run = allocation.run(0.50)  # an absurdly attractive PLTR return
        w = dict(zip(run["names"], run["found"]["weights"]))
        self.assertLessEqual(w["PLTR"], allocation.SINGLE_STOCK_CAP + 1e-12)
        self.assertAlmostEqual(sum(w.values()), 1.0)

    def test_contradiction_detected_at_reference_price(self):
        result = cross_check.contradiction_test(valuation.run_dcf())
        self.assertGreater(result["trailing_return"], 0)
        self.assertLess(result["dcf_return"], 0)
        self.assertTrue(result["contradiction"])

    def test_contract_flags_stale_price(self):
        """A price far from the return data's last price must be flagged."""
        dcf = valuation.run_dcf()
        dcf["price"] = dcf["price"] * 2
        rows = {rule: ok for rule, ok, _ in cross_check.shared_input_contract(dcf)}
        self.assertFalse(rows["DCF price within 10% of last data price"])

    def test_bad_price_rejected(self):
        with self.assertRaises(ValueError):
            valuation.run_dcf(0)


class AIGuard(unittest.TestCase):
    def test_accepts_correct_extraction(self):
        accepted, _ = ai_guidance.guard(GOOD)
        self.assertTrue(accepted)

    def test_rejects_invented_number(self):
        bad = dict(GOOD, commercial_h1_2026=1719650)  # transposed digits
        accepted, rows = ai_guidance.guard(bad)
        self.assertFalse(accepted)

    def test_rejects_swapped_columns(self):
        """Six-month and three-month swapped: numbers exist in the text but are misplaced."""
        bad = dict(GOOD, government_q2_2026=1848442, government_h1_2026=990032)
        accepted, _ = ai_guidance.guard(bad)
        self.assertFalse(accepted)

    def test_rejects_missing_field(self):
        bad = {k: v for k, v in GOOD.items() if k != "government_q2_2025"}
        self.assertFalse(ai_guidance.guard(bad)[0])

    def test_growth_computed_by_code(self):
        g = ai_guidance.growth(GOOD)
        self.assertAlmostEqual(g["government"], 1848442 / 1039946 - 1)

    def test_parse_handles_prose_around_json(self):
        self.assertEqual(ai_guidance.parse('Sure: {"a": 1} done')["a"], 1)


if __name__ == "__main__":
    unittest.main()
