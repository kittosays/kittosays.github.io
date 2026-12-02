"""Card pages: /cards/ index and /cards/<id>/ product pages, built from _src/data/*.json.
Called by build.py. Fixed page order (website plan): Who it's for · Take it if / Skip it if · What spends it rewards ·
₹ maths · The catch · Kitto's verdict · Versions · Sources with dates.
Draft verdicts show as "Not reviewed yet" unless KITTO_PREVIEW=1 (then they show, labelled Draft)."""
import json, os, datetime, html
import card_maths as M

SRC = os.path.dirname(os.path.abspath(__file__))
D = os.path.join(SRC, "data")
TAX = json.load(open(os.path.join(D, "taxonomy.json"), encoding="utf-8"))
BANKS = json.load(open(os.path.join(D, "banks.json"), encoding="utf-8"))["banks"]
PROGS = json.load(open(os.path.join(D, "programmes.json"), encoding="utf-8"))["programmes"]
CARDS = json.load(open(os.path.join(D, "cards.json"), encoding="utf-8"))["cards"]
BY_ID = {c["id"]: c for c in CARDS}
PREVIEW = os.environ.get("KITTO_PREVIEW") == "1"
CATS = TAX["categories"]["list"]
e = html.escape

CSS = """
.pp{max-width:780px;margin:0 auto;padding:20px 16px 110px}
.ph{background:var(--surface);border:1px solid var(--line);border-radius:28px;padding:22px 20px;box-shadow:var(--shadow);margin-top:10px}
.ph-top{display:flex;justify-content:space-between;gap:14px;align-items:flex-start}
.pp h1{font-size:clamp(26px,6vw,40px);font-weight:800;line-height:1.05}
.pp .sub{color:var(--mute);margin-top:6px;font-size:14px}
.vstamp{flex:none;transform:rotate(4deg);border:2.5px solid currentColor;border-radius:12px;padding:7px 11px;font:800 15px/1 'Bricolage Grotesque',sans-serif;letter-spacing:.04em;text-transform:uppercase;display:inline-flex;align-items:center;gap:5px;white-space:nowrap}
.vstamp.worth_it{color:#6A50D8;background:#F1ECFF}.vstamp.skip_it{color:#17151C;background:#E8E4EE}.vstamp.claws_out{color:#B23A22;background:#FFE2DC}
.vstamp.not_reviewed{color:var(--mute);border-style:dashed;font-size:12px;transform:none}
[data-theme=dark] .vstamp.worth_it{color:#C4B2FF;background:#26213A}[data-theme=dark] .vstamp.skip_it{color:#F3F0F7;background:#2C2934}[data-theme=dark] .vstamp.claws_out{color:#FF9A88;background:#3A221E}
.vstamp .dr{font:700 9px Inter,sans-serif;letter-spacing:.08em;opacity:.8;border-left:1.5px solid currentColor;padding-left:6px;margin-left:2px}
.vline{font:600 18px/1.4 Inter,sans-serif;margin-top:14px}
.for{margin-top:8px;color:var(--mute);font-size:15px}.for b{color:var(--ink)}
.worth{margin-top:18px;background:var(--soft);border-radius:22px;padding:18px}
.wh{display:flex;align-items:center;justify-content:space-between;gap:8px;flex-wrap:wrap;font-size:14px;font-weight:600;color:var(--mute)}
.seg{display:inline-flex;background:var(--surface);border:1px solid var(--line);border-radius:12px;padding:3px}
.seg button{all:unset;cursor:pointer;font:700 14px Inter,sans-serif;padding:7px 12px;border-radius:9px;color:var(--mute)}
.seg button[aria-pressed=true]{background:var(--ink);color:var(--bg)}
.big{font:800 clamp(30px,8vw,44px)/1.05 'Bricolage Grotesque',sans-serif;margin-top:14px;letter-spacing:-.02em}
.big small{font:600 16px Inter,sans-serif;color:var(--mute);letter-spacing:0}
.big .neg{color:var(--bad)}
.feenote{font-size:13px;color:var(--mute);margin-top:4px;min-height:1.2em}
.range{position:relative;height:10px;border-radius:99px;background:var(--surface);margin:22px 6px 8px}
.range .fill{position:absolute;top:0;bottom:0;border-radius:99px;background:linear-gradient(90deg,var(--lilac),var(--accent));transition:left .35s,width .35s}
.range .dot{position:absolute;top:50%;width:22px;height:22px;margin:-11px 0 0 -11px;border-radius:50%;background:var(--ink);border:4px solid var(--soft);transition:left .35s}
.range .zero{position:absolute;top:-5px;bottom:-5px;width:2px;background:var(--mute);opacity:.5}
.rl{display:grid;grid-template-columns:repeat(3,1fr);gap:8px;margin-top:10px}
.rl div{font-size:12px;color:var(--mute);line-height:1.3}.rl div:nth-child(2){text-align:center}.rl div:last-child{text-align:right}
.rl b{display:block;font:700 16px Inter,sans-serif;color:var(--ink);font-variant-numeric:tabular-nums}
.how{margin-top:12px;font-size:14px}.how summary{font-size:14px;color:var(--accent);padding:4px 0}
.how ul{padding-left:18px;margin-top:6px;color:var(--mute)}.how li{margin:5px 0}
.unknown{margin-top:18px;background:var(--soft);border-radius:22px;padding:18px;font-size:15px}
.unknown b{display:block;font:800 22px 'Bricolage Grotesque',sans-serif;margin-bottom:6px}
.chips{display:grid;grid-template-columns:1fr 1fr;gap:8px;margin-top:16px}
.chips::-webkit-scrollbar{display:none}
.chip{display:flex;min-width:0;align-items:center;gap:8px;border:1px solid var(--line);border-radius:14px;padding:8px 12px;background:var(--bg)}
.chip .ci2{color:var(--accent);display:grid}
.chip span{font-size:11px;color:var(--mute);font-weight:600;display:block;line-height:1.2}
.chip b{font-size:14px;display:block;line-height:1.25}
.chip.no b{color:var(--mute);font-weight:600}
.sec{margin-top:30px}
.sec h2{font-size:22px;font-weight:800;margin-bottom:12px}
.ts{display:grid;grid-template-columns:1fr 1fr;gap:10px}
.ts>div{border-radius:20px;padding:16px}
.ts .take{background:var(--soft)}.ts .skip{background:var(--surface);border:1px solid var(--line)}
.ts h3{font:700 13px Inter,sans-serif;letter-spacing:.08em;text-transform:uppercase;display:flex;align-items:center;gap:6px;margin-bottom:8px}
.ts .take h3{color:var(--good)}.ts .skip h3{color:var(--mute)}
.ts ul{list-style:none}.ts li{margin:8px 0;font-weight:600;line-height:1.35}
.bars{display:flex;flex-direction:column;gap:10px}
.bar{background:var(--surface);border:1px solid var(--line);border-radius:18px;padding:14px 16px}
.bar .bt{display:flex;justify-content:space-between;align-items:baseline;gap:10px}
.bar .bt b{font-size:16px;line-height:1.3}
.bar .bt em{font:800 22px 'Bricolage Grotesque',sans-serif;font-style:normal;color:var(--accent);white-space:nowrap}
.bar .bt em.unk{font:600 13px Inter,sans-serif;color:var(--mute)}
.bar .tr{height:8px;border-radius:99px;background:var(--soft);margin:10px 0 8px;overflow:hidden}
.bar .tr i{display:block;height:100%;border-radius:99px;background:var(--accent)}
.bar .meta2{display:flex;gap:6px;flex-wrap:wrap}
.bar .meta2 span{font-size:12px;font-weight:600;border-radius:999px;padding:3px 9px;background:var(--soft)}
.bar .meta2 span.capc{background:#FFF1D6;color:#8A5A00}
[data-theme=dark] .bar .meta2 span.capc{background:#3A3020;color:#F2C46B}
.bar .ex{font-size:14px;color:var(--mute);margin-top:8px}
.bar details{margin-top:6px}.bar summary{font-size:13px;padding:2px 0}
.bar .bsq{font-size:13px;color:var(--mute);margin-top:4px;font-style:italic}
.catches{list-style:none;display:flex;flex-direction:column;gap:8px}
.catches li{display:flex;gap:10px;align-items:flex-start;background:var(--surface);border:1px solid var(--line);border-radius:16px;padding:12px 14px;font-size:15px}
.catches li .ic{color:var(--bad);margin-top:2px}
.catches li.cf{border-color:#E9B949;background:color-mix(in srgb,#E9B949 10%,var(--surface))}.catches li.cf .ic{color:#B7791F}
.more-c summary{font-size:14px;color:var(--accent);margin-top:4px}.more-c .catches{margin-top:8px}
.acc{margin-top:28px;border-top:1px solid var(--line)}
.acc details{border-bottom:1px solid var(--line);margin:0}
.acc summary{display:flex;justify-content:space-between;align-items:center;font:700 16px Inter,sans-serif;color:var(--ink);padding:16px 2px}
.acc summary:after{content:"+";font-size:22px;color:var(--accent);font-weight:400}.acc details[open] summary:after{content:"−"}
.acc .body{padding:0 2px 16px;font-size:15px}
.kv{display:grid;grid-template-columns:140px 1fr;gap:8px 14px}.kv dt{color:var(--mute);font-size:14px}.kv dd{font-weight:600}
.kv dd small{display:block;font-weight:400;color:var(--mute);font-size:13px}
.srcs{list-style:none;display:flex;flex-direction:column;gap:8px;font-size:14px}
.srcs li{overflow-wrap:anywhere}.srcs a{color:var(--accent);font-weight:600}.srcs .d{color:var(--mute)}
.fresh{display:inline-flex;align-items:center;gap:6px;font:600 12px Inter,sans-serif;color:var(--mute);margin-top:12px}
.fresh i{width:8px;height:8px;border-radius:50%;background:#2E9E5B}.fresh.amber i{background:#D99A1E}.fresh.old i{background:var(--bad)}
.dock{position:fixed;left:0;right:0;bottom:0;z-index:15;background:color-mix(in srgb,var(--bg) 92%,transparent);backdrop-filter:blur(10px);border-top:1px solid var(--line)}
.dock .wrap{max-width:780px;display:flex;gap:10px;align-items:center;padding:10px 16px}
.dock .open{flex:1;justify-content:center}
.dock .dv{font-size:13px;color:var(--mute);flex:1;display:none}
.v-draft{outline:1.5px dashed currentColor;outline-offset:2px}
.ci{display:grid;grid-template-columns:repeat(2,1fr);gap:12px}
.cc{background:var(--surface);border:1px solid var(--line);border-radius:18px;padding:16px;text-decoration:none;display:flex;flex-direction:column;gap:8px;box-shadow:var(--shadow)}
.cc:hover{border-color:var(--accent)}
.cc .ctop h3{font-size:19px}
.cc .facts{display:flex;gap:6px;flex-wrap:wrap}
.cc .facts span{font-size:12px;font-weight:600;background:var(--soft);border-radius:999px;padding:3px 9px}
.cc .yv{font-size:14px;color:var(--mute)}.cc .yv b{color:var(--ink)}
.csearch{margin-top:18px;max-width:560px}
.ccount{font-size:13px;color:var(--mute);margin:4px 0 10px;min-height:1em}
.cempty{text-align:center;color:var(--mute);padding:30px 10px}
.cfilt{display:flex;gap:8px;flex-wrap:wrap;margin:18px 0 6px}
.cfilt button{all:unset;cursor:pointer;font:600 14px Inter,sans-serif;border:1.5px solid var(--line);background:var(--surface);border-radius:999px;padding:7px 14px}
.cfilt button.on{border-color:var(--ink);background:var(--soft)}
.prose .cc{margin:24px 0;font-size:16px;line-height:1.5}
@media (min-width:700px){.ph{padding:30px}.dock .dv{display:block}.dock .open{flex:none}.chips{grid-template-columns:repeat(3,1fr)}}
@media (max-width:900px){.ci{grid-template-columns:1fr}}
@media (max-width:560px){.cfilt{flex-wrap:nowrap;overflow-x:auto;margin-left:-20px;margin-right:-20px;padding:0 20px 4px;scrollbar-width:none}.cfilt::-webkit-scrollbar{display:none}.cfilt button{flex:none}.ph-top{flex-direction:column-reverse;gap:12px}.vstamp{transform:rotate(-2deg)}.ts{grid-template-columns:1fr}.kv{grid-template-columns:1fr;gap:2px}.kv dd{margin-bottom:8px}.vstamp{font-size:13px;padding:6px 9px}}
"""

VMAP = {"worth_it": ("worth", "check", "Worth it"), "skip_it": ("skip", "x", "Skip it"),
        "claws_out": ("claws", "warn", "Claws out"), "not_reviewed": ("none", None, "Not reviewed yet")}


def inr(n):
    """₹ with Indian digit grouping."""
    neg, n = n < 0, abs(int(round(n)))
    s = str(n)
    if len(s) > 3:
        head, tail = s[:-3], s[-3:]
        parts = []
        while len(head) > 2:
            parts.insert(0, head[-2:]); head = head[:-2]
        if head: parts.insert(0, head)
        s = ",".join(parts) + "," + tail
    return ("−" if neg else "") + "₹" + s


def freshness(card, today):
    d = datetime.date.fromisoformat(card["last_checked"])
    age = (today - d).days
    return age, ("" if age <= 30 else "amber" if age <= 60 else "old")


def shown_verdict(card, today):
    """(value, line, is_draft). Drafts and stale data never show a verdict on the live site."""
    v = card["verdict"]
    age, _ = freshness(card, today)
    if age > 60:
        return "not_reviewed", "Being rechecked: the figures are over 60 days old.", False
    if v.get("draft") and not PREVIEW:
        return "not_reviewed", "Kitto hasn't finished reviewing this card. The facts below are checked; the verdict comes next.", False
    return v["value"], v["line"], bool(v.get("draft"))


def pill(card, today, icon):
    val, _, draft = shown_verdict(card, today)
    cls, ic, label = VMAP[val]
    inner = (icon(ic, 14) if ic else "") + e(label)
    return f'<span class="v v-{cls}{" v-draft" if draft else ""}" title="{"Draft verdict" if draft else ""}">{inner}</span>'


def eff_rate(card, rule):
    r = M.rate_inr(card, rule)
    if r is None:
        return None
    p = r * 100
    return f"{p:.2f}".rstrip("0").rstrip(".") + "%"


def cap_text(card, rule):
    cap = (rule.get("rate") or {}).get("cap")
    if not cap:
        return ""
    if "times_base" in cap:
        return "Capped at " + ("your base cashback" if cap["times_base"] == 1 else f"{cap['times_base']}× your base cashback") + " that month"
    amt = inr(cap["inr"]) if "inr" in cap else f"{cap['points']:,} points"
    return f"Capped at {amt} a {cap.get('per', 'month')}"


def networks(card):
    n = card.get("networks")
    names = {"rupay": "RuPay", "visa": "Visa", "mastercard": "Mastercard", "amex": "Amex", "diners": "Diners Club"}
    return " / ".join(names[x] for x in n) if n else "Network not stated"


def fee_line(card):
    f = card["fees"]
    if f["type"] == "lifetime_free":
        return "Free", f["annual"]["bank_says"]
    return f["annual"]["bank_says"], f["waiver"]["bank_says"]


def upi_line(card):
    u = card.get("upi_linked")
    if u is True:
        return "Yes", card.get("upi_basis", "")
    if u is False:
        return "No", card.get("upi_reason", "")
    rup = [v for v in card.get("variants", []) if v.get("upi_linked")]
    if rup:
        return "On the RuPay version", rup[0].get("bank_says", "")
    return "Not stated", ""


def maths_rows(card):
    return M.card_maths(card, TAX)


def typical_value(card, spend=30000):
    for r in maths_rows(card):
        if r["spend"] == spend:
            return r["typical"]


SVG = {
 "fee": '<path d="M3 7a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2v10a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/><path d="M3 10h18"/>',
 "globe": '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c2.5 2.7 3.8 5.7 3.8 9s-1.3 6.3-3.8 9c-2.5-2.7-3.8-5.7-3.8-9S9.5 5.7 12 3z"/>',
 "sofa": '<path d="M4 11V8a3 3 0 0 1 3-3h10a3 3 0 0 1 3 3v3"/><path d="M2 13a2 2 0 0 1 4 0v2h12v-2a2 2 0 0 1 4 0v5H2z"/><path d="M5 18v2M19 18v2"/>',
 "upi": '<rect x="6" y="2.5" width="12" height="19" rx="2.5"/><path d="M10 6h4M12 18.5h.01"/>',
 "user": '<circle cx="12" cy="8" r="4"/><path d="M4 21c1.5-4 4.5-6 8-6s6.5 2 8 6"/>',
 "chart": '<path d="M4 20V10M10 20V4M16 20v-7M22 20H2"/>',
 "lock": '<rect x="4" y="10" width="16" height="11" rx="2"/><path d="M8 10V7a4 4 0 0 1 8 0v3"/>',
}
def sv(n, s=18):
    return f'<svg width="{s}" height="{s}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{SVG[n]}</svg>'


def short_fee(card):
    f = card["fees"]
    an = f["annual"].get("inr")
    gst = f["annual"].get("gst_extra") or "GST" in (f["annual"].get("bank_says") or "")
    if f["type"] == "lifetime_free":
        return "Free for life"
    if not an:
        return "No annual fee"
    s = f"{inr(an)}{' + GST' if gst else ''} a year"
    w = f["waiver"].get("spend_inr_year")
    return s + (f", free at {inr(w).replace(',000', 'k') if w < 100000 else ('₹' + format(w / 100000, 'g') + 'L')} spend" if w else "")


def chips(card):
    upi, _ = upi_line(card)
    ch = card["credit_history"]["value"]
    fx = card["forex"].get("pct")
    inc = card["income"].get("inr_year")
    items = [
        ("fee", "Annual fee", short_fee(card), False),
        ("globe", "Abroad", "Not stated" if fx is None else ("0% forex" if fx == 0 else f"{fx:g}% forex fee"), fx is None),
        ("sofa", "Lounge", "Yes" if card["lounge"]["any"] else "No", not card["lounge"]["any"]),
        ("upi", "UPI", upi, upi in ("No", "Not stated")),
        ("user", "Credit score", {"none": "Not needed", "new": "New is fine", "established": "Needed", "not_stated": "Bank doesn't say"}[ch], ch == "not_stated"),
        ("chart", "Income", "Not stated" if not inc else ("₹" + format(inc / 100000, 'g') + "L a year"), not inc),
    ]
    if card.get("secured_by_fd"):
        items.insert(1, ("lock", "Needs", "A fixed deposit", False))
    return '<div class="chips">' + "".join(f'<div class="chip{" no" if no else ""}"><span class="ci2">{sv(i)}</span><div><span>{k}</span><b>{e(v)}</b></div></div>' for i, k, v, no in items) + "</div>"


def how_list(card):
    rows = maths_rows(card)
    unv = M.unvalued(card)
    mix = TAX["maths"]["typical_mix_pct"]
    mid = next(r for r in rows if r["spend"] == 30000)
    mixtxt = ", ".join(f'{CATS[k]["label"]} {v}%' for k, v in mix.items())
    li = [f"<b>Typical</b> splits your spend the same way for every card: {e(mixtxt)}.",
          "<b>Low end:</b> the same split, but nothing lands in a bonus category.",
          "<b>High end:</b> your spend placed where this card pays most, up to its caps" + (f" (at ₹30,000: {e(', '.join(f'{k} {inr(v)}' for k, v in mid['best_alloc'].items()))})" if mid["best_alloc"] else "") + "."]
    if mid["typical_zero"]:
        li.append("Earns nothing here in Typical: " + e(", ".join(mid["typical_zero"])) + " (no reward stated, or excluded).")
    skipped = [r for r in card["earn"] if r.get("where") and r.get("counts_in_typical_mix") is False]
    if skipped:
        li.append("Bonuses at named places count only in the high end: " + e("; ".join(r["plain"] for r in skipped)) + ".")
    if unv:
        li.append("Counted as zero, because the bank doesn't state a ₹ value: " + e("; ".join(u["plain"] for u in unv)) + ".")
    if any("cap" in (r.get("rate") or {}) for r in card["earn"]):
        li.append("Caps applied. Bonuses with the same cap and period are treated as one shared cap (the cautious reading).")
    if card.get("welcome"):
        li.append(f"Welcome benefit not counted: {e(card['welcome'])}.")
    li.append("After the annual fee, plus GST where the bank says so. Assumes you pay the full bill every month.")
    return "<ul>" + "".join(f"<li>{x}</li>" for x in li) + "</ul>"


def worth_block(card):
    rows = maths_rows(card)
    if all(r["typical"] is None for r in rows):
        why = (card["point_value"].get("reason") or "The bank doesn't state what the rewards are worth in rupees.").rstrip(".") + "."
        return f'<div class="unknown"><b>₹ value: not stated</b>{e(why)} Kitto only does maths with figures the bank states, so there\'s no yearly number for this card.</div>'
    data = [{"s": r["spend"], "f": r["floor"], "t": r["typical"], "b": r["best"],
             "n": ("Fee waived at this spend" if r["fee_waived"] else f"After the {inr(r['fee'])} yearly fee" if r["fee"] else "No fee to pay")} for r in rows]
    for d in data:
        for k in "fbt":
            d[k + "s"] = None if d[k] is None else inr(d[k])
    d0 = next(d for d in data if d["s"] == 30000)
    seg = "".join(f'<button type="button" data-i="{i}" aria-pressed="{"true" if r["spend"] == 30000 else "false"}">{inr(r["spend"]).replace(",000", "k")}</button>' for i, r in enumerate(rows))
    return f'''<div class="worth" data-m='{e(json.dumps(data, ensure_ascii=False))}'>
<div class="wh">Your monthly card spend <span class="seg" role="group" aria-label="Monthly spend">{seg}</span></div>
<div class="big"><small>you get back about</small><br><span class="bt-v">{d0["ts"] or "Not stated"}</span> <small>a year</small></div>
<p class="feenote">{e(d0["n"])}</p>
<div class="range" aria-hidden="true"><span class="zero"></span><span class="fill"></span><span class="dot"></span></div>
<div class="rl"><div><b class="v-f">{d0["fs"] or "–"}</b>Low end: no bonus spends</div><div><b class="v-t">{d0["ts"] or "–"}</b>Typical spender</div><div><b class="v-b">{d0["bs"] or "–"}</b>High end: max the bonuses</div></div>
<details class="how"><summary>How Kitto worked this out</summary>{how_list(card)}</details></div>'''


WORTH_JS = """<script>document.querySelectorAll('.worth').forEach(w=>{const M=JSON.parse(w.dataset.m),bs=w.querySelectorAll('.seg button');
function show(i){const m=M[i];bs.forEach((b,j)=>b.setAttribute('aria-pressed',j==i));
const v=m.t;w.querySelector('.bt-v').innerHTML=v==null?'Not stated':(v<0?'<span class=neg>'+m.ts+'</span>':m.ts);
w.querySelector('.feenote').textContent=m.n;w.querySelector('.v-f').textContent=m.fs??'–';w.querySelector('.v-t').textContent=m.ts??'–';w.querySelector('.v-b').textContent=m.bs??'–';
const lo=Math.min(0,m.f??0),hi=Math.max(m.b??0,lo+1),p=x=>((x-lo)/(hi-lo)*100)+'%';
const f=w.querySelector('.fill');f.style.left=p(m.f??lo);f.style.width='calc('+p(m.b??hi)+' - '+p(m.f??lo)+')';w.querySelector('.dot').style.left=p(v??lo);w.querySelector('.zero').style.left=p(0);w.querySelector('.zero').style.display=lo<0?'':'none'}
bs.forEach((b,i)=>b.addEventListener('click',()=>show(i)));show([...bs].findIndex(b=>b.getAttribute('aria-pressed')=='true'))})</script>"""


def bars(card):
    out = ""
    for r in card["earn"]:
        p = eff_rate(card, r)
        rv = M.rate_inr(card, r)
        w = 0 if rv is None else min(100, rv * 100 / 10 * 100)
        tags = []
        rt = r.get("rate") or {}
        if p and "points" in rt:
            tags.append(f"{rt['points']} pts per {inr(rt['per_inr'])}")
        if rt.get("paid_as"):
            tags.append("as " + rt["paid_as"])
        capl = cap_text(card, r)
        meta = "".join(f"<span>{e(t)}</span>" for t in tags) + (f'<span class="capc">{e(capl)}</span>' if capl else "")
        em = f"<em>{p}</em>" if p else '<em class="unk">₹ value not stated</em>'
        out += f'''<div class="bar"><div class="bt"><b>{e(r["plain"])}</b>{em}</div><div class="tr"><i style="width:{w:.0f}%"></i></div>
<div class="meta2">{meta}</div><p class="ex">{e(r["example"])}</p><details><summary>The bank's exact words</summary><p class="bsq">“{e(r["bank_says"])}”</p></details></div>'''
    note = ""
    if card.get("excluded") and not card["excluded"].lower().startswith("not stated"):
        note = f'<p class="note" style="font-size:14px;color:var(--mute);margin-top:10px"><b>No rewards on:</b> {e(card["excluded"])}</p>'
    return f'<div class="bars">{out}</div>{note}'


def catch_block(card, icon):
    w = icon("warn", 18)
    items = [f'<li class="cf">{w}<span><b>⚠ {e(c["what"])}:</b> {e(c["bank_says"])}</span></li>' for c in card.get("conflicts", [])]
    items += [f'<li>{w}<span>{e(c)}</span></li>' for c in card["catches"]]
    if card.get("inactivity_fee"):
        items.append(f'<li>{w}<span>{e(card["inactivity_fee"]["bank_says"])}</span></li>')
    top, rest = items[:3], items[3:]
    more = f'<details class="more-c"><summary>{len(rest)} more</summary><ul class="catches">{"".join(rest)}</ul></details>' if rest else ""
    return f'<ul class="catches">{"".join(top)}</ul>{more}'


def details_blocks(card, fmt):
    f = card["fees"]
    inc, ch = card["income"], card["credit_history"]
    upi, upi_bs = upi_line(card)
    kv = [("Joining fee", f["joining"]["bank_says"]), ("Annual fee", f["annual"]["bank_says"]), ("Fee waiver", f["waiver"]["bank_says"]),
          ("Income", inc["bank_says"]), ("Credit history", ch["bank_says"]), ("Forex markup", card["forex"]["bank_says"]),
          ("Lounge", card["lounge"]["bank_says"]), ("UPI", f"{upi}. {upi_bs}".strip(". ") if upi_bs else upi), ("Network", networks(card))]
    if card.get("fd"):
        kv.append(("Fixed deposit", card["fd"]["bank_says"]))
    fees = '<dl class="kv">' + "".join(f"<dt>{k}</dt><dd>{e(v)}</dd>" for k, v in kv) + "</dl>"
    pv = card["point_value"]
    rw = card.get("rewards") or {}
    prog = PROGS.get(rw.get("programme") or "")
    pay = []
    if pv.get("applies"):
        pay.append(f"<b>Point value:</b> {e(pv['bank_says'])} ({e(pv['basis'])})" if pv.get("inr") is not None else f"<b>Point value:</b> not stated. {e(pv.get('reason') or '')}")
    if prog:
        pay.append(f"<b>{e(prog['name'])}:</b> {e(prog.get('how_it_works', ''))}")
    for k, lbl in (("min_redeem_points", "Minimum to redeem"), ("redemption_fee", "Redemption fee"), ("expiry", "Expiry"), ("monthly_redeem_cap", "Monthly redemption cap")):
        if rw.get(k):
            pay.append(f"<b>{lbl}:</b> " + (f"{rw[k]:,} points" if isinstance(rw[k], int) else e(str(rw[k]))))
    pay += [e(n) for n in rw.get("notes", [])]
    if card.get("caps_note"):
        pay.append(f"<b>Caps:</b> {e(card['caps_note'])}")
    blocks = [("Fees and eligibility, in the bank's words", fees), ("How you get paid", "<br><br>".join(pay) or "Not stated.")]
    v = variants_section(card)
    if v:
        blocks.append(("Other versions of this card", v))
    srcs = "".join(f'<li><a href="{e(s["url"])}" target="_blank" rel="noopener">{e(s["url"].split("/")[2])}</a> · {e(s["what"])} <span class="d">· checked {fmt(s["checked_on"])}</span></li>' for s in card["sources"])
    corr = "".join(f"<li>{e(c)}</li>" for c in card.get("corrections", []))
    blocks.append((f"Sources ({len(card['sources'])})", f'<p style="color:var(--mute);margin-bottom:10px">Only the bank\'s own pages and documents.</p><ul class="srcs">{srcs}</ul>' + (f'<p style="margin-top:12px"><b>Corrections</b></p><ul style="padding-left:18px;color:var(--mute)">{corr}</ul>' if corr else "")))
    return '<div class="acc">' + "".join(f'<details><summary>{e(t)}</summary><div class="body">{b}</div></details>' for t, b in blocks) + "</div>"


def variants_section(card):
    rows = ""
    for v in card.get("variants", []):
        bits = []
        if v.get("networks"): bits.append(networks(v))
        if v.get("secured_by_fd"): bits.append("Against a fixed deposit")
        for k, val in (v.get("differs") or {}).items():
            if isinstance(val, dict):
                if k == "fees":
                    val = ", ".join(f"{kk.replace('_inr', '').replace('_', ' ')} {inr(vv)}" for kk, vv in val.items() if isinstance(vv, (int, float)) and not isinstance(vv, bool)) + (" + GST" if val.get("gst_extra") else "")
                else:
                    val = json.dumps(val, ensure_ascii=False)
            bits.append(f"{k.capitalize()}: {val}")
        if v.get("extra"): bits.append(v["extra"])
        rows += f'<p style="margin-bottom:10px"><b>{e(v["id"].replace("-", " ").title())}:</b> {e("; ".join(bits))}<br><span style="color:var(--mute);font-size:13px">Bank: “{e(v.get("bank_says", ""))}”</span></p>'
    return rows


def page(card, today, h):
    icon, fmt = h["icon"], h["fmt"]
    bank = BANKS[card["bank"]]
    age, fcls = freshness(card, today)
    ftxt = f'Checked on {e(bank["name"])}\'s own pages, {fmt(card["last_checked"])}' if age <= 60 else "Being rechecked"
    val, line, draft = shown_verdict(card, today)
    _, vic, vlabel = VMAP[val]
    partner = TAX["partners"].get(card.get("partner") or "", "")
    sub = " · ".join(x for x in [bank["name"], networks(card) if card.get("networks") else "", (partner and f"with {partner}")] if x)
    stamp = f'<span class="vstamp {val}">{icon(vic, 16) if vic else ""}{e(vlabel)}{"<span class=dr>Draft</span>" if draft else ""}</span>'
    take = "".join(f"<li>{e(x)}</li>" for x in card["take_if"])
    skip = "".join(f"<li>{e(x)}</li>" for x in card["skip_if"])
    official = card["sources"][0]["url"]
    desc = f'{card["name"]}: what it pays back at ₹15k–₹50k a month, the fee, the catch and Kitto\'s verdict. Every figure from {bank["name"]}\'s own pages.'
    ld = json.dumps({"@context": "https://schema.org", "@type": "CreditCard", "name": card["name"], "url": h["BASE"] + f'/cards/{card["id"]}/',
                     "provider": {"@type": "BankOrCreditUnion", "name": bank["name"], "url": bank["website"]}, "dateModified": card["last_checked"]}, ensure_ascii=False)
    out = h["head"](f'{card["name"]}: worth it? Fees, rewards and the catch | Kitto', desc, f'/cards/{card["id"]}/', "article", f'<script type="application/ld+json">{ld}</script>', on="cards")
    out += f'''<main class="pp"><div class="crumbs"><a href="/cards/">All cards</a> / {e(bank["name"])}</div>
<section class="ph"><div class="ph-top"><div><h1>{e(card["name"])}</h1><p class="sub">{e(sub)}</p></div>{stamp}</div>
<p class="vline">{e(line)}</p><p class="for"><b>Best for:</b> {e(card["who_for"])}</p>
{worth_block(card)}
{chips(card)}
<span class="fresh {fcls}"><i></i>{ftxt}</span></section>
<section class="sec"><div class="ts"><div class="take"><h3>{icon("check", 16)}Take it if</h3><ul>{take}</ul></div><div class="skip"><h3>{icon("x", 16)}Skip it if</h3><ul>{skip}</ul></div></div></section>
<section class="sec"><h2>What you earn</h2>{bars(card)}</section>
<section class="sec"><h2>The catch</h2>{catch_block(card, icon)}</section>
{details_blocks(card, fmt)}
</main>
<div class="dock"><div class="wrap"><span class="dv">{e(card["name"])} · {e(vlabel)}</span><button class="btn2" type="button" data-copy="/cards/{card["id"]}/">Share</button><a class="open" href="{e(official)}" target="_blank" rel="noopener">Open {e(bank["name"].split(" (")[0])}'s page {icon("arrow", 16)}</a></div></div>
{h["foot"]()}{WORTH_JS}</body></html>'''
    return out


def search_text(card):
    """Words a visitor might type for this card: name, bank, partner, network, needs, and quick tags."""
    import re as _re
    b = BANKS[card["bank"]]
    words = [card["name"], b["name"], card["bank"].replace("-", " "), TAX["partners"].get(card.get("partner") or "", ""), (card.get("partner") or "").replace("-", " ")]
    words += [networks(card)] + [networks(v) for v in card.get("variants", []) if v.get("networks")]
    words += [TAX["needs"][n] for n in card["needs"]]
    f = card["fees"]
    if f["type"] == "lifetime_free": words += ["free", "lifetime free", "no fee", "zero fee"]
    if (card.get("forex") or {}).get("pct") == 0: words += ["0% forex", "zero forex", "no forex", "travel abroad"]
    if card["lounge"]["any"]: words += ["lounge", "airport lounge"]
    if upi_line(card)[0] not in ("No", "Not stated"): words += ["upi", "rupay upi", "credit card on upi"]
    if card.get("secured_by_fd") or "fd-backed" in card["needs"]: words += ["fd", "fixed deposit", "secured", "no credit score", "no cibil"]
    words += [r["plain"] for r in card["earn"]] + [r.get("where") or "" for r in card["earn"]]  # brands the bank names, e.g. Swiggy, Zomato
    if card["verdict"]["value"] == "worth_it" and not card["verdict"].get("draft"): words += ["worth it"]
    t = " ".join(w for w in words if w).lower()
    return _re.sub(r"[^a-z0-9% ]", " ", t)


def mini(card, today, icon, in_article=False):
    """Compact card for the /cards/ index and {{card:id}} embeds."""
    f = card["fees"]
    an = f["annual"].get("inr")
    gst = f["annual"].get("gst_extra") or "GST" in (f["annual"].get("bank_says") or "")
    fee = "Free" if f["type"] == "lifetime_free" else ("No annual fee" if not an else f"{inr(an)}{' + GST' if gst else ''} a year")
    fx = card["forex"].get("pct")
    tv = typical_value(card)
    facts = [fee, "Forex not stated" if fx is None else f"Forex {fx:g}%"]
    if card["lounge"]["any"]: facts.append("Lounge")
    if upi_line(card)[0] != "Not stated" and upi_line(card)[0] != "No": facts.append("UPI")
    yv = (f'At ₹30,000 a month, typical spends: <b>about {inr(tv)} a year</b> after fees' if tv is not None
          else "Rewards' ₹ value not stated by the bank")
    bank = BANKS[card["bank"]]["name"]
    needs = " ".join(card["needs"])
    return f'''<a class="cc" href="/cards/{card["id"]}/" data-needs="{needs}" data-s="{e(search_text(card))}"><div class="ctop"><div><h3>{e(card["name"])}</h3><div class="kind">{e(bank)}</div></div>{pill(card, today, icon)}</div>
<div class="facts">{"".join(f"<span>{e(f)}</span>" for f in facts)}</div><p class="yv">{yv}</p></a>'''


def build_cards(h):
    today = datetime.date.today()
    icon = h["icon"]
    root = h["ROOT"]
    os.makedirs(os.path.join(root, "cards"), exist_ok=True)
    urls = []
    for c in CARDS:
        d = os.path.join(root, "cards", c["id"])
        os.makedirs(d, exist_ok=True)
        open(os.path.join(d, "index.html"), "w", encoding="utf-8").write(page(c, today, h))
        urls.append((f'/cards/{c["id"]}/', c["last_checked"]))
    order = sorted(CARDS, key=lambda c: (BANKS[c["bank"]]["name"], c["name"]))
    filt = '<button class="on" data-n="">All</button>' + "".join(f'<button data-n="{k}">{e(v)}</button>' for k, v in TAX["needs"].items() if any(k in c["needs"] for c in CARDS))
    idx = h["head"]("Credit cards for ₹3–10 LPA: fees, rewards and the catch | Kitto",
                    "Every card Kitto has checked on the bank's own pages: what it costs, what it pays back at ₹15k–₹50k a month, and the catch.", "/cards/", on="cards")
    idx += f'''<main class="wrap"><section class="hero" style="padding-bottom:6px"><div><div class="eyebrow">Credit cards</div><h1>Every card, checked on the bank's own pages</h1>
<p class="lead">{len(CARDS)} cards for salaried Indians on ₹3–10 LPA. What each costs, what it pays back on real spends, and the catch.</p></div></section>
<label class="search csearch">{icon("search")}<input id="cq" type="search" placeholder="Search: Amazon, HDFC, free, UPI, lounge…" autocomplete="off" aria-label="Search cards"></label>
<div class="cfilt" role="group" aria-label="Filter by need">{filt}</div>
<p class="ccount" aria-live="polite"></p>
<div class="ci">{"".join(mini(c, today, icon) for c in order)}</div><p class="cempty" hidden>No card matches that yet. Try a bank, a brand like Amazon or Swiggy, or words like free, UPI or lounge.</p></main>{h["foot"]()}
<script>(()=>{{const q=document.getElementById('cq'),cards=[...document.querySelectorAll('.ci .cc')],cnt=document.querySelector('.ccount'),emp=document.querySelector('.cempty');let need='';
const norm=s=>s.toLowerCase().replace(/[^a-z0-9% ]/g,' ').trim();
function apply(){{const ws=norm(q.value).split(/ +/).filter(Boolean);let n=0;cards.forEach(c=>{{const ok=(!need||c.dataset.needs.split(' ').includes(need))&&ws.every(w=>c.dataset.s.includes(w)||c.querySelector('h3').textContent.toLowerCase().includes(w));c.style.display=ok?'':'none';c.style.order=ws.length&&ws.every(w=>c.querySelector('h3').textContent.toLowerCase().includes(w))?-1:0;if(ok)n++}});
cnt.textContent=(ws.length||need)?n+' of '+cards.length+' cards':cards.length+' cards';emp.hidden=n>0;
const u=new URL(location);if(q.value.trim())u.searchParams.set('q',q.value.trim());else u.searchParams.delete('q');if(need)u.searchParams.set('need',need);else u.searchParams.delete('need');history.replaceState(null,'',u)}}
document.querySelectorAll('.cfilt button').forEach(b=>b.addEventListener('click',()=>{{need=b.dataset.n;document.querySelectorAll('.cfilt button').forEach(x=>x.classList.toggle('on',x===b));apply()}}));
q.addEventListener('input',apply);const p=new URLSearchParams(location.search);if(p.get('q'))q.value=p.get('q');
const nb=p.get('need')&&document.querySelector(`.cfilt button[data-n="${{p.get('need')}}"]`);if(nb){{need=nb.dataset.n;document.querySelectorAll('.cfilt button').forEach(x=>x.classList.toggle('on',x===nb))}}apply()}})()</script></body></html>'''
    open(os.path.join(root, "cards", "index.html"), "w", encoding="utf-8").write(idx)
    urls.insert(0, ("/cards/", max(c["last_checked"] for c in CARDS)))
    return urls
