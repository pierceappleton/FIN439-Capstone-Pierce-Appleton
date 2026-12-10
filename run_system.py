"""Run the integrated system and write the visible output.

    python run_system.py                     baseline at the Project 1 reference price
    python run_system.py --pltr-price 100    same system, one changed input (PLTR price)
    python run_system.py --ai                also run the live AI extraction (needs GENAI_API_KEY)

Outputs go to output/. Education, not investment advice.
"""
import argparse
import json
from datetime import date
from pathlib import Path

from capstone import ai_guidance, allocation, cross_check, handoff, valuation

OUTPUT = Path(__file__).resolve().parent / "output"


def pct(x):
    return "n/a" if x is None else f"{x * 100:.1f}%"


def build(price=None, years=handoff.HORIZON_YEARS):
    dcf = valuation.run_dcf(price)
    hand = handoff.handoff(dcf, years)
    alloc = allocation.run(hand["expected_return"])
    contra = cross_check.contradiction_test(dcf, years)
    contract = cross_check.shared_input_contract(dcf)
    return dcf, hand, alloc, contra, contract


def report(dcf, hand, alloc, contra, contract, title):
    c = dcf["cases"]
    names = alloc["names"]
    found = alloc["found"]
    out = [f"# {title}", "",
           "AI use: built with Claude Code (Anthropic) and ChatGPT/Codex (OpenAI) assisting code and "
           "documents; the in-app AI component uses Purdue GenAI Studio. The analysis and the decision "
           "are Pierce Appleton's. Education, not investment advice.", "",
           f"Run date {date.today()}. DCF valuation date {dcf['valuation_date']}. "
           f"PLTR price used: ${dcf['price']:.2f} ({dcf['price_asof']}). "
           f"Return data: {alloc['meta']['start']} to {alloc['meta']['end']} "
           f"({alloc['meta']['returns']} monthly returns).", "",
           "## 1. Corporate component: PLTR DCF (Project 1 engine)", "",
           "| Case | Value per diluted share | WACC | Terminal growth |", "|---|---:|---:|---:|"]
    for name in ("low", "base", "high"):
        out.append(f"| {name} | ${c[name]['per_share']:.2f} | {pct(c[name]['wacc'])} | "
                   f"{pct(c[name]['terminal_growth'])} |")
    out += ["", f"Project 1 action rule at ${dcf['price']:.2f}: **{dcf['action']}** "
                f"(initiate below {dcf['policy']['initiate_fraction']:.0%} of base value, "
                f"do not initiate above {dcf['policy']['defer_ceiling_fraction']:.0%}).", "",
            "## 2. Hand-off: DCF value to expected return", "",
            f"Expected return = (value / price)^(1/{hand['horizon_years']}) - 1, "
            f"price converging to value over {hand['horizon_years']} years.", "",
            "| Case | Implied annual return |", "|---|---:|"]
    for name in ("low", "base", "high"):
        out.append(f"| {name} | {pct(hand['returns'][name])} |")
    out += ["", f"The optimizer uses the base case: {pct(hand['expected_return'])} "
                f"(PLTR trailing average was {pct(alloc['pltr_trailing_return'])}).", "",
            "## 3. Investment component: Meridian allocation with PLTR eligible", "",
            f"Weights order: {' / '.join(names)} (%).", ""]
    if found is None:
        out.append("No 5-point grid mix meets the return target, reserve and cap.")
    out += ["| Mix | Weights | Expected net return | Volatility | Mandate |", "|---|---|---:|---:|---|"]
    for label, r in alloc["results"].items():
        w = " / ".join(f"{x * 100:.0f}" for x in r["weights"])
        failed = [rule for rule, ok, _ in r["rules"] if not ok]
        out.append(f"| {label} | {w} | {pct(r['ret'])} | {pct(r['vol'])} | "
                   f"{'PASS' if r['passes'] else 'FAIL: ' + '; '.join(failed)} |")
    if "Constrained min-vol" in alloc["results"]:
        out += ["", "Mandate detail for the constrained mix:", ""]
        out += [f"- {'PASS' if ok else 'FAIL'}: {rule} ({detail})"
                for rule, ok, detail in alloc["results"]["Constrained min-vol"]["rules"]]
    out += ["", "## 4. Cross-component test: trailing return vs DCF", "",
            f"- PLTR return from trailing average: {pct(contra['trailing_return'])} -> PLTR weight "
            f"{pct(contra['weight_trailing'])}",
            f"- PLTR return from DCF hand-off: {pct(contra['dcf_return'])} -> PLTR weight "
            f"{pct(contra['weight_dcf'])}",
            f"- Contradiction (opposite signs and different allocation): "
            f"**{'YES' if contra['contradiction'] else 'no'}**", "",
            "## 5. Shared-input contract", ""]
    out += [f"- {'PASS' if ok else 'FLAG'}: {rule} ({detail})" for rule, ok, detail in contract]
    return "\n".join(out) + "\n"


def run_ai():
    prompt = ai_guidance.build_prompt()
    reply, model = ai_guidance.call_genai(prompt)
    try:
        accepted, rows = ai_guidance.guard(ai_guidance.parse(reply))
    except ValueError as error:
        accepted, rows = False, [("Reply parses as JSON", False, str(error))]
    path = ai_guidance.save_record(prompt, reply, model, "api", accepted, rows)
    print(f"AI record: {path.relative_to(OUTPUT.parent)} (accepted={accepted})")
    for check, ok, detail in rows:
        print(f"  {'PASS' if ok else 'FAIL'}: {check} ({detail})")


def main():
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--pltr-price", type=float, help="changed input: PLTR price in USD")
    parser.add_argument("--ai", action="store_true", help="run the live GenAI Studio extraction")
    args = parser.parse_args()
    OUTPUT.mkdir(exist_ok=True)
    if args.ai:
        run_ai()
        return
    parts = build(args.pltr_price)
    if args.pltr_price is None:
        name, title = "system-output", "Integrated system output (baseline)"
    else:
        name = f"changed-input-pltr-price-{args.pltr_price:.2f}"
        title = f"Changed-input run: PLTR price ${args.pltr_price:.2f}"
    text = report(*parts, title)
    (OUTPUT / f"{name}.md").write_text(text, encoding="utf8")
    dcf, hand, alloc, contra, _ = parts
    summary = dict(price=dcf["price"], dcf_per_share={k: v["per_share"] for k, v in dcf["cases"].items()},
                   action=dcf["action"], implied_returns=hand["returns"],
                   weights=dict(zip(alloc["names"], alloc["found"]["weights"])) if alloc["found"] else None,
                   contradiction=contra["contradiction"])
    (OUTPUT / f"{name}.json").write_text(json.dumps(summary, indent=2), encoding="utf8")
    print(text)


if __name__ == "__main__":
    main()
