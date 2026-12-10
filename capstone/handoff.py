"""The material input that crosses between the two components.

The corporate component produces a value range per diluted share. The investment
component needs an annual expected return. The hand-off assumes the price converges
to DCF value over a holding horizon (default 5 years, the long end of Project 1's
3-5 year horizon) and annualizes the gap:

    expected return = (DCF value / price) ** (1 / horizon) - 1

No dividend is added (PLTR pays none). Decimal units.
"""
HORIZON_YEARS = 5


def implied_return(value, price, years=HORIZON_YEARS):
    """Annualized return if price converges to value over `years`."""
    if not (value > 0 and price > 0 and years > 0):
        raise ValueError("Value, price and horizon must be positive.")
    return (value / price) ** (1 / years) - 1


def handoff(dcf, years=HORIZON_YEARS):
    """Return the low/base/high implied returns for the DCF result at its price."""
    price = dcf["price"]
    returns = {name: implied_return(case["per_share"], price, years)
               for name, case in dcf["cases"].items()}
    return dict(price=price, horizon_years=years, returns=returns,
                expected_return=returns["base"])  # the base case is what the optimizer uses
