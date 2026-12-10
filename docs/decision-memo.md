# Decision Memo: PLTR for the Meridian Foundation, and Whether to Use This System

**AI use:** Claude (Anthropic) assisted with code, debugging, tests and drafting this memo; the in-app AI component uses Purdue GenAI Studio. **The analysis and the decision are mine (Pierce Appleton).**

**Education, not investment advice.**

To: Meridian Foundation Investment Committee · From: Pierce Appleton · Date: December 10, 2026
Valuation date: October 5, 2026 · Reference price: $189.40 (October 5, 2026 close) · Return data: October 2021 to September 2026

## Recommendation

1. **The action: do not initiate a position in Palantir (PLTR).** At $189.40, PLTR trades at 6.3x my base-case value of $30.12 per diluted share (range $16.66 to $65.91). Even the high case implies a -19.0% annual return over five years. Meridian should hold 0% PLTR and keep the 60% BIL / 40% VT mix, which passes every mandate check.
2. **The system: approve for screening only, not for live sizing.** It is reliable for answering "is this stock worth considering for Meridian?" It is not yet reliable for deciding how much to buy, for the reasons under "What the system cannot establish."

## Committee ask

- Approve the do-not-initiate decision on PLTR.
- Approve the system for screening single-stock ideas, with any live allocation coming back to the committee for a vote.
- Approve two mandate limits I am proposing: a **5% single-stock cap** and a **-8% calendar-year loss limit**.

## Evidence

| Item | Result |
|---|---|
| DCF value per diluted share (low / base / high) | $16.66 / $30.12 / $65.91 |
| Implied annual return at $189.40 (low / base / high) | -38.5% / -30.8% / -19.0% |
| Project 1 action rule | Do not initiate (price is above 120% of base value) |
| Recommended mix (BIL / IEF / LQD / VT / PLTR) | 60 / 0 / 0 / 40 / 0 |
| Expected net return vs 6.5% objective (CPI + 4%) | 6.61%, a margin of 0.11 points |
| Worst calendar year of the mix | -6.3% (2022), inside the -8% limit |
| Benchmark (40% LQD / 60% VT) | Fails: 6.3% expected return, no reserve, worst year beyond -8% |
| PLTR liquidity | $3,475M sellable in five days at 10% of daily volume, far above a 5% position ($5M) |

**How thin the margin is.** The mix clears the objective by only 0.11 points. Annual costs above 0.11% would push it below 6.5%, and so would a fall of about 0.28 points in VT's expected return (0.11 ÷ 40% weight).

**The -8% loss limit.** It is deliberately strict for an endowment that must keep paying out every quarter. 2022 was a bad year for both stocks and bonds, but not a crisis year, and the mix lost 6.3%. The limit is designed to trip in a 2008-style crisis: global stocks fell roughly 40% that year, which would cost this mix about 15% to 16%. The test covers only four full calendar years (2022 to 2025).

## How the two components connect

My Project 1 DCF produces a value range. The system converts it to an expected annual return, assuming price moves to value over five years: (value ÷ price)^(1/5) − 1. My Project 2 optimizer then uses that return for PLTR and picks the lowest-volatility mix that still meets the 6.5% objective, the 3% reserve and the 5% cap.

**Cross-component test: the components contradict each other.** Using PLTR's trailing five-year average return (+65.5%), the optimizer would put 5% of the fund in PLTR. Using the DCF return (-30.8%), it puts 0%. The allocation depends entirely on which input the committee trusts. I trust the DCF, because the trailing return reflects a price run-up, not cash flows.

## Locked Changed-Input Record

Before any code existed (committed December 9, 7:45 PM ET, AI closed), I predicted what would happen if PLTR's price fell from $189.40 to $60.00. All five predictions held:

- The DCF value stayed at $30.12.
- The base-case return improved from -30.8% to -12.9%, and stayed negative.
- PLTR stayed at 0% and the other holdings did not change.
- Do not initiate held, since $60 is still 2.0x base value.

What my prediction missed: the size of the move (about 18 percentage points), the high case turning positive (+1.9%), and the fact that the optimizer excludes PLTR because a negative return cannot help reach the 6.5% target at lower risk. Full record: [locked-prediction.md](locked-prediction.md).

## What the system cannot establish

- **The two components disagree on the entry price.** Under my Project 1 rule, PLTR becomes an "initiate" candidate below $24.09. But the optimizer only adds PLTR when its expected return exceeds about 35%, which means a price below about $7. A stock can pass the valuation screen and still never reach the portfolio. This is why I recommend screening only.
- **The allocation is unstable.** As in Project 2, switching the estimation window from five years to the last 36 months moves the mix from 60/40 to 85/15 BIL/VT, a 25-point shift above my 20-point stop rule.
- **Returns are historical, not forecasts.** The ETF and PLTR estimates come from 59 monthly returns.
- **The hand-off horizon is a judgment.** A five-year convergence period is my assumption; a shorter horizon makes every implied return more extreme.
- **Inputs not fully verified.** Beta in the WACC (weighted average cost of capital) has no saved provider source, prices come from one provider (Yahoo Finance) with no second-source check, and ETF liquidity is assumed rather than tested.

## Reversal triggers

- **PLTR price below $36.14** (120% of base value): move from do not initiate to watch/defer.
- **PLTR price below $24.09** (80% of base value): becomes an initiate candidate under my valuation rule, and comes back to the committee.
- **New guidance that raises base value.** The AI-verified first-half 2026 growth (government +77.7%, commercial +102.9%), carried into 2027, lifts base value only to $37.98. Guidance would need to support far higher long-run growth to justify $189.40.
- **A calendar-year loss beyond -8%** in the recommended mix: stop and review the allocation.
- **Costs above 0.11% a year, or VT's expected return falling about 0.28 points:** the mix no longer meets the objective; re-run the system.

## AI component

Purdue GenAI Studio reads the 10-Q segment table and returns segment revenue. Code checks every number against the filing and my Project 1 data before it is used, and computes growth itself. Two models (gpt-oss:120b and gemma4:26b-a4b) extracted the same numbers and passed every check. When I asked the AI to calculate the growth rates, it got two of five wrong (79.05% instead of 79.03%, and 102.87% instead of 102.88%), which is why the system never uses AI arithmetic. Full record: [validation-and-ai-use.md](validation-and-ai-use.md).
