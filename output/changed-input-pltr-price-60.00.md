# Changed-input run: PLTR price $60.00

AI use: built with Claude Code (Anthropic) and ChatGPT/Codex (OpenAI) assisting code and documents; the in-app AI component uses Purdue GenAI Studio. The analysis and the decision are Pierce Appleton's. Education, not investment advice.

Run date 2026-12-10. DCF valuation date 2026-10-05. PLTR price used: $60.00 (user input). Return data: 2021-10-01 to 2026-09-01 (59 monthly returns).

## 1. Corporate component: PLTR DCF (Project 1 engine)

| Case | Value per diluted share | WACC | Terminal growth |
|---|---:|---:|---:|
| low | $16.66 | 12.0% | 2.0% |
| base | $30.12 | 10.6% | 3.0% |
| high | $65.91 | 9.0% | 4.0% |

Project 1 action rule at $60.00: **do_not_initiate** (initiate below 80% of base value, do not initiate above 120%).

## 2. Hand-off: DCF value to expected return

Expected return = (value / price)^(1/5) - 1, price converging to value over 5 years.

| Case | Implied annual return |
|---|---:|
| low | -22.6% |
| base | -12.9% |
| high | 1.9% |

The optimizer uses the base case: -12.9% (PLTR trailing average was 65.5%).

## 3. Investment component: Meridian allocation with PLTR eligible

Weights order: BIL / IEF / LQD / VT / PLTR (%).

| Mix | Weights | Expected net return | Volatility | Mandate |
|---|---|---:|---:|---|
| Benchmark 40/60 | 0 / 0 / 40 / 60 / 0 | 6.3% | 12.3% | FAIL: Expected net return >= 6.5%; Reserve (BIL + IEF) >= 3%; Worst calendar year >= -15% (proposed limit) |
| Constrained min-vol | 60 / 0 / 0 / 40 / 0 | 6.6% | 6.1% | PASS |

Mandate detail for the constrained mix:

- PASS: Fully invested (sum = 100%) (100%)
- PASS: Long-only (min 0%)
- PASS: Expected net return >= 6.5% (6.61%)
- PASS: Reserve (BIL + IEF) >= 3% (60%)
- PASS: PLTR <= 5% single-stock cap (0%)
- PASS: Liquid within 5 days >= 90% (100% (PLTR 5-day capacity $3,475M))
- PASS: Worst calendar year >= -15% (proposed limit) (-6.3% in 2022)

## 4. Cross-component test: trailing return vs DCF

- PLTR return from trailing average: 65.5% -> PLTR weight 5.0%
- PLTR return from DCF hand-off: -12.9% -> PLTR weight 0.0%
- Contradiction (opposite signs and different allocation): **YES**

## 5. Shared-input contract

- PASS: Same security (PLTR Class A, USD) (USD in both)
- PASS: Per-share basis is diluted in the DCF (diluted (basic + options + RSUs + PRSUs + SARs, June 30, 2026))
- PASS: Price dates within 45 days (DCF 2026-10-05 vs return data month-end 2026-09-30 (about 5 days))
- FLAG: DCF price within 10% of last data price ($60.00 vs $187.05 (-67.9%))
