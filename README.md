# FIN 439 Capstone: Integrated Financial Analysis System

**AI use:** Claude (Anthropic) assisted with code, debugging, tests and documents; the in-app AI component uses Purdue GenAI Studio. Full record: [docs/validation-and-ai-use.md](docs/validation-and-ai-use.md). **The analysis and the decision are mine (Pierce Appleton).**

**Education, not investment advice.**

Pierce Appleton · FIN 439 AI Finance Applications · Purdue University · Fall 2026

## What this capstone is

One working system that joins my two earlier course projects into a single decision tool:

- **Project 1 (corporate finance):** a discounted cash flow (DCF) valuation of Palantir Technologies (PLTR), built from the FY2025 10-K and Q2 2026 10-Q.
- **Project 2 (investment management):** a constrained allocation tool for the Meridian Foundation, a $100M education endowment with a CPI + 4% return objective.

In the capstone, the corporate side's answer becomes the investment side's input. The DCF value range for PLTR is turned into an expected annual return, and the allocation tool decides whether Meridian should hold any PLTR at all, under its mandate.

## The decision it supports

- **User:** the Meridian Foundation investment committee (the client from Project 2).
- **The action:** should Meridian buy PLTR as a single-stock position, and on what conditions?
- **The system call:** should the committee approve, revise, defer or reject this system for real decision use?
- **Time horizon:** 3 to 5 years for the valuation; 7 years for the endowment.

## How the pieces connect

```
 Project 1: PLTR DCF            Hand-off                         Project 2: Meridian allocation
 value per diluted share  --->  expected return =        --->   lowest-volatility mix that meets
 low / base / high              (value / price)^(1/5) - 1        return, reserve, 5% single-stock cap,
                                                                 liquidity and loss-limit rules
          ^                                                                    |
          |                                                                    v
 AI component: Purdue GenAI Studio reads the       Cross-component tests: PLTR's trailing return
 10-Q segment table; code checks every number      vs the DCF return; same price date, currency
 before it can change the DCF                      and share basis in both components
```

**The material input passed between components is PLTR's expected annual return.**

## Baseline result

At the Project 1 reference price of $189.40 (October 5, 2026 close):

| Output | Result |
|---|---|
| DCF value per diluted share (low / base / high) | $16.66 / $30.12 / $65.91 |
| Implied annual return (low / base / high) | -38.5% / -30.8% / -19.0% |
| Project 1 action rule | Do not initiate |
| Meridian mix (BIL / IEF / LQD / VT / PLTR) | 60 / 0 / 0 / 40 / 0, passes all 7 mandate checks |
| Cross-component test | Contradiction found: PLTR's +65.5% trailing return would put 5% in PLTR; the DCF gives 0% |

Full output: [output/system-output.md](output/system-output.md).

## Run it

Requires Python 3.10+ and Git. No API key is needed except for the live AI call.

**Windows (PowerShell)**
```powershell
git clone https://github.com/pierceappleton/FIN439-Capstone-Pierce-Appleton.git
cd FIN439-Capstone-Pierce-Appleton
python -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt
.\.venv\Scripts\python -m unittest discover -s tests
.\.venv\Scripts\python run_system.py
.\.venv\Scripts\python -m streamlit run app.py
```

**macOS or Linux**
```bash
git clone https://github.com/pierceappleton/FIN439-Capstone-Pierce-Appleton.git
cd FIN439-Capstone-Pierce-Appleton
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m unittest discover -s tests
.venv/bin/python run_system.py
.venv/bin/python -m streamlit run app.py
```

Then open http://localhost:8501. The tests should print `OK` (15 tests) and `run_system.py` should reproduce the baseline table above.

- **Changed input:** `python run_system.py --pltr-price 100` reruns the whole system at a new PLTR price and writes `output/changed-input-pltr-price-100.00.md`.
- **Live AI extraction:** copy `.env.example` to `.env` and add your GenAI Studio key (or set `GENAI_API_KEY` in your shell), then run `python run_system.py --ai` or use section 5 of the app. If the API is down, paste the prompt shown in the app into the GenAI Studio web chat and paste the reply into the app's manual box; the same guard runs.

## Capstone deliverables

| Deliverable | Location |
|---|---|
| Locked Changed-Input prediction (written AI closed, committed before any code) | [docs/locked-prediction.md](docs/locked-prediction.md) |
| Decision memo | `docs/decision-memo.md` |
| Validation and AI-use record | `docs/validation-and-ai-use.md` |
| Launch post draft | `docs/launch-post.md` |
| Video transcripts (3) | `docs/transcript-video-1.txt`, `-2.txt`, `-3.txt` |
| Executed output | [output/](output/) |
| AI component | `capstone/ai_guidance.py`: `build_prompt`, `call_genai`, `parse`, `guard` |

## Repository map

| Path | Role |
|---|---|
| `app.py` | Streamlit app: inputs, decision summary, both components, cross-component tests, AI component |
| `run_system.py` | Command-line run that writes the visible output to `output/` |
| `capstone/valuation.py` | Runs the Project 1 DCF live at any PLTR price |
| `capstone/handoff.py` | Converts DCF value and price into PLTR's expected annual return |
| `capstone/allocation.py` | Project 2 optimizer with PLTR added, 5% single-stock cap, liquidity test, loss limit, 40/60 benchmark |
| `capstone/cross_check.py` | Contradiction test and shared-input contract |
| `capstone/ai_guidance.py` | AI component and its guard |
| `capstone/p1_model.py`, `capstone/p1_dcf.py` | Reused Project 1 engine |
| `capstone/p2_portfolio.py`, `capstone/p2_analysis.py` | Reused Project 2 engine |
| `data/p1/` | Project 1 assumptions, reconciled 10-K/10-Q inputs, frozen Project 1 results |
| `data/prices.csv` | Monthly adjusted prices, Oct 2021 to Sep 2026: BIL, IEF, LQD, VT, PLTR |
| `data/pltr_monthly_volume.csv` | PLTR monthly shares traded (liquidity test) |
| `data/filings/pltr_2026q2_10q_segment_note.txt` | 10-Q segment note the AI reads |
| `tests/test_system.py` | 15 tests: known answers, integration, AI guard |

## What was reused from Projects 1 and 2

| Source | Commit | Reused | Changed for the capstone |
|---|---|---|---|
| [palantir-corporate-finance](https://github.com/pierceappleton/palantir-corporate-finance) (Project 1) | `3cba87a` | DCF and forecast engine, assumptions, reconciled inputs, results | Import path only; the action rule can now be rerun at any price |
| [FIN439---Project-2---Pierce-Appleton](https://github.com/pierceappleton/FIN439---Project-2---Pierce-Appleton) (Project 2) | `6fc35fa` | Portfolio engine, mandate checks, ETF price file | Import and data path only; PLTR sleeve, single-stock cap, tested PLTR liquidity, worst-calendar-year check and visible benchmark added (Project 2 feedback items) |

## Data sources and as-of dates

- **Prices:** Yahoo Finance chart API, monthly adjusted close. ETFs downloaded 2026-10-20 (Project 2); PLTR downloaded 2026-12-09, same endpoint and window. Details: [data/prices-sources.json](data/prices-sources.json).
- **DCF inputs:** Palantir FY2025 10-K and Q2 2026 10-Q (SEC), reconciled in Project 1. Valuation date 2026-10-05.
- **AI input:** the segment note of the Q2 2026 10-Q (period ended June 30, 2026).

## Known limitations

- The hand-off assumes PLTR's price converges to DCF value over 5 years. The horizon is a judgment and can be changed in the app.
- ETF and PLTR return and risk estimates are historical (59 monthly returns), not forecasts.
- The 5% single-stock cap and -8% calendar-year loss limit are my proposals for committee approval. The loss limit is tested on only 4 full calendar years (2022 to 2025); a 2008-style crisis year would likely breach it, which is what it is designed to catch.
- ETF liquidity is assumed (very deep daily markets); PLTR liquidity is tested.
- Beta in the Project 1 WACC has no saved provider source (carried over from Project 1).
- Prices come from one provider; a second-source check is pending.
