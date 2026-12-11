# Validation and AI-Use Record

**AI use:** Claude (Anthropic) assisted with code, debugging, tests and drafting the documents; the in-app AI component uses Purdue GenAI Studio. **The analysis and the decision are mine (Pierce Appleton).**

**Education, not investment advice.**

Pierce Appleton · FIN 439 Capstone · Record covers December 9 to 10, 2026 (Eastern time)

## 1. Sources and as-of boundary

| Input | Source | As of | Where in repo |
|---|---|---|---|
| PLTR financial statements | Palantir FY2025 Form 10-K and Q2 2026 Form 10-Q (SEC), reconciled in Project 1 | Balance sheet June 30, 2026 | `data/p1/historical.json` |
| DCF assumptions (cases, WACC, terminal growth) | My Project 1 model, commit `3cba87a` | Valuation date October 5, 2026 | `data/p1/assumptions.json` |
| PLTR reference price | October 5, 2026 regular close ($189.40), from Project 1 | October 5, 2026 | `data/p1/assumptions.json` |
| ETF monthly prices (BIL, IEF, LQD, VT) | Yahoo Finance chart API, adjusted close | October 2021 to September 2026; downloaded October 20, 2026 | `data/prices_etf.csv` |
| PLTR monthly prices and volume | Same Yahoo endpoint and window | Downloaded December 9, 2026 | `data/prices.csv`, `data/pltr_monthly_volume.csv` |
| AI input | Segment note of the Q2 2026 10-Q | Period ended June 30, 2026 | `data/filings/pltr_2026q2_10q_segment_note.txt` |

Every source URL, field and download date is in [data/prices-sources.json](../data/prices-sources.json). No information after October 5, 2026 enters the valuation. The price data ends September 30, 2026, five days before the valuation date.

**Data terms and second source.** Yahoo Finance data is used only inside this private, non-commercial course repository. I did not formally review the provider's terms, and I did not check the prices against a second provider. Both are open limitations (section 9).

## 2. Tests

All 15 tests in `tests/test_system.py` pass.

| Group | What is checked | Result |
|---|---|---|
| Known answers | DCF reproduces Project 1 exactly ($16.66 / $30.12 / $65.91) | Pass |
| Known answers | Project 2 engine still gives 60/0/0/40 on the four ETFs | Pass |
| Known answers | Hand-off formula matches hand calculations (value 2x price over 1 year = +100%; 121/100 over 2 years = +10%) | Pass |
| Known answers | Changing the price does not change DCF value ($189.40 vs $150) | Pass |
| Integration | The optimizer uses the DCF return for PLTR, not its trailing return | Pass |
| Integration | PLTR never exceeds the 5% cap, even at a 50% expected return | Pass |
| Integration | The trailing-vs-DCF contradiction is detected | Pass |
| Integration | A price far from the return data is flagged; a $0 price is rejected | Pass |
| AI guard | Accepts the correct numbers; rejects an invented number, swapped columns and a missing field | Pass |

**Cold run.** On December 10 at about 2:00 PM, I cloned the repository onto my Windows laptop at commit `ee69e27` (part of the submitted history), created a fresh virtual environment, installed `requirements.txt` and ran the tests: `Ran 15 tests ... OK`. I then ran the live AI extraction and the $60 changed input from that same clone.

## 3. Locked Changed-Input Record

Full record, with my prediction and diagnosis: [locked-prediction.md](locked-prediction.md).

**Timeline**

- **December 9, about 7:33 PM:** I wrote the prediction with AI closed. 
- **7:45 PM:** I committed the prediction myself (`ac0a5d0`), the first commit in the repository, before any code existed.
  - A first version of the code was pushed at 8:00 PM and removed at 8:01 PM, so that every code commit could be reviewed by me first and not blindly pushed by AI without human-review.
- **December 10, 10:07 AM onward:** code committed, one reviewed commit at a time.
- **2:24 PM:** I ran `python run_system.py --pltr-price 60` on my laptop with AI closed. The output is in `output/changed-input-pltr-price-60.00.md`.
- **2:43 PM:** I committed my result and diagnosis below the prediction, without changing the prediction.

| | Old | New |
|---|---|---|
| Input changed | PLTR price $189.40 | $60.00 |
| DCF value (base) | $30.12 | $30.12 |
| Implied annual return (base) | -30.8% | -12.9% |
| Implied annual return (high) | -19.0% | +1.9% |
| PLTR weight | 0% | 0% |
| Other weights | 60% BIL / 40% VT | 60% BIL / 40% VT |
| Action | Do not initiate | Do not initiate |

**Predicted vs actual:** all five predictions matched. Missed: the size of the move, the high case turning positive, and the exact optimizer mechanism.

**After the run:** I changed the calendar-year loss limit from -15% to -8%. This does not affect the run: the recommended mix's worst year (-6.3%) passes both limits. The $60 output file is kept exactly as run, so it still shows -15%.

## 4. Cross-component test

**Contradiction between components.** At $189.40:

| PLTR return source | PLTR return | PLTR weight |
|---|---|---|
| Trailing five-year average (investment default) | +65.5% | 5% (the cap) |
| DCF hand-off (corporate) | -30.8% | 0% |

The allocation depends entirely on which component the committee trusts. I use the DCF, because the trailing return reflects a price run-up, not cash flows.

**Shared-input contract.** Both components use the same security, currency (USD) and diluted share basis. The price dates are 5 days apart, and the prices are 1.3% apart at $189.40. At $60 the check correctly flags a 67.9% gap from the last real price.

## 5. Sensitivity

- **Margin to the objective:** the mix earns 6.61% against 6.5%. Annual costs above 0.11%, or a fall of about 0.28 points in VT's expected return, would make it miss.
- **Estimation window:** using the last 36 months instead of five years moves the mix from 60/40 to 85/15 BIL/VT, a 25-point shift above my 20-point stop rule.
- **Entry price:** under the Project 1 rule, PLTR becomes watch/defer below $36.14 and an initiate candidate below $24.09. The optimizer only adds PLTR when its expected return exceeds about 35% (a price below about $7). The two components disagree on when to buy.
- **AI-verified growth:** first-half 2026 growth (government +77.7%, commercial +102.9%), carried into 2027, raises base value from $30.12 to $37.98. The action is still do not initiate at $189.40.

## 6. AI component and its guard

`capstone/ai_guidance.py`: `build_prompt`, `call_genai`, `parse`, `guard`, `growth`, `save_record`.

- **What it does that code cannot:** the 10-Q text export lists the segment table one number per line, with no column labels. The model works out which number is which segment, period and year.
- **The guard:** all 8 fields present, every number found verbatim in the filing, six-month 2026 revenue equal to my Project 1 data, and six-month revenue at least three-month revenue. Nothing is used unless all four pass, and growth is computed by code.

**Two-system comparison (same prompt, same filing text, December 10, 2026)**

| Field (thousands of USD) | gpt-oss:120b (2:00:13 PM) | gemma4:26b-a4b (2:00:42 PM) |
|---|---|---|
| Government Q2 2026 / Q2 2025 | 990,032 / 552,983 | 990,032 / 552,983 |
| Government six months 2026 / 2025 | 1,848,442 / 1,039,946 | 1,848,442 / 1,039,946 |
| Commercial Q2 2026 / Q2 2025 | 945,432 / 450,714 | 945,432 / 450,714 |
| Commercial six months 2026 / 2025 | 1,719,605 / 847,606 | 1,719,605 / 847,606 |
| Guard result | All 4 checks pass | All 4 checks pass |

Both models returned identical numbers. gemma4 wrapped its JSON in a code block, which `parse` handled. Records: `output/ai/ai-run-20261210T190013Z.json` and `output/ai/ai-run-20261210T190042Z.json`.

**Challenged and corrected.** In the GenAI Studio web chat (gemma4:26b-a4b, December 10, about 2:10 PM), I gave the AI the eight numbers and asked for the growth rates:

> Calculate year-over-year growth for each segment for the quarter and for the six months, and total company six-month growth. Show each answer as a percentage to two decimals.

| Growth | AI answer | Correct (code) |
|---|---|---|
| Government, Q2 | 79.05% | 79.03% |
| Government, six months | 77.74% | 77.74% |
| Commercial, Q2 | 109.76% | 109.76% |
| Commercial, six months | 102.87% | 102.88% |
| Total, six months | 89.03% | 89.03% |

The AI set up every formula correctly but got two of five answers wrong: one arithmetic error and one truncation. **Disposition:** rejected. The system never uses AI arithmetic, and growth is computed in code by `ai_guidance.growth`.

## 7. Material AI uses and dispositions

| Date | Tool and model | Used for | Key prompt (mine, condensed) | Disposition |
|---|---|---|---|---|
| Dec 9 | Claude Opus 5.5 | Reviewing Projects 1 and 2 against the capstone and my Project 2 feedback | "Evaluate my project 1 and project 2 to see where I can make improvements for the capstone project" | Kept; the feedback items became capstone fixes |
| Dec 9 to 10 | Claude Opus 5.5 | Writing the integration code, tests, app and README; uploading through the GitHub web interface | "push those items through the browser and pause before each commit so I can review" | Reviewed and approved before every commit |
| Dec 10 | Claude Opus 5.5 | Rewriting the README around the capstone | "Write a new README for capstone project" | Reviewed in the editor and committed |
| Dec 10 | Claude Opus 5.5 | Drafting the decision memo and this record from my decisions and AI log history with Claude | "Create a draft of the decision memo and pause for my review" | Decisions mine (action, screening-only verdict, 5% cap, -8% limit); text reviewed before commit |
| Dec 10 | Purdue GenAI Studio, gpt-oss:120b, API | Segment revenue extraction | Prompt in `ai_guidance.PROMPT` | Accepted by the guard |
| Dec 10 | Purdue GenAI Studio, gemma4:26b-a4b, API | Same extraction, second system | Same prompt | Accepted; identical to gpt-oss:120b |
| Dec 10 | Purdue GenAI Studio, gemma4:26b-a4b, web chat | Growth arithmetic test | Section 6 | Rejected: 2 of 5 wrong |

Model identifiers are those the interfaces showed. GenAI Studio's model IDs come from the API responses saved in `output/ai/`.

**Claude output I changed or rejected**

- **AI-use wording.** Claude's first drafts named "Claude Code and ChatGPT/Codex." This was incorrectly pulled from my project 2 README. I did not use ChatGPT or Codex on the capstone, so I had every file changed to Claude only. Two Project 1 inputs (risk-free rate and equity risk premium) were checked with ChatGPT in October 2026 during Project 1; that note is preserved in the reused data file. All capstone work used Claude only.
- **Loss limit.** Claude proposed -15%. I set -8%, with my reasoning about avoiding losses during a 2008-style crises.
- **README.** I had the first README rewritten so it describes the capstone rather than the Project 2 Meridian tool.
- **Review process.** Claude pushed a first build before I had reviewed it. I had it removed and required every file to go through with my approval.
- **Claude's own errors caught during review:** two data files differed only in line endings, and the Project 1 results file came from a re-run instead of my committed version. Both were fixed before commit, using file fingerprints to confirm the uploaded files were identical to the tested ones.
- **A correction Claude made to me:** in my diagnosis I wrote "18 basis points." The move was about 18 percentage points, and I accepted the correction.

## 8. What AI did well and where it was weak

- **Did well:** both GenAI Studio models read an unlabeled, flattened table perfectly. Claude built the integration, tests and app quickly, and checked every upload against the tested files.
- **Weak:** arithmetic and rounding (two of five growth rates wrong). Claude also tended to act before I had reviewed its work, which is why I required a human-review period before every commit.

## 9. Limitations

- Prices come from one provider, with no second-source check, and the provider's terms were not formally reviewed.
- Beta in the WACC has no saved provider source (carried over from Project 1).
- ETF liquidity is assumed; PLTR liquidity is tested.
- Return and risk estimates are historical (59 monthly returns), not forecasts.
- The five-year convergence horizon in the hand-off is my judgment.
- The -8% loss limit is tested on four full calendar years only, and a 2008-style year would likely breach it. Although, this is intentional to avoid excess losses during a crisis like in 2008.
- The optimizer and the valuation rule disagree on PLTR's entry price, so the system is approved for screening only.
