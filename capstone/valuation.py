"""Corporate component: the Project 1 Palantir (PLTR) DCF, run live from the reused engine.

All currency amounts are USD; per-share values use the diluted share count from the
June 30, 2026 10-Q (Project 1 bridge). The engine in p1_model.py / p1_dcf.py is copied
unchanged from pierceappleton/palantir-corporate-finance (only the import path differs).
"""
import copy
import json
from pathlib import Path

from capstone import p1_model as m

ROOT = Path(__file__).resolve().parents[1]
P1_DIR = ROOT / "data" / "p1"


def load_inputs():
    """Return (historical inputs, assumptions) exactly as Project 1 stored them."""
    data = json.loads((P1_DIR / "historical.json").read_text(encoding="utf8"))
    config = json.loads((P1_DIR / "assumptions.json").read_text(encoding="utf8"))
    return data, config


def run_dcf(price=None, growth_2027=None):
    """Value the low/base/high cases.

    price: PLTR share price used for the committee action (defaults to the Project 1
        reference price, $189.40 at the Oct 5, 2026 close). Price does not enter the
        cash-flow forecast; it only sets the action thresholds.
    growth_2027: optional (commercial, government) growth rates that replace the base
        case's 2027 growth. Used only by the AI-verified momentum scenario.
    """
    data, config = load_inputs()
    m.check_history(data)  # fails loudly if the reported statements do not reconcile
    if price is not None:
        if not price > 0:
            raise ValueError("PLTR price must be positive.")
        config["price"] = float(price)
    cases = {}
    for name, case in config["cases"].items():
        case = copy.deepcopy(case)
        if growth_2027 is not None and name == "base":
            case["commercial_growth"][1], case["government_growth"][1] = growth_2027
        rows = m.forecast(case, data, config)
        v = m.value(rows, case, data, config)
        cases[name] = dict(per_share=v["per_share"], enterprise_value=v["enterprise_value"],
                           terminal_share=v["terminal_share"], wacc=case["wacc"],
                           terminal_growth=case["growth"])
    base = cases["base"]["per_share"]
    return dict(
        valuation_date=config["valuation_date"],
        price=config["price"],
        price_asof=config["price_asof"] if price is None else "user input",
        share_basis="diluted (basic + options + RSUs + PRSUs + SARs, June 30, 2026)",
        currency=config["currency"],
        cases=cases,
        action=m.action_for(config["price"], base, config),
        policy=config["recommendation_policy"],
    )
