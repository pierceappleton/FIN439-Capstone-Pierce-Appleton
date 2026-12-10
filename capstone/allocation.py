"""Investment component: the Project 2 Meridian Foundation allocation, with PLTR added.

Reuses the Project 2 engine (p2_portfolio.py, copied unchanged) for return/risk
estimates, covariance, the 5-point weight grid and portfolio math. What is new:
  * a fifth candidate sleeve, PLTR, whose expected return comes from the DCF hand-off
    instead of its trailing average;
  * a single-stock cap, a tested PLTR liquidity check, a proposed calendar-year loss
    limit and the 40/60 benchmark (gaps flagged in the Project 2 feedback).
Decimal units. Arithmetic annualization, as in Project 2.
"""
import csv
import math
from pathlib import Path

from capstone import p2_portfolio as p

ROOT = Path(__file__).resolve().parents[1]
PRICES = ROOT / "data" / "prices.csv"
VOLUME = ROOT / "data" / "pltr_monthly_volume.csv"

FUND_SIZE = 100_000_000          # $100M endowment (Project 2 mandate)
OBJECTIVE = 0.065                # CPI 2.5% + 4% (Project 2 mandate)
RESERVE = {"BIL", "IEF"}         # reserve-eligible sleeves
RESERVE_MIN = 0.03               # Project 2 reserve floor
SINGLE_STOCK_CAP = 0.05          # proposed: no single company above 5% of the fund
LIQUID_MIN = 0.90                # 90% sellable within five trading days
PARTICIPATION = 0.10             # sell at most 10% of a day's volume
LOSS_LIMIT = -0.08               # proposed calendar-year loss limit (designed to trip in a 2008-style crisis)
BENCHMARK = {"LQD": 0.40, "VT": 0.60}  # 40% investment-grade bonds / 60% global equity


def estimates(last_36=False, path=PRICES):
    """Historical annual mean, volatility and correlations for all five sleeves."""
    return p.estimate_from_csv(path, last_36)


def with_pltr_return(sleeves, pltr_return):
    """Replace PLTR's trailing-average return with the supplied expected return."""
    return [(n, pltr_return if n == "PLTR" else r, v) for n, r, v in sleeves]


def search(sleeves, corr, objective=OBJECTIVE, reserve_min=RESERVE_MIN,
           cap=SINGLE_STOCK_CAP, cost=0.0):
    """Lowest-volatility 5-point-grid mix meeting the return target, reserve and cap.

    Same rule as Project 2's p2_portfolio.search, plus the single-stock cap on PLTR.
    Returns None when no grid mix is feasible.
    """
    net = [(n, r - cost, v) for n, r, v in sleeves]
    cov = p.covariance_matrix(net, corr)
    names = [s[0] for s in net]
    best = None
    for weights in p.weight_grid(len(net)):
        if "PLTR" in names and weights[names.index("PLTR")] > cap + 1e-12:
            continue
        value = p.expected_return(weights, net)
        reserve = sum(w for w, n in zip(weights, names) if n in RESERVE)
        if value + 1e-12 < objective or reserve + 1e-12 < reserve_min:
            continue
        risk = p.portfolio_volatility(weights, cov)
        if best is None or risk < best["volatility"] - 1e-12:
            best = dict(weights=list(weights), expected_return=value,
                        volatility=risk, reserve=reserve)
    return best


def pltr_liquidity_capacity(path=VOLUME, prices=PRICES, months=12):
    """Dollars of PLTR sellable in five days at 10% of average daily dollar volume.

    Uses the last 12 months of monthly shares traded x month-end price / 21 trading days.
    """
    with open(path, newline="") as f:
        volume = [float(r[1]) for r in list(csv.reader(f))[1:]][-months:]
    with open(prices, newline="") as f:
        rows = list(csv.reader(f))
    col = rows[0].index("PLTR")
    price = [float(r[col]) for r in rows[1:]][-months:]
    daily_dollars = sum(v * px / 21 for v, px in zip(volume, price)) / months
    return 5 * PARTICIPATION * daily_dollars


def calendar_year_returns(weights, names, path=PRICES):
    """Full-calendar-year returns of a monthly-rebalanced mix (2022-2025 in this file)."""
    with open(path, newline="") as f:
        rows = list(csv.reader(f))
    header = rows[0]
    idx = [header.index(n) for n in names]
    data = [(r[0], [float(r[i]) for i in idx]) for r in rows[1:]]
    by_year = {}
    for (d0, p0), (d1, p1) in zip(data, data[1:]):
        month_ret = sum(w * (b / a - 1) for w, a, b in zip(weights, p0, p1))
        by_year.setdefault(d1[:4], []).append((d1, month_ret))
    # A full year needs the Dec-to-Dec chain: 12 monthly returns ending in December.
    full = {y: v for y, v in by_year.items() if len(v) == 12}
    return {y: math.prod(1 + r for _, r in v) - 1 for y, v in sorted(full.items())}


def mandate_checks(weights, sleeves, objective=OBJECTIVE, reserve_min=RESERVE_MIN,
                   cap=SINGLE_STOCK_CAP, loss_limit=LOSS_LIMIT, cost=0.0):
    """Per-rule PASS/FAIL rows for one weight vector, plus the measured values."""
    names = [s[0] for s in sleeves]
    ret = p.expected_return(weights, sleeves) - cost
    reserve = sum(w for w, n in zip(weights, names) if n in RESERVE)
    pltr_w = weights[names.index("PLTR")] if "PLTR" in names else 0.0
    capacity = pltr_liquidity_capacity()
    pltr_liquid = pltr_w * FUND_SIZE <= capacity
    # ETFs are treated as liquid (daily-traded, very deep markets; volume not downloaded).
    liquid = sum(w for w, n in zip(weights, names) if n != "PLTR") + (pltr_w if pltr_liquid else 0)
    years = calendar_year_returns(weights, names)
    worst_year, worst = min(years.items(), key=lambda kv: kv[1])
    rows = [
        ("Fully invested (sum = 100%)", abs(sum(weights) - 1) < 1e-9, f"{sum(weights):.0%}"),
        ("Long-only", min(weights) >= -1e-12, f"min {min(weights):.0%}"),
        (f"Expected net return >= {objective:.1%}", ret + 1e-12 >= objective, f"{ret:.2%}"),
        (f"Reserve (BIL + IEF) >= {reserve_min:.0%}", reserve + 1e-12 >= reserve_min, f"{reserve:.0%}"),
        (f"PLTR <= {cap:.0%} single-stock cap", pltr_w <= cap + 1e-12, f"{pltr_w:.0%}"),
        (f"Liquid within 5 days >= {LIQUID_MIN:.0%}", liquid + 1e-12 >= LIQUID_MIN,
         f"{liquid:.0%} (PLTR 5-day capacity ${capacity / 1e6:,.0f}M)"),
        (f"Worst calendar year >= {loss_limit:.0%} (proposed limit)", worst >= loss_limit,
         f"{worst:.1%} in {worst_year}"),
    ]
    return rows, all(ok for _, ok, _ in rows)


def run(pltr_return, last_36=False, objective=OBJECTIVE, reserve_min=RESERVE_MIN,
        cap=SINGLE_STOCK_CAP, loss_limit=LOSS_LIMIT, cost=0.0):
    """Constrained mix, benchmark and mandate verdicts with PLTR at `pltr_return`."""
    sleeves, corr, meta = estimates(last_36)
    trailing = dict((n, r) for n, r, _ in sleeves)["PLTR"]
    sleeves = with_pltr_return(sleeves, pltr_return)
    names = [s[0] for s in sleeves]
    found = search(sleeves, corr, objective, reserve_min, cap, cost)
    cov = p.covariance_matrix(sleeves, corr)
    mixes = {"Benchmark 40/60": [BENCHMARK.get(n, 0.0) for n in names]}
    if found:
        mixes["Constrained min-vol"] = found["weights"]
    results = {}
    for label, w in mixes.items():
        rows, ok = mandate_checks(w, sleeves, objective, reserve_min, cap, loss_limit, cost)
        results[label] = dict(weights=w, ret=p.expected_return(w, sleeves) - cost,
                              vol=p.portfolio_volatility(w, cov), rules=rows, passes=ok)
    return dict(names=names, sleeves=sleeves, meta=meta, found=found, results=results,
                pltr_trailing_return=trailing, pltr_return_used=pltr_return)
