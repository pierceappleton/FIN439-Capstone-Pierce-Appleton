"""Generative-AI component: read the 10-Q segment note and extract segment revenue.

Why AI: the SEC text export breaks the segment table into one number per line with
no column labels next to the values, so which number is "government, six months,
2026" depends on reading the table layout. A language model does that reading; code
cannot do it reliably from this export without hand-written, filing-specific rules.

Guard (code, not AI) before anything is used:
  1. every field present and a whole number of thousands;
  2. every number appears verbatim in the filing text (no invented values);
  3. six-month 2026 values match the Project 1 reconciled balance data
     (data/p1/historical.json, independently built from the same 10-Q);
  4. six-month >= three-month for each segment and year.
Growth rates are then computed by code from the accepted numbers, never by the AI.

Access route: Purdue GenAI Studio API (OpenAI-compatible). If the API is unavailable,
the documented manual protocol is: paste the same prompt into GenAI Studio's web chat,
paste the reply into the app, and the same guard runs on it.
"""
import hashlib
import json
import os
import re
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "data" / "filings" / "pltr_2026q2_10q_segment_note.txt"
HISTORICAL = ROOT / "data" / "p1" / "historical.json"
RECORDS = ROOT / "output" / "ai"
GENAI_URL = "https://genai.rcac.purdue.edu/api/chat/completions"
DEFAULT_MODEL = "gpt-oss:120b"

FIELDS = [f"{seg}_{period}_{year}" for seg in ("government", "commercial")
          for period in ("q2", "h1") for year in ("2026", "2025")]

PROMPT = """You are reading the segment note from Palantir Technologies' Form 10-Q for the
quarter ended June 30, 2026. The table was exported as text with one value per line.
Columns, in order, are: Three Months Ended June 30, 2026; Three Months Ended June 30, 2025;
Six Months Ended June 30, 2026; Six Months Ended June 30, 2025. Values are in thousands of USD.

Extract segment revenue (not contribution, not expenses). Return ONLY a JSON object with
these integer keys (thousands of USD, no commas):
{fields}
Do not calculate anything. Copy the numbers exactly as they appear.

SEGMENT NOTE TEXT:
{text}"""


def source_text():
    return SOURCE.read_text(encoding="utf8")


def build_prompt(text=None):
    return PROMPT.format(fields=", ".join(FIELDS), text=text or source_text())


def load_env(path=ROOT / ".env"):
    """Read KEY=value lines from a local .env (never committed) into the environment."""
    if Path(path).exists():
        for line in Path(path).read_text(encoding="utf8").splitlines():
            if "=" in line and not line.lstrip().startswith("#"):
                key, value = line.split("=", 1)
                if value.strip():
                    os.environ.setdefault(key.strip(), value.strip())


def call_genai(prompt, api_key=None, model=None, timeout=120):
    """One chat-completions call to Purdue GenAI Studio. Returns (reply text, model id)."""
    import requests  # imported here so the rest of the system runs without it

    load_env()
    api_key = api_key or os.environ.get("GENAI_API_KEY")
    model = model or os.environ.get("GENAI_MODEL", DEFAULT_MODEL)
    if not api_key:
        raise RuntimeError("GENAI_API_KEY is not set (see .env.example).")
    response = requests.post(
        GENAI_URL,
        headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
        json={"model": model, "messages": [{"role": "user", "content": prompt}], "stream": False},
        timeout=timeout,
    )
    response.raise_for_status()
    body = response.json()
    if not body:  # GenAI Studio returns JSON null when rate limited
        raise RuntimeError("GenAI Studio returned null (rate limit). Wait and retry.")
    return body["choices"][0]["message"]["content"], body.get("model", model)


def parse(reply):
    """Pull the first JSON object out of the model's reply."""
    match = re.search(r"\{.*\}", reply, re.S)
    if not match:
        raise ValueError("No JSON object found in the AI reply.")
    return json.loads(match.group(0))


def guard(extracted, text=None, historical_path=HISTORICAL):
    """Run the four checks. Returns (accepted, rows of (check, passed, detail))."""
    text = text or source_text()
    rows = []
    missing = [f for f in FIELDS if f not in extracted]
    bad = [f for f in FIELDS if f in extracted
           and not (isinstance(extracted[f], int) or (isinstance(extracted[f], float)
                                                      and extracted[f].is_integer()))]
    rows.append(("All 8 fields present as whole numbers", not missing and not bad,
                 f"missing {missing}, non-integer {bad}" if missing or bad else "ok"))
    if missing or bad:
        return False, rows
    values = {f: int(extracted[f]) for f in FIELDS}
    lines = {line.strip() for line in text.splitlines()}
    not_found = [f for f, v in values.items() if f"{v:,}" not in lines]
    rows.append(("Every number appears verbatim in the 10-Q text", not not_found,
                 f"not found: {not_found}" if not_found else "ok"))
    hist = json.loads(Path(historical_path).read_text(encoding="utf8"))["interim_2026h1"]
    mism = [seg for seg in ("government", "commercial")
            if abs(values[f"{seg}_h1_2026"] / 1000 - hist[seg]) > 0.001]
    rows.append(("Six-month 2026 matches Project 1 reconciled data", not mism,
                 f"mismatch: {mism}" if mism else
                 f"government {hist['government']:,.3f}M, commercial {hist['commercial']:,.3f}M"))
    order = [f"{seg} {yr}" for seg in ("government", "commercial") for yr in ("2026", "2025")
             if values[f"{seg}_h1_{yr}"] < values[f"{seg}_q2_{yr}"]]
    rows.append(("Six-month >= three-month for each segment", not order,
                 f"violations: {order}" if order else "ok"))
    return all(ok for _, ok, _ in rows), rows


def growth(values):
    """Year-over-year six-month growth by segment, computed by code."""
    return {seg: values[f"{seg}_h1_2026"] / values[f"{seg}_h1_2025"] - 1
            for seg in ("government", "commercial")}


def save_record(prompt, reply, model, route, accepted, rows):
    """Write an auditable record of one AI interaction to output/ai/."""
    RECORDS.mkdir(parents=True, exist_ok=True)
    now = datetime.now(timezone.utc)
    record = dict(timestamp_utc=now.isoformat(), route=route, model=model,
                  prompt_sha256=hashlib.sha256(prompt.encode()).hexdigest(),
                  reply=reply, accepted=accepted,
                  checks=[dict(check=c, passed=ok, detail=d) for c, ok, d in rows])
    path = RECORDS / f"ai-run-{now.strftime('%Y%m%dT%H%M%SZ')}.json"
    path.write_text(json.dumps(record, indent=2), encoding="utf8")
    return path
