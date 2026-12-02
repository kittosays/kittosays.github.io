#!/usr/bin/env python3
"""Check _src/data/cards.json against the plan's rules. Run: python3 _src/validate_cards.py
Errors (exit 1): missing sources/dates, unknown taxonomy values, bad ids.
Warnings: data older than 60 days, unknowns without a reason, cards needing a schema change."""
import json, sys, datetime as dt, pathlib

ROOT = pathlib.Path(__file__).resolve().parent / "data"
tax = json.loads((ROOT / "taxonomy.json").read_text(encoding="utf-8"))
banks = json.loads((ROOT / "banks.json").read_text(encoding="utf-8"))["banks"]
data = json.loads((ROOT / "cards.json").read_text(encoding="utf-8"))
progs = json.loads((ROOT / "programmes.json").read_text(encoding="utf-8"))["programmes"]
today = dt.date.today()
errors, warnings = [], []

def date_ok(s):
    try: return dt.date.fromisoformat(s)
    except Exception: return None

if data.get("schema_version") != tax.get("schema_version"):
    errors.append("schema_version differs between cards.json and taxonomy.json")

seen = set()
REQUIRED = ["id", "bank", "name", "needs", "fees", "earn", "point_value", "forex", "catches", "verdict", "sources", "last_checked"]
for c in data["cards"]:
    cid = c.get("id", "?")
    E = lambda m: errors.append(f"{cid}: {m}")
    W = lambda m: warnings.append(f"{cid}: {m}")
    for k in REQUIRED:
        if k not in c: E(f"missing field '{k}'")
    if cid in seen: E("duplicate id")
    seen.add(cid)
    if c.get("bank") not in banks: E(f"unknown bank '{c.get('bank')}'")
    for n in c.get("needs", []):
        if n not in tax["needs"]: E(f"unknown need '{n}'")
    if c.get("partner") and c["partner"] not in tax["partners"]: E(f"unknown partner '{c['partner']}'")
    nets = c.get("networks")
    if nets is None:
        if not c.get("networks_reason"): E("networks is null without networks_reason")
        else: W("network not stated")
    else:
        for n in nets:
            if n not in tax["networks"]: E(f"unknown network '{n}'")
    for v in c.get("variants", []):
        for n in v.get("networks", []) or []:
            if n not in tax["networks"]: E(f"variant {v.get('id')}: unknown network '{n}'")
        if v.get("needs_schema"): W(f"variant {v.get('id')} needs a schema change")
    if c.get("needs_schema"): W("needs a schema change")
    if c.get("fees", {}).get("type") not in tax["fee_types"]: E("unknown fee type")
    if c.get("credit_history", {}).get("value") not in tax["credit_history"]: E("unknown credit_history value")
    if c.get("verdict", {}).get("value") not in tax["verdicts"]: E("unknown verdict")
    for e in c.get("earn", []):
        if e.get("category") not in tax["categories"]["list"]: E(f"unknown earn category '{e.get('category')}'")
        for k in ("bank_says", "plain", "example"):
            if not e.get(k): E(f"earn '{e.get('category')}' missing {k}")
    pv = c.get("point_value", {})
    if pv.get("applies") and pv.get("inr") is None and not pv.get("reason"):
        E("point value unknown without a reason")
    inc = c.get("income", {})
    if inc.get("inr_year") is None and not inc.get("reason"):
        W("income unknown without a reason")
    # sources and freshness
    srcs = c.get("sources") or []
    if not srcs: E("no sources")
    dates = []
    for s in srcs:
        if not str(s.get("url", "")).startswith("https://"): E(f"source url not https: {s.get('url')}")
        if not s.get("what"): E("source missing 'what'")
        d = date_ok(s.get("checked_on", ""))
        if not d: E(f"source missing/invalid checked_on: {s.get('url')}")
        else: dates.append(d)
    lc = date_ok(c.get("last_checked", ""))
    if not lc: E("missing/invalid last_checked")
    elif dates and lc != max(dates): E("last_checked must equal the newest source checked_on")
    elif (today - lc).days > 60: W(f"data is {(today - lc).days} days old: no Kitto pick until rechecked")
    if not isinstance(c.get("kitto_link"), bool): E("kitto_link must be true/false")
    rw = c.get("rewards") or {}
    if rw.get("programme") is None:
        if not rw.get("reason"): E("rewards.programme missing without a reason")
        else: W("rewards programme not confirmed")
    elif rw["programme"] not in progs: E(f"unknown rewards programme '{rw['programme']}'")

drafts = sum(1 for c in data["cards"] if c.get("verdict", {}).get("draft"))
flags = sum(len(c.get("conflicts", [])) for c in data["cards"])
print(f"{len(data['cards'])} cards · {drafts} draft verdicts · {flags} ⚠ conflicts · {len(errors)} errors · {len(warnings)} warnings")
for w in warnings: print("  warn:", w)
for e in errors: print("  ERROR:", e)
sys.exit(1 if errors else 0)
