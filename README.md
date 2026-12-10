# Integrated Financial Analysis System: PLTR valuation into the Meridian allocation

**AI use:** Claude Code (Anthropic) and ChatGPT/Codex (OpenAI) assisted with code, debugging, tests and documents; the in-app AI component uses Purdue GenAI Studio. Full record: [docs/validation-and-ai-use.md](docs/validation-and-ai-use.md). **The analysis and the decision are mine (Pierce Appleton).**

**Education, not investment advice.**

FIN 439 capstone, Purdue University, Fall 2026.

## The decision

- **Intended user:** the Meridian Foundation investment committee ($100M education endowment, 7-year horizon, CPI + 4% objective).
- **Question 1 (the action):** should Meridian buy Palantir (PLTR) as a single-stock position, and on what conditions?
- **Question 2 (the system):** should the committee approve, revise, defer or reject this system for decision use?

## How it works

```
Project 1 DCF (corporate)            hand-off                      Project 2 allocation (investment)
PLTR value per diluted share  --->  expected return =  ------->   5-point grid, lowest volatility mix
low / base / high                   (value/price)^(1/5) - 1        meeting return, reserve, 5% cap,
                                                                   liquidity and loss-limit rules
             ^                                                                  |
             |                                                                  v
   AI component: GenAI Studio reads the 10-Q segment note;        Cross-component tests: trailing
   code guards every number before it can change the DCF          return vs DCF; shared-input contract
```

The material input passed between components is **PLTR's expected annual return**, computed from the DCF value range and the price.

## Setup and run

Requires Python 3.10+ and Git. No API key is needed for anything except the live AI call.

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

Then open http://localhost:8501. Expected result: the tests print `OK` (15 tests), and `run_system.py` writes [output/system-output.md](output/system-output.md) showing DCF values of $16.66 / $30.12 / $65.91, a base implied return of -30.8%, the 60/0/0/40/0 mix (BIL/IEF/LQD/VT/PLTR) and a detected contradiction.

**Changed input:** `python run_system.py --pltr-price 100` writes `output/changed-input-pltr-price-100.00.md`.

**Live AI extraction:** copy `.env.example` to `.env`, or set `GENAI_API_KEY` (and optionally `GENAI_MODEL`) in your shell, then run `python run_system.py --ai` or use section 5 of the app. If the API is down, paste the prompt (shown in the app) into the GenAI Studio web chat and paste the reply into the app's manual box; the same guard runs.

## Repository map

| Path | Role |
|---|---|
| `app.py` | Streamlit app: inputs, decision summary, both components, cross-component tests, AI component |
| `run_system.py` | Command-line run that writes the visible output to `output/` |
| `capstone/valuation.py` | Runs the Project 1 DCF live (low/base/high) at any PLTR price |
| `capstone/handoff.py` | Converts DCF value and price into PLTR's expected annual return |
| `capstone/allocation.py` | Project 2 optimizer with PLTR added, single-stock cap, liquidity test, loss limit, benchmark |
| `capstone/cross_check.py` | Contradiction test and shared-input contract |
| `capstone/ai_guidance.py` | **AI component**: `build_prompt`, `call_genai`, `parse`, `guard`, `growth`, `save_record` |
| `capstone/p1_model.py`, `capstone/p1_dcf.py` | Reused Project 1 engine (unchanged except import path) |
| `capstone/p2_portfolio.py`, `capstone/p2_analysis.py` | Reused Project 2 engine (unchanged except import and data path) |
| `data/p1/` | Project 1 assumptions, reconciled 10-Q inputs, frozen Project 1 results |
| `data/prices.csv` | Monthly adjusted prices, Oct 2021 to Sep 2026: BIL, IEF, LQD, VT, PLTR |
| `data/pltr_monthly_volume.csv` | PLTR monthly shares traded (liquidity test) |
| `data/filings/pltr_2026q2_10q_segment_note.txt` | 10-Q segment note text the AI reads |
| `tests/test_system.py` | 15 tests: known answers, integration, cap, contradiction, contract, AI guard |
| `docs/locked-prediction.md` | My Locked Changed-Input prediction, committed before any code existed |
| `output/` | Visible executed output |

## What was reused

| Source | Commit | Reused | Capstone repair or addition |
|---|---|---|---|
| [palantir-corporate-finance](https://github.com/pierceappleton/palantir-corporate-finance) (Project 1) | `3cba87a` | `src/model.py`, `src/dcf.py`, `config/assumptions.json`, `data/processed/historical.json`, `outputs/results.json` | Import path only; price passed in so the action rule can be rerun at any price |
| [FIN439---Project-2---Pierce-Appleton](https://github.com/pierceappleton/FIN439---Project-2---Pierce-Appleton) (Project 2) | `6fc35fa` | `portfolio.py`, `analysis.py`, `data/prices.csv` | Import/data path only; PLTR sleeve, single-stock cap, tested PLTR liquidity, worst-calendar-year check and visible benchmark added in `capstone/allocation.py` (Project 2 feedback items) |

## Data sources and as-of dates

- **Prices:** Yahoo Finance chart API, monthly adjusted close. ETFs downloaded 2026-10-20 (Project 2); PLTR downloaded 2026-12-09, same endpoint and window. Details: [data/prices-sources.json](data/prices-sources.json).
- **DCF inputs:** Palantir FY2025 10-K and Q2 2026 10-Q (SEC), reconciled in Project 1. Valuation date 2026-10-05; reference price $189.40 (Oct 5, 2026 close).
- **AI input:** the segment note of the Q2 2026 10-Q (period ended June 30, 2026).

## Known limitations

- The hand-off assumes price converges to DCF value over 5 years; the horizon is a judgment and is adjustable in the app.
- ETF and PLTR return/risk estimates are historical (59 monthly returns), not forecasts; PLTR's trailing return is not used by default.
- The 5% single-stock cap and -15% calendar-year loss limit are my proposals pending CIO sign-off.
- ETF liquidity is assumed (very deep daily markets, volume not downloaded); PLTR liquidity is tested.
- Beta in the Project 1 WACC has no saved provider source (carried over from Project 1).
- Prices come from one provider; a second-source check is pending.
