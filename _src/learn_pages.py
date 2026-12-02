"""Class with Kitto: /learn/ (all tracks), /learn/<track>/ and /learn/<track>/<slug>/ lessons.
Lessons: _src/learn/<track>/NN-slug.md with front matter (title, description, answer, myth, fact, board, updated, cards),
a blank line, then markdown. A '## Sources' section renders as the sources list. Called by build.py."""
import json, os, re, html
import markdown
import card_pages

SRC = os.path.dirname(os.path.abspath(__file__))
LD = os.path.join(SRC, "learn")
e = html.escape

CSS = """
.lhero{display:grid;grid-template-columns:1fr 1.1fr;gap:28px;align-items:center;padding:36px 0 10px}
.lhero h1{font-size:clamp(34px,6vw,56px);font-weight:800;margin-top:10px}
.lhero p.lead{font-size:18px;color:var(--mute);margin-top:12px;max-width:520px}
.board svg{width:100%;height:auto;display:block}
.tracks{display:flex;flex-direction:column;gap:16px;margin-top:22px}
.track{background:var(--surface);border:1px solid var(--line);border-radius:24px;padding:20px;box-shadow:var(--shadow)}
.track.soon{box-shadow:none;background:transparent;border-style:dashed}
.track .th{display:flex;justify-content:space-between;gap:12px;align-items:baseline;flex-wrap:wrap}
.track h2{font-size:24px;font-weight:800}.track h2 a{text-decoration:none}
.track .tb{color:var(--mute);margin-top:4px}
.track .cs{font:700 12px Inter,sans-serif;letter-spacing:.08em;text-transform:uppercase;color:var(--mute);border:1px dashed var(--line);border-radius:999px;padding:4px 10px}
.track .cnt{font:700 13px Inter,sans-serif;color:var(--accent)}
.lessons{list-style:none;display:grid;grid-template-columns:repeat(auto-fill,minmax(220px,1fr));gap:10px;margin-top:14px;counter-reset:l}
.lessons a{display:flex;gap:12px;align-items:flex-start;text-decoration:none;background:var(--bg);border:1px solid var(--line);border-radius:16px;padding:12px 14px;height:100%}
.lessons a:hover{border-color:var(--accent)}
.lessons .no{flex:none;width:30px;height:30px;border-radius:10px;background:var(--ink);color:var(--bg);display:grid;place-items:center;font:800 14px 'Bricolage Grotesque',sans-serif}
.lessons b{display:block;font-size:15px;line-height:1.3}.lessons span{font-size:13px;color:var(--mute);display:block;margin-top:4px;line-height:1.35}
.lesson{max-width:740px;margin:0 auto;padding:24px 18px 0}
.prog{display:flex;align-items:center;gap:10px;margin-top:14px;font:700 13px Inter,sans-serif;color:var(--mute)}
.prog .dots{display:flex;gap:5px}.prog .dots a{width:26px;height:6px;border-radius:99px;background:var(--line)}
.prog .dots a.done{background:var(--lilac)}.prog .dots a.on{background:var(--accent)}
.lesson h1{font-size:clamp(28px,6vw,44px);font-weight:800;margin-top:12px}
.lesson .dek{font-size:18px;color:var(--mute);margin-top:10px}
.lboard{margin-top:20px}
.answer{margin-top:18px;background:var(--ink);color:var(--bg);border-radius:22px;padding:18px 20px}
[data-theme=dark] .answer{background:var(--soft);color:var(--ink)}
.answer .k{font:700 12px Inter,sans-serif;letter-spacing:.14em;text-transform:uppercase;color:var(--lilac)}
[data-theme=dark] .answer .k{color:var(--accent)}
.answer p{font:600 19px/1.45 Inter,sans-serif;margin-top:6px}
.mf{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin:28px 0}
.mf div{border-radius:20px;padding:16px}
.mf .m{background:#FFE2DC;color:#5E1D10}.mf .f{background:var(--soft)}
[data-theme=dark] .mf .m{background:#3A221E;color:#FFD6CC}
.mf .k{font:800 15px 'Bricolage Grotesque',sans-serif;letter-spacing:.06em;text-transform:uppercase;display:flex;align-items:center;gap:6px}
.mf .m .k{color:#B23A22}[data-theme=dark] .mf .m .k{color:#FF9A88}.mf .f .k{color:var(--accent)}
.mf p{margin-top:6px;font-weight:600;line-height:1.45}
.lsrc{list-style:none;display:flex;flex-direction:column;gap:8px;font-size:14px;color:var(--mute);margin-top:8px}
.lsrc li{background:var(--surface);border:1px solid var(--line);border-radius:14px;padding:10px 12px;overflow-wrap:anywhere}
.lsrc a{color:var(--accent);font-weight:600}
.pn{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin-top:32px}
.pn a{text-decoration:none;border:1px solid var(--line);background:var(--surface);border-radius:18px;padding:14px 16px}
.pn a:hover{border-color:var(--accent)}.pn a.nx{text-align:right;grid-column:2}
.pn small{display:block;font:700 12px Inter,sans-serif;letter-spacing:.08em;text-transform:uppercase;color:var(--accent)}
.pn b{display:block;margin-top:4px;line-height:1.3}
.rel h2{font-size:22px;font-weight:800;margin:32px 0 10px}.rel .ci{grid-template-columns:1fr}
@media (max-width:560px){.lesson .prose table{display:block;overflow-x:auto;font-size:14px}.lesson .prose th,.lesson .prose td{padding:8px 6px}}
@media (max-width:440px){.nav .wrap{gap:8px}.nav nav{gap:0}.nav nav a{padding:7px 8px;font-size:14px}.logo{font-size:21px;gap:6px}.navcat svg{width:32px;height:32px}.theme{width:36px;height:36px}}
@media (max-width:760px){.lhero{grid-template-columns:1fr}.lhero .board{order:-1}.mf,.pn{grid-template-columns:1fr}.pn a.nx{grid-column:1}}
"""


def board_svg(lines, label="Kitto at the blackboard"):
    """Kitto beside a blackboard, holding a pointer. lines: 1-2 short chalk lines."""
    cat = open(os.path.join(SRC, "kitto.svg"), encoding="utf-8").read()
    inner = re.sub(r' id="[^"]+"', "", cat.split(">", 1)[1].rsplit("</svg>", 1)[0])
    inner = re.sub(r'<g stroke-width="20"><path d="M355 438.*?</g>', "", inner, flags=re.S)  # drop closed eyes
    size = 84 if max(len(l) for l in lines) <= 14 else 66
    ys = [330] if len(lines) == 1 else [270, 270 + size + 34]
    txt = "".join(f'<text x="1065" y="{y}" text-anchor="middle" font-family="Bricolage Grotesque, Inter, sans-serif" font-weight="800" font-size="{size}" fill="#F7F5F2" opacity=".94">{e(l)}</text>' for l, y in zip(lines, ys))
    uy = ys[-1] + 34
    return f'''<svg viewBox="0 0 1600 900" role="img" aria-label="{e(label)}" xmlns="http://www.w3.org/2000/svg">
<rect x="500" y="40" width="1080" height="640" rx="36" fill="#8A73E6"/><rect x="530" y="70" width="1020" height="580" rx="20" fill="#17151C"/>
<path d="M600 140 Q640 120 690 138" stroke="#F7F5F2" stroke-width="5" fill="none" opacity=".25" stroke-linecap="round"/>
<path d="M1380 600 Q1430 585 1480 602" stroke="#F7F5F2" stroke-width="5" fill="none" opacity=".2" stroke-linecap="round"/>
{txt}<path d="M{1065 - 200} {uy} Q1065 {uy + 22} {1065 + 200} {uy}" stroke="#C4B2FF" stroke-width="10" fill="none" stroke-linecap="round"/>
<rect x="560" y="680" width="960" height="26" rx="10" fill="#6A50D8"/><rect x="1300" y="664" width="70" height="18" rx="6" fill="#F7F5F2"/>
<svg x="-20" y="250" width="660" height="660" viewBox="0 0 1024 1024">{inner}</svg>
<path d="M470 700 L585 560" stroke="#17151C" stroke-width="12" stroke-linecap="round"/><path d="M585 560 L705 425" stroke="#C9A36A" stroke-width="12" stroke-linecap="round"/>
<path d="M395 735 Q450 700 470 690" stroke="#17151C" stroke-width="58" fill="none" stroke-linecap="round"/><path d="M395 735 Q450 700 470 690" stroke="#fff" stroke-width="34" fill="none" stroke-linecap="round"/>
<ellipse cx="478" cy="688" rx="34" ry="28" fill="#fff" stroke="#17151C" stroke-width="12"/>
</svg>'''


def parse(path):
    raw = open(path, encoding="utf-8").read()
    fm, body = raw.split("\n\n", 1)
    meta = dict(l.split(": ", 1) for l in fm.strip().splitlines())
    meta["body"] = body
    meta["slug"] = re.sub(r"^\d+-", "", os.path.basename(path)[:-3])
    meta["n"] = int(os.path.basename(path)[:2])
    return meta


def load():
    tracks = json.load(open(os.path.join(LD, "tracks.json"), encoding="utf-8"))["tracks"]
    for t in tracks:
        d = os.path.join(LD, t["id"])
        t["lessons"] = [parse(os.path.join(d, f)) for f in sorted(os.listdir(d)) if f.endswith(".md")] if os.path.isdir(d) else []
    return tracks


def sources_html(md_text):
    items = [l[2:].strip() for l in md_text.strip().splitlines() if l.startswith("- ")]
    out = []
    for it in items:
        it = e(it)
        it = re.sub(r"(https://[^\s]+)", lambda m: f'<a href="{m.group(1)}" target="_blank" rel="noopener">{m.group(1).split("/")[2]}</a>', it)
        out.append(f"<li>{it}</li>")
    return '<ul class="lsrc">' + "".join(out) + "</ul>"


def lesson_list(t):
    return '<ul class="lessons">' + "".join(
        f'<li><a href="/learn/{t["id"]}/{l["slug"]}/"><span class="no">{l["n"]}</span><div><b>{e(l["title"])}</b><span>{e(l["answer"][:96].rsplit(" ", 1)[0] + "…" if len(l["answer"]) > 96 else l["answer"])}</span></div></a></li>'
        for l in t["lessons"]) + "</ul>"


def build_learn(h):
    tracks = load()
    root, icon, fmt = h["ROOT"], h["icon"], h["fmt"]
    import datetime
    today = datetime.date.today()
    urls = []
    md = markdown.Markdown(extensions=["tables", "sane_lists"])
    live = [t for t in tracks if t["status"] == "live" and t["lessons"]]
    # hub
    cards = ""
    for t in tracks:
        if t["status"] == "live" and t["lessons"]:
            cards += f'''<section class="track"><div class="th"><h2><a href="/learn/{t["id"]}/">{e(t["title"])}</a></h2><span class="cnt">{len(t["lessons"])} lessons</span></div><p class="tb">{e(t["blurb"])}</p>{lesson_list(t)}</section>'''
        else:
            cards += f'''<section class="track soon"><div class="th"><h2>{e(t["title"])}</h2><span class="cs">Coming soon</span></div><p class="tb">{e(t["blurb"])}</p></section>'''
    n = sum(len(t["lessons"]) for t in live)
    hub = h["head"]("Class with Kitto: banking basics for salaried India, in plain English | Kitto",
                    "Short lessons on credit cards, interest, fees and your rights, with real ₹ examples and RBI's own rules. Free, no jargon.", "/learn/", on="learn")
    hub += f'''<main class="wrap"><section class="lhero"><div><div class="eyebrow">Class with Kitto</div><h1>Money basics, minus the jargon</h1>
<p class="lead">Short lessons on how cards, interest and bank fees really work. Every rule comes from RBI or the bank's own documents, with a ₹ example you can check.</p>
<p class="lead" style="font-size:15px;margin-top:10px">{n} lessons so far. New tracks every few weeks.</p></div>
<div class="board">{board_svg(["Class with", "Kitto"], "Kitto at a blackboard that says Class with Kitto")}</div></section>
<div class="tracks">{cards}</div></main>{h["foot"]()}</body></html>'''
    os.makedirs(os.path.join(root, "learn"), exist_ok=True)
    open(os.path.join(root, "learn", "index.html"), "w", encoding="utf-8").write(hub)
    urls.append(("/learn/", max(l["updated"] for t in live for l in t["lessons"])))
    for t in live:
        tp = h["head"](f'{t["title"]}: {len(t["lessons"])} short lessons | Class with Kitto', t["blurb"], f'/learn/{t["id"]}/', on="learn")
        tp += f'''<main class="lesson"><div class="crumbs"><a href="/learn/">Class with Kitto</a> / {e(t["title"])}</div><h1>{e(t["title"])}</h1><p class="dek">{e(t["blurb"])} {len(t["lessons"])} lessons, about 3 minutes each.</p>
<div class="lboard">{board_svg([t["title"]], "Kitto at the blackboard")}</div>{lesson_list(t)}</main>{h["foot"]()}</body></html>'''
        os.makedirs(os.path.join(root, "learn", t["id"]), exist_ok=True)
        open(os.path.join(root, "learn", t["id"], "index.html"), "w", encoding="utf-8").write(tp)
        urls.append((f'/learn/{t["id"]}/', max(l["updated"] for l in t["lessons"])))
        L = t["lessons"]
        for i, l in enumerate(L):
            body, _, src = l["body"].partition("## Sources")
            body = re.sub(r"\{\{card:([a-z0-9-]+)\}\}", lambda m: "\n\n" + card_pages.mini(card_pages.BY_ID[m.group(1)], today, icon, True) + "\n\n", body)
            html_body = md.reset().convert(body)
            dots = "".join(f'<a href="/learn/{t["id"]}/{x["slug"]}/" class="{"on" if j == i else "done" if j < i else ""}" aria-label="Lesson {j + 1}: {e(x["title"])}"></a>' for j, x in enumerate(L))
            rel = ""
            if l.get("cards"):
                ids = [c.strip() for c in l["cards"].split(",") if c.strip()]
                rel = '<section class="rel"><h2>Cards this lesson touches</h2><div class="ci">' + "".join(card_pages.mini(card_pages.BY_ID[c], today, icon, True) for c in ids) + "</div></section>"
            prev = f'<a href="/learn/{t["id"]}/{L[i-1]["slug"]}/"><small>← Lesson {i}</small><b>{e(L[i-1]["title"])}</b></a>' if i else ""
            nxt = f'<a class="nx" href="/learn/{t["id"]}/{L[i+1]["slug"]}/"><small>Lesson {i + 2} →</small><b>{e(L[i+1]["title"])}</b></a>' if i + 1 < len(L) else f'<a class="nx" href="/learn/"><small>Track done →</small><b>Back to Class with Kitto</b></a>'
            ld = json.dumps({"@context": "https://schema.org", "@type": "Article", "headline": l["title"], "description": l["description"], "dateModified": l["updated"],
                             "author": {"@type": "Organization", "name": "Kitto"}, "isPartOf": {"@type": "Course", "name": f'Class with Kitto: {t["title"]}', "url": h["BASE"] + f'/learn/{t["id"]}/'},
                             "mainEntityOfPage": h["BASE"] + f'/learn/{t["id"]}/{l["slug"]}/'}, ensure_ascii=False)
            pg = h["head"](f'{l["title"]} | Class with Kitto', l["description"], f'/learn/{t["id"]}/{l["slug"]}/', "article", f'<script type="application/ld+json">{ld}</script>', on="learn")
            pg += f'''<main class="lesson"><div class="crumbs"><a href="/learn/">Class with Kitto</a> / <a href="/learn/{t["id"]}/">{e(t["title"])}</a></div>
<div class="prog"><span>Lesson {i + 1} of {len(L)}</span><span class="dots">{dots}</span></div>
<h1>{e(l["title"])}</h1>
<div class="lboard">{board_svg(l["board"].split("|"), "Kitto at the blackboard: " + l["board"].replace("|", " "))}</div>
<div class="answer"><div class="k">The short answer</div><p>{e(l["answer"])}</p></div>
<div class="prose">{html_body}</div>
<div class="mf"><div class="m"><div class="k">{icon("x", 16)}Myth</div><p>{e(l["myth"])}</p></div><div class="f"><div class="k">{icon("check", 16)}Fact</div><p>{e(l["fact"])}</p></div></div>
{rel}
<section class="sources" style="border:0;padding-top:0"><h2 style="font-size:20px;color:var(--ink)">Sources</h2>{sources_html(src)}<p style="margin-top:10px">Updated {fmt(l["updated"])}. Only RBI's and the banks' own documents.</p></section>
<nav class="pn" aria-label="Lessons">{prev}{nxt}</nav></main>{h["foot"]()}</body></html>'''
            d = os.path.join(root, "learn", t["id"], l["slug"])
            os.makedirs(d, exist_ok=True)
            open(os.path.join(d, "index.html"), "w", encoding="utf-8").write(pg)
            urls.append((f'/learn/{t["id"]}/{l["slug"]}/', l["updated"]))
    return urls
