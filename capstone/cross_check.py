"""Cross-component tests.

1. Contradiction test: the investment component's default input for PLTR is its
   trailing-average return; the corporate component says PLTR is priced far above
   value. Run the optimizer both ways and show whether the allocation depends on
   which component you trust.
2. Shared-input contract: both components must describe the same security on the
   same basis. Check price date, price level, currency and share basis.
"""
import csv
from datetime import date, timedelta

from capstone import allocation, handoff, valuation


def contradiction_test(dcf, years=handoff.HORIZON_YEARS, **kwargs):
    """Allocation with PLTR's trailing return vs the DCF-implied return."""
    implied = handoff.handoff(dcf, years)["expected_return"]
    trailing_run = allocation.run(pltr_return=_trailing(), **kwargs)
    dcf_run = allocation.run(pltr_return=implied, **kwargs)

    def pltr_weight(run):
        found = run["found"]
        return None if found is None else found["weights"][run["names"].index("PLTR")]

    w_trailing, w_dcf = pltr_weight(trailing_run), pltr_weight(dcf_run)
    signs_differ = (trailing_run["pltr_return_used"] > 0) != (implied > 0)
    return dict(
        trailing_return=trailing_run["pltr_return_used"], dcf_return=implied,
        weight_trailing=w_trailing, weight_dcf=w_dcf,
        contradiction=signs_differ and w_trailing != w_dcf,
        trailing_run=trailing_run, dcf_run=dcf_run,
    )


def _trailing():
    sleeves, _, _ = allocation.estimates()
    return dict((n, r) for n, r, _ in sleeves)["PLTR"]


def shared_input_contract(dcf, path=allocation.PRICES, max_days=45, max_gap=0.10):
    """Compare the DCF reference price with the last PLTR price in the return data."""
    with open(path, newline="") as f:
        rows = list(csv.reader(f))
    col = rows[0].index("PLTR")
    last_date, last_price = rows[-1][0], float(rows[-1][col])
    # Monthly bars are labeled by the month's first day; the close is the month-end close.
    y, mth = int(last_date[:4]), int(last_date[5:7])
    month_end = date(y + (mth == 12), mth % 12 + 1, 1) - timedelta(days=1)
    val_date = date.fromisoformat(dcf["valuation_date"])
    days = (val_date - month_end).days
    gap = dcf["price"] / last_price - 1
    return [
        ("Same security (PLTR Class A, USD)", dcf["currency"] == "USD", "USD in both"),
        ("Per-share basis is diluted in the DCF", "diluted" in dcf["share_basis"],
         dcf["share_basis"]),
        (f"Price dates within {max_days} days", abs(days) <= max_days,
         f"DCF {dcf['valuation_date']} vs return data month-end {month_end.isoformat()} "
         f"(about {abs(days)} days)"),
        (f"DCF price within {max_gap:.0%} of last data price", abs(gap) <= max_gap,
         f"${dcf['price']:.2f} vs ${last_price:.2f} ({gap:+.1%})"),
    ]


if __name__ == "__main__":
    d = valuation.run_dcf()
    for row in shared_input_contract(d):
        print(row)
