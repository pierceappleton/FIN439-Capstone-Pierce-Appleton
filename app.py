"""Integrated Financial Analysis System. Run: python -m streamlit run app.py"""
import streamlit as st

from capstone import ai_guidance, allocation, cross_check, handoff, valuation

st.set_page_config(page_title="PLTR x Meridian: integrated system", layout="wide")
st.title("Integrated Financial Analysis System: PLTR valuation into the Meridian allocation")
st.caption("AI use: built with Claude (Anthropic) assisting code, tests and documents; the AI "
           "extraction below uses Purdue GenAI Studio. The analysis and the decision are Pierce "
           "Appleton's. Education, not investment advice.")

sb = st.sidebar
sb.header("Inputs")
price = sb.number_input("PLTR share price ($)", min_value=0.01, value=189.40, step=1.0)
years = sb.number_input("Convergence horizon (years)", 1, 10, handoff.HORIZON_YEARS)
objective = sb.number_input("Return objective (%)", value=allocation.OBJECTIVE * 100, step=0.1) / 100
reserve_min = sb.number_input("Reserve minimum (%)", 0.0, 100.0, allocation.RESERVE_MIN * 100) / 100
cap = sb.number_input("Single-stock cap (%)", 0.0, 100.0, allocation.SINGLE_STOCK_CAP * 100, 5.0) / 100
loss_limit = sb.number_input("Calendar-year loss limit (%)", -100.0, 0.0, allocation.LOSS_LIMIT * 100) / 100
cost = sb.number_input("Annual cost allowance (%)", 0.0, 5.0, 0.0, 0.05) / 100
sb.caption("Defaults: Project 1 reference price (Oct 5, 2026 close) and the Project 2 mandate. "
           "The 5% cap and -8% calendar-year loss limit are my proposals for committee approval.")

opts = dict(objective=objective, reserve_min=reserve_min, cap=cap, loss_limit=loss_limit, cost=cost)

try:
    dcf = valuation.run_dcf(price)
    hand = handoff.handoff(dcf, years)
    alloc = allocation.run(hand["expected_return"], **opts)
except ValueError as e:
    st.error(f"Input error: {e}")
    st.stop()

c = dcf["cases"]
found = alloc["found"]
pltr_w = None if found is None else found["weights"][alloc["names"].index("PLTR")]

st.header("Decision summary")
cols = st.columns(4)
cols[0].metric("DCF value (base)", f"${c['base']['per_share']:.2f}",
               f"range ${c['low']['per_share']:.2f} to ${c['high']['per_share']:.2f}", delta_color="off")
cols[1].metric("PLTR price", f"${price:.2f}", f"{price / c['base']['per_share']:.1f}x base value",
               delta_color="off")
cols[2].metric("Implied annual return (base)", f"{hand['expected_return']:.1%}")
cols[3].metric("PLTR weight in Meridian mix", "infeasible" if pltr_w is None else f"{pltr_w:.0%}")
st.markdown(f"**Project 1 action rule:** `{dcf['action']}`")

st.header("1. Corporate component: PLTR DCF (Project 1 engine, run live)")
st.table({"Case": ["low", "base", "high"],
          "Value per diluted share": [f"${c[k]['per_share']:.2f}" for k in ("low", "base", "high")],
          "WACC": [f"{c[k]['wacc']:.2%}" for k in ("low", "base", "high")],
          "Terminal growth": [f"{c[k]['terminal_growth']:.1%}" for k in ("low", "base", "high")]})
st.caption(f"Valuation date {dcf['valuation_date']}. Share basis: {dcf['share_basis']}. "
           "Price does not enter the cash-flow forecast; it sets the action thresholds.")

st.header("2. Hand-off: value to expected return")
st.write(f"Expected return = (value / price)^(1/{years}) - 1. Price is assumed to converge to "
         f"DCF value over {years} years; no dividend.")
st.table({"Case": ["low", "base", "high"],
          "Implied annual return": [f"{hand['returns'][k]:.1%}" for k in ("low", "base", "high")]})

st.header("3. Investment component: Meridian allocation with PLTR eligible")
st.write(f"Return data {alloc['meta']['start']} to {alloc['meta']['end']} "
         f"({alloc['meta']['returns']} monthly returns). Historical estimates for the ETFs; "
         "PLTR uses the DCF-implied return.")
if found is None:
    st.warning("No 5-point grid mix meets the return target, reserve and cap.")
for col, (label, r) in zip(st.columns(len(alloc["results"])), alloc["results"].items()):
    col.subheader(label)
    col.table({"Asset": alloc["names"], "Weight (%)": [f"{w * 100:.0f}" for w in r["weights"]]})
    col.metric("Expected net return", f"{r['ret']:.2%}")
    col.metric("Volatility", f"{r['vol']:.2%}")
    col.markdown("**Mandate: " + ("PASS" if r["passes"] else "FAIL") + "**")
    for rule, ok, detail in r["rules"]:
        col.write(("✅ " if ok else "❌ ") + f"{rule}: {detail}")

st.header("4. Cross-component tests")
contra = cross_check.contradiction_test(dcf, years, **opts)
st.subheader("Contradiction: trailing return vs DCF")
st.table({"PLTR return source": ["Trailing average (investment default)", "DCF hand-off (corporate)"],
          "PLTR return": [f"{contra['trailing_return']:.1%}", f"{contra['dcf_return']:.1%}"],
          "PLTR weight": ["infeasible" if w is None else f"{w:.0%}"
                          for w in (contra["weight_trailing"], contra["weight_dcf"])]})
st.markdown("**Contradiction found:** " + ("YES. The allocation depends on which component you trust."
                                          if contra["contradiction"] else "no"))
st.subheader("Shared-input contract")
for rule, ok, detail in cross_check.shared_input_contract(dcf):
    st.write(("✅ " if ok else "⚠️ ") + f"{rule}: {detail}")

st.header("5. AI component: segment revenue from the 10-Q (Purdue GenAI Studio)")
st.write("The AI reads the 10-Q segment note (exported one number per line) and returns segment "
         "revenue as JSON. Code then checks every number against the filing and Project 1's "
         "reconciled data before anything is used. Growth is computed by code, not the AI.")
prompt = ai_guidance.build_prompt()
with st.expander("Prompt sent to the model"):
    st.code(prompt[:3000] + ("\n..." if len(prompt) > 3000 else ""))

reply, route, model = None, None, None
left, right = st.columns(2)
if left.button("Run live extraction (needs GENAI_API_KEY)"):
    try:
        reply, model = ai_guidance.call_genai(prompt)
        route = "api"
    except Exception as e:  # network, auth or rate limit: fall back to the manual protocol
        left.error(f"API call failed: {e}. Use the manual protocol on the right.")
pasted = right.text_area("Manual protocol: paste the reply from the GenAI Studio web chat")
if right.button("Check pasted reply") and pasted.strip():
    reply, route, model = pasted, "manual (GenAI Studio web chat)", "as shown in the web chat"

if reply:
    st.text_area("AI reply", reply, height=150)
    try:
        extracted = ai_guidance.parse(reply)
        accepted, rows = ai_guidance.guard(extracted)
    except ValueError as e:
        extracted, accepted, rows = None, False, [("Reply parses as JSON", False, str(e))]
    for check, ok, detail in rows:
        st.write(("✅ " if ok else "❌ ") + f"{check}: {detail}")
    path = ai_guidance.save_record(prompt, reply, model, route, accepted, rows)
    st.caption(f"Saved record: {path.name}")
    if accepted:
        g = ai_guidance.growth({k: int(v) for k, v in extracted.items() if k in ai_guidance.FIELDS})
        base_cfg = valuation.load_inputs()[1]["cases"]["base"]
        st.success(f"Accepted. Six-month YoY growth: government {g['government']:.1%}, "
                   f"commercial {g['commercial']:.1%}. Base case assumes 2027 growth of "
                   f"{base_cfg['government_growth'][1]:.0%} and {base_cfg['commercial_growth'][1]:.0%}.")
        scen = valuation.run_dcf(price, growth_2027=(g["commercial"], g["government"]))
        scen_ret = handoff.handoff(scen, years)["expected_return"]
        scen_alloc = allocation.run(scen_ret, **opts)
        sw = None if scen_alloc["found"] is None else scen_alloc["found"]["weights"][alloc["names"].index("PLTR")]
        st.write(f"Momentum scenario (reported growth carried into 2027, everything else base): "
                 f"value ${scen['cases']['base']['per_share']:.2f}, implied return {scen_ret:.1%}, "
                 f"PLTR weight {'infeasible' if sw is None else f'{sw:.0%}'}, action `{scen['action']}`.")
    else:
        st.error("Rejected by the guard. Nothing from this reply is used.")
