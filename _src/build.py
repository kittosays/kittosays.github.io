"""Build the Kitto site from _src/: offers.json + posts/*.md -> index.html, blog/, sitemap.xml, robots.txt.
Run from the repo root:  python3 _src/build.py
Post front matter (top of each .md, then a blank line):
  title: ...
  description: ...   (one sentence, used by Google and link previews)
  date: YYYY-MM-DD
  updated: YYYY-MM-DD   (optional)
  offer: roar           (optional: shows that offer's card at the end)
  tags: Credit cards, First card
In the body, {{offer:id}} drops an offer card anywhere."""
import json, os, re, html, base64, datetime, math
import markdown

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "_src")
BASE = "https://kittosays.kittoweb.workers.dev"
DISCLAIMER = "Not financial advice. Referral links may earn me a reward. Check latest T&C before applying."
SUPPORT = "Using Kitto's links helps keep Kitto free. It never changes a verdict."
data = json.load(open(os.path.join(SRC, "offers.json"), encoding="utf-8"))
OFFERS = {o["id"]: o for o in data["offers"]}
NEEDS = {n["id"]: n for n in data["needs"]}
CAT = base64.b64encode(open(os.path.join(SRC, "cat.png"), "rb").read()).decode()
FAV = base64.b64encode(open(os.path.join(SRC, "fav.png"), "rb").read()).decode()
_svg = open(os.path.join(SRC, "kitto.svg"), encoding="utf-8").read()
KITTO_SVG = (_svg.replace('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1024 1024" class="kitto">', '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1024 1024" class="kitto" role="img" aria-label="Kitto the cat">')
  .replace('<g id="tail">', '<g id="tail" class="k-tail">').replace('<g id="earR">', '<g id="earR" class="k-ear">')
  .replace('<path id="innerR"', '<path class="k-ear" id="innerR"').replace('<g id="eyesOpen"', '<g id="eyesOpen" class="k-open"').replace('<g id="eyesClosed"', '<g id="eyesClosed" class="k-shut"'))
e = html.escape

ICONS = {
 "card": '<path d="M3 7a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2v10a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/><path d="M3 10h18M7 15h4"/>',
 "upi": '<rect x="6" y="2.5" width="12" height="19" rx="2.5"/><path d="M10 6h4M12 18.5h.01"/><path d="M9.5 10.5l2.5 2.5 3.5-4"/>',
 "gift": '<rect x="3" y="8" width="18" height="4" rx="1"/><path d="M5 12v8h14v-8M12 8v12M12 8c-1.5-3-5-3.5-5-1.2C7 8 12 8 12 8zM12 8c1.5-3 5-3.5 5-1.2C17 8 12 8 12 8z"/>',
 "plane": '<path d="M10.5 13.5L3 11l1.5-1.5 8 1 4-4.5c1-1 2.5-1.5 3.5-.5s.5 2.5-.5 3.5L15 13l1 8-1.5 1.5L12 15l-3 3v2.5L7.5 22 6 18 2 16.5 3.5 15H6z"/>',
 "spark": '<path d="M12 3l1.8 5.2L19 10l-5.2 1.8L12 17l-1.8-5.2L5 10l5.2-1.8zM19 16l.8 2.2L22 19l-2.2.8L19 22l-.8-2.2L16 19l2.2-.8z"/>',
 "sun": '<circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/>',
 "moon": '<path d="M20 14.5A8 8 0 1 1 9.5 4a6.5 6.5 0 0 0 10.5 10.5z"/>',
 "search": '<circle cx="11" cy="11" r="7"/><path d="M20 20l-3.5-3.5"/>',
 "arrow": '<path d="M7 17L17 7M9 7h8v8"/>',
 "check": '<path d="M4 12.5l5 5L20 6.5"/>', "x": '<path d="M6 6l12 12M18 6L6 18"/>',
 "warn": '<path d="M12 3L22 20H2z"/><path d="M12 10v4M12 17h.01"/>',
}
def icon(n, s=20): return f'<svg class="ic" width="{s}" height="{s}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{ICONS[n]}</svg>'
MINI_SVG = re.sub(r' id="[^"]+"', '', KITTO_SVG).replace('role="img" aria-label="Kitto the cat"', 'aria-hidden="true"')
def fmt(d): return datetime.date.fromisoformat(d).strftime("%-d %b %Y")

CSS = """
:root{--bg:#F7F5F2;--surface:#fff;--ink:#17151C;--mute:#5B5766;--line:#E8E4EE;--accent:#7A62DD;--lilac:#C4B2FF;--soft:#F1ECFF;--good:#6A50D8;--bad:#C2412D;--shadow:0 1px 2px rgba(23,21,28,.04),0 8px 24px rgba(23,21,28,.06)}
[data-theme=dark]{--bg:#121016;--surface:#1C1A22;--ink:#F3F0F7;--mute:#A9A3B6;--line:#2C2934;--accent:#C4B2FF;--lilac:#C4B2FF;--soft:#26213A;--good:#C4B2FF;--bad:#FF9A88;--shadow:0 1px 2px rgba(0,0,0,.3),0 8px 24px rgba(0,0,0,.25)}
*{box-sizing:border-box;margin:0;padding:0}
html{scroll-padding-top:90px}
body{background:var(--bg);color:var(--ink);font:16px/1.55 Inter,system-ui,-apple-system,sans-serif;-webkit-font-smoothing:antialiased;transition:background .2s,color .2s}
a{color:inherit}
.ic{flex:none;vertical-align:middle}
.wrap{max-width:1080px;margin:0 auto;padding:0 20px}
.nav{position:sticky;top:0;z-index:20;background:color-mix(in srgb,var(--bg) 88%,transparent);backdrop-filter:saturate(1.4) blur(10px);border-bottom:1px solid var(--line)}
.nav .wrap{display:flex;align-items:center;gap:18px;height:64px}
.logo{display:flex;align-items:center;gap:10px;text-decoration:none;font:800 24px/1 'Bricolage Grotesque',sans-serif;letter-spacing:-.5px}
.logo img{width:36px;height:36px}.logo b{color:var(--accent)}
.nav nav{display:flex;gap:4px;margin-left:auto}
.nav nav a{text-decoration:none;font-weight:600;font-size:15px;padding:8px 12px;border-radius:10px;color:var(--mute)}
.nav nav a.on,.nav nav a:hover{color:var(--ink);background:var(--soft)}
.theme{border:1px solid var(--line);background:var(--surface);color:var(--ink);width:40px;height:40px;border-radius:12px;display:grid;place-items:center;cursor:pointer}
.theme .moon{display:none}[data-theme=dark] .theme .sun{display:none}[data-theme=dark] .theme .moon{display:inline}
h1,h2,h3{font-family:'Bricolage Grotesque',sans-serif;letter-spacing:-.02em;line-height:1.1}
.hero{padding:56px 0 28px}
.hero .wrap{display:grid;grid-template-columns:1.4fr .6fr;gap:24px;align-items:center}
.eyebrow{font:700 13px Inter,sans-serif;letter-spacing:.14em;text-transform:uppercase;color:var(--accent)}
.hero h1{font-size:clamp(36px,6vw,60px);font-weight:800;margin-top:12px}
.hero p.lead{font-size:18px;color:var(--mute);margin-top:14px;max-width:560px}
.hero .cat{justify-self:end;width:170px;height:170px;border-radius:50%;background:var(--lilac);display:grid;place-items:center}
.hero .cat img{width:120px}
.needs{display:grid;grid-template-columns:repeat(5,1fr);gap:12px;margin-top:8px}
.need{all:unset;cursor:pointer;background:var(--surface);border:1.5px solid var(--line);border-radius:18px;padding:16px;display:flex;flex-direction:column;gap:10px;box-shadow:var(--shadow);transition:border-color .15s,transform .15s}
.need:hover{transform:translateY(-2px)}
.need:focus-visible{outline:3px solid var(--lilac)}
.need .ib{width:40px;height:40px;border-radius:12px;background:var(--soft);color:var(--accent);display:grid;place-items:center}
.need b{font:700 16px/1.25 Inter,sans-serif}.need span{font-size:13px;color:var(--mute);line-height:1.4}
.need.on{border-color:var(--ink);background:var(--soft)}
.tools{display:flex;gap:12px;align-items:center;margin:26px 0 6px;flex-wrap:wrap}
.search{flex:1;min-width:240px;display:flex;align-items:center;gap:8px;background:var(--surface);border:1.5px solid var(--line);border-radius:14px;padding:0 14px;color:var(--mute)}
.search:focus-within{border-color:var(--accent)}
.search input{flex:1;border:0;outline:0;background:none;color:var(--ink);font:inherit;padding:12px 0}
.reset[hidden]{display:none}
.reset{all:unset;cursor:pointer;font-weight:600;font-size:14px;color:var(--accent);padding:8px}
.group{padding-top:30px}
.group h2{font-size:26px;font-weight:800;display:flex;align-items:center;gap:10px}
.group h2 .ib{width:34px;height:34px;border-radius:10px;background:var(--soft);color:var(--accent);display:grid;place-items:center}
.group>p{color:var(--mute);margin:4px 0 14px}
.grid{display:grid;grid-template-columns:repeat(2,1fr);gap:14px}
.card{background:var(--surface);border:1px solid var(--line);border-radius:20px;padding:18px 18px 14px;box-shadow:var(--shadow);display:flex;flex-direction:column;transition:box-shadow .3s}
.card.pick{grid-column:1/-1;border:1.5px solid var(--accent)}
.card.flash{box-shadow:0 0 0 4px var(--lilac)}
.ribbon{display:inline-flex;align-items:center;gap:6px;align-self:flex-start;background:var(--accent);color:var(--bg);font:700 12px Inter,sans-serif;letter-spacing:.06em;text-transform:uppercase;border-radius:999px;padding:4px 10px;margin-bottom:10px}
.ctop{display:flex;justify-content:space-between;gap:12px;align-items:flex-start}
.card h3{font-size:22px;font-weight:800}
.kind{font-size:13px;color:var(--mute);margin-top:3px}
.v{flex:none;display:inline-flex;align-items:center;gap:4px;font:700 12px Inter,sans-serif;border-radius:999px;padding:5px 10px;white-space:nowrap}
.v-worth{background:var(--soft);color:var(--good)}.v-skip{background:var(--line);color:var(--ink)}.v-claws{background:#FFE2DC;color:#9A2E1C}.v-none{background:transparent;border:1px dashed var(--line);color:var(--mute);font-weight:600}
.get{margin-top:14px;display:flex;gap:10px;align-items:flex-start;background:var(--soft);border-radius:14px;padding:12px 14px}
.get .lbl{font:700 11px Inter,sans-serif;letter-spacing:.12em;text-transform:uppercase;color:var(--accent)}
.get p{font-weight:600;font-size:16px;line-height:1.4;margin-top:2px}
details{margin-top:10px}
summary{cursor:pointer;list-style:none;font-size:14px;font-weight:600;color:var(--mute);padding:6px 0}
summary::-webkit-details-marker{display:none}
summary:after{content:" +";}details[open] summary:after{content:" −"}
.more p{font-size:15px;margin-top:6px}.more .catch b{color:var(--bad)}
.more .seen{font-size:13px;color:var(--mute)}
.code{display:flex;align-items:center;gap:8px;font-size:14px;margin-top:8px}.code b{font-family:ui-monospace,monospace}
.btn2{all:unset;cursor:pointer;border:1px solid var(--line);border-radius:10px;padding:5px 10px;font:600 13px Inter,sans-serif;color:var(--ink)}
.btn2:hover{border-color:var(--ink)}
.actions{display:flex;gap:8px;align-items:center;justify-content:flex-end;margin-top:auto;padding-top:12px}
.open{display:inline-flex;align-items:center;gap:6px;background:var(--ink);color:var(--bg);text-decoration:none;font-weight:700;font-size:15px;border-radius:12px;padding:10px 16px}
.open:hover{opacity:.9}
.read{font-size:14px;font-weight:600;color:var(--accent);text-decoration:none;margin-right:auto}
#empty{display:none;text-align:center;color:var(--mute);padding:40px 0}
.band{margin-top:44px;background:var(--ink);color:var(--bg);border-radius:24px;padding:28px;display:grid;grid-template-columns:1fr auto;gap:20px;align-items:center}
.band h2{font-size:28px}.band p{opacity:.8;margin-top:6px}
.band .links{display:flex;gap:10px;flex-wrap:wrap}
.band a{background:var(--lilac);color:#17151C;text-decoration:none;font-weight:700;border-radius:12px;padding:10px 16px}
.posts{display:grid;grid-template-columns:repeat(3,1fr);gap:14px}
.post{background:var(--surface);border:1px solid var(--line);border-radius:20px;padding:20px;text-decoration:none;display:flex;flex-direction:column;gap:8px;box-shadow:var(--shadow)}
.post:hover{border-color:var(--accent)}
.post .tag{font:700 12px Inter,sans-serif;letter-spacing:.1em;text-transform:uppercase;color:var(--accent)}
.post h3{font-size:20px;font-weight:800}.post p{font-size:14px;color:var(--mute)}.post time{font-size:13px;color:var(--mute);margin-top:auto}
footer{margin-top:56px;border-top:1px solid var(--line);padding:24px 0 40px;font-size:13px;color:var(--mute)}
footer .wrap{display:flex;flex-direction:column;gap:6px}
footer .support{font-weight:600;color:var(--ink)}
.article{max-width:720px;margin:0 auto;padding:40px 20px 0}
.crumbs{font-size:14px;color:var(--mute)}.crumbs a{text-decoration:none;color:var(--accent);font-weight:600}
.article h1{font-size:clamp(32px,5vw,48px);font-weight:800;margin-top:14px}
.article .dek{font-size:19px;color:var(--mute);margin-top:12px}
.meta{display:flex;gap:14px;flex-wrap:wrap;font-size:14px;color:var(--mute);margin-top:16px;padding-bottom:20px;border-bottom:1px solid var(--line)}
.prose{font-size:18px;line-height:1.7;margin-top:24px}
.prose h2{font-size:28px;font-weight:800;margin:36px 0 10px}.prose h3{font-size:21px;margin:26px 0 8px}
.prose p,.prose ul,.prose ol,.prose table{margin:0 0 16px}.prose ul,.prose ol{padding-left:22px}.prose li{margin:6px 0}
.prose a{color:var(--accent);font-weight:600}
.prose blockquote{border-left:4px solid var(--lilac);background:var(--soft);padding:14px 18px;border-radius:0 14px 14px 0;margin:0 0 16px}
.prose blockquote p:last-child{margin:0}
.prose table{width:100%;border-collapse:collapse;font-size:16px}.prose th,.prose td{text-align:left;padding:10px;border-bottom:1px solid var(--line)}.prose th{font-size:13px;text-transform:uppercase;letter-spacing:.08em;color:var(--mute)}
.prose .card{margin:24px 0;font-size:16px;line-height:1.55}
.sources{font-size:14px;color:var(--mute);border-top:1px solid var(--line);padding-top:16px;margin-top:28px}
.hero .cat svg{width:150px;height:150px;overflow:visible}
.hero .cat{transition:transform .4s cubic-bezier(.16,1,.3,1)}.hero .cat:hover{transform:translateY(-4px)}
.k-tail{transform-origin:760px 820px;animation:k-tail 4s ease-in-out infinite}
@keyframes k-tail{0%,100%{transform:rotate(-3deg)}50%{transform:rotate(4deg)}}
.k-shut{opacity:0;animation:k-shut 6s infinite}.k-open{animation:k-open 6s infinite}
@keyframes k-shut{0%,62%{opacity:0}66%,84%{opacity:1}88%,100%{opacity:0}}
@keyframes k-open{0%,62%{opacity:1}66%,84%{opacity:0}88%,100%{opacity:1}}
.k-ear{transform-origin:660px 250px;transform-box:view-box}
.hero .cat:hover .k-ear{animation:k-twitch .5s ease-in-out}
@keyframes k-twitch{40%{transform:rotate(-9deg)}}
.js .card,.js .post,.js .need{opacity:0;transform:translateY(14px);transition:opacity .6s cubic-bezier(.16,1,.3,1),transform .6s cubic-bezier(.16,1,.3,1),border-color .15s,box-shadow .3s}
.js .card.in,.js .post.in,.js .need.in{opacity:1;transform:none}
.js .need.in:hover{transform:translateY(-2px)}
.open .ic{transition:transform .2s}.open:hover .ic{transform:translate(2px,-2px)}
.btn2.done{background:var(--soft);border-color:var(--accent);color:var(--accent);animation:k-pop .35s cubic-bezier(.16,1,.3,1)}
@keyframes k-pop{0%{transform:scale(.92)}100%{transform:scale(1)}}
details .more{animation:k-fade .35s ease}@keyframes k-fade{from{opacity:0;transform:translateY(-4px)}}
.hang{position:fixed;top:64px;right:24px;width:76px;bottom:0;pointer-events:none;z-index:15;display:none}
.hang .rope{position:absolute;left:66px;top:0;width:2px;border-radius:2px;background:var(--mute);opacity:.45;height:calc(var(--y,0)*1px + 36px)}
.hang .hk{position:absolute;left:0;top:0;width:76px;height:76px;transform:translateY(calc(var(--y,0)*1px)) rotate(var(--sw,0deg));transform-origin:67px 36px}
.hang .hk svg{width:76px;height:76px;overflow:visible}
.hang .k-open,.hang .k-shut{animation:none}.hang .k-open{opacity:0}.hang .k-shut{opacity:1}
.hang.moving .k-open{opacity:1}.hang.moving .k-shut{opacity:0}
.prog{position:fixed;top:64px;left:0;height:3px;width:calc(var(--p,0)*100%);background:var(--accent);z-index:19;display:none;border-radius:0 3px 3px 0}
.prog:after{content:"";position:absolute;right:-9px;top:-11px;width:18px;height:11px;background:var(--accent);clip-path:polygon(0 100%,22% 0,44% 100%,56% 100%,78% 0,100% 100%)}
@media (min-width:1240px){.hang{display:block}}
@media (max-width:1239px){.prog{display:block}}
@media (prefers-reduced-motion:reduce){*,*:before,*:after{animation:none!important;transition:none!important}.js .card,.js .post,.js .need{opacity:1;transform:none}}
@media (max-width:900px){.needs{grid-template-columns:repeat(2,1fr)}.needs .need:last-child{grid-column:1/-1}.grid,.posts{grid-template-columns:1fr}.hero .wrap{grid-template-columns:1fr}.hero .cat{display:none}.band{grid-template-columns:1fr}}
@media (max-width:560px){.nav nav a{padding:8px}.hero{padding-top:32px}.need{padding:14px}.need span{display:none}}
"""

HEAD = """<!doctype html>
<html lang="en-IN">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{url}">
<meta property="og:title" content="{title}"><meta property="og:description" content="{desc}"><meta property="og:url" content="{url}"><meta property="og:type" content="{ogtype}"><meta property="og:site_name" content="Kitto">
<meta name="theme-color" content="#C4B2FF">
<link rel="icon" href="data:image/png;base64,{fav}">
<script>try{{var t=localStorage.getItem('kitto-theme');}}catch(_){{}}document.documentElement.dataset.theme=t||(matchMedia('(prefers-color-scheme: dark)').matches?'dark':'light');document.documentElement.classList.add('js');</script>
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:wght@600;800&family=Inter:wght@400;600;700&display=swap" rel="stylesheet">
<style>{css}</style>{jsonld}
</head>
<body>
<header class="nav"><div class="wrap">
 <a class="logo" href="/"><img src="data:image/png;base64,{cat}" alt=""><span>k<b>i</b>tto</span></a>
 <nav><a href="/" class="{on_picks}">Picks</a><a href="/blog/" class="{on_blog}">Blog</a></nav>
 <button class="theme" type="button" aria-label="Switch light or dark mode">{sun}{moon}</button>
</div></header>
"""
FOOT = """<div class="hang" aria-hidden="true"><div class="rope"></div><div class="hk">{mini}</div></div><div class="prog" aria-hidden="true"></div>
<footer><div class="wrap">
 <p class="support">{support}</p>
 <p>{disclaimer}</p>
 <p>Offers last checked {checked}. © 2026 Kitto (@kittosays)</p>
</div></footer>
<script>
document.querySelector('.theme').addEventListener('click',()=>{{const t=document.documentElement.dataset.theme==='dark'?'light':'dark';document.documentElement.dataset.theme=t;try{{localStorage.setItem('kitto-theme',t)}}catch(_){{}}}});
document.addEventListener('click',async ev=>{{const b=ev.target.closest('[data-copy]');if(!b)return;try{{await navigator.clipboard.writeText(b.dataset.copy.startsWith('/')?location.origin+b.dataset.copy:b.dataset.copy);const o=b.textContent;b.textContent='Copied ✓';b.classList.add('done');setTimeout(()=>{{b.textContent=o;b.classList.remove('done')}},1600)}}catch(_){{}}}});
(()=>{{const H=document.querySelector('.hang'),R=document.documentElement,reduce=matchMedia('(prefers-reduced-motion: reduce)').matches;let last=scrollY,ang=0,vel=0,t=0,raf=0;
function y(){{const max=R.scrollHeight-innerHeight;const p=max>0?Math.min(1,scrollY/max):0;R.style.setProperty('--p',p);H.style.setProperty('--y',Math.round(p*(innerHeight-64-100)));H.style.display=max>40&&innerWidth>=1240?'block':'none'}}
function tick(){{vel+=-ang*0.06;vel*=0.86;ang+=vel;H.style.setProperty('--sw',ang.toFixed(2)+'deg');if(Math.abs(ang)>0.05||Math.abs(vel)>0.05)raf=requestAnimationFrame(tick);else{{raf=0;H.style.setProperty('--sw','0deg')}}}}
addEventListener('scroll',()=>{{y();const d=scrollY-last;last=scrollY;H.classList.add('moving');clearTimeout(t);t=setTimeout(()=>H.classList.remove('moving'),500);if(!reduce){{vel+=Math.max(-2.5,Math.min(2.5,-d*0.08));if(!raf)raf=requestAnimationFrame(tick)}}}},{{passive:true}});
addEventListener('resize',y);y()}})();
(()=>{{const els=document.querySelectorAll('.card,.post,.need');if(!('IntersectionObserver' in window)){{els.forEach(x=>x.classList.add('in'));return}}const io=new IntersectionObserver(es=>es.forEach(en=>{{if(en.isIntersecting){{en.target.classList.add('in');io.unobserve(en.target)}}}}),{{rootMargin:'0px 0px -6% 0px'}});els.forEach((x,i)=>{{x.style.transitionDelay=Math.min(i%6,5)*40+'ms';io.observe(x)}})}})();
</script>
"""
def head(title, desc, path, ogtype="website", jsonld="", on="picks"):
    return HEAD.format(title=e(title), desc=e(desc), url=BASE + path, ogtype=ogtype, fav=FAV, cat=CAT, css=CSS, jsonld=jsonld,
                       on_picks="on" if on == "picks" else "", on_blog="on" if on == "blog" else "", sun=f'<span class="sun">{icon("sun")}</span>', moon=f'<span class="moon">{icon("moon")}</span>')
def foot(): return FOOT.format(mini=MINI_SVG, support=e(SUPPORT), disclaimer=e(DISCLAIMER), checked=fmt(data["checked"]))

VICON = {"worth": "check", "skip": "x", "claws": "warn"}
def card(o, today, in_article=False):
    v = (f'<span class="v v-{o["verdict"]}">{icon(VICON[o["verdict"]],14)}{e(o["verdictText"])}</span>' if o.get("verdict")
         else '<span class="v v-none">Not reviewed yet</span>')
    seen = [s for s in o.get("seen", []) if s["date"] <= today]
    seen_txt = " · ".join(f'{e(s["post"])} ({fmt(s["date"])})' for s in sorted(seen, key=lambda s: s["date"], reverse=True))
    pick = o.get("pick") and o.get("verdict") == "worth" and not in_article
    code = f'<div class="code">Code <b>{e(o["code"])}</b><button class="btn2" type="button" data-copy="{e(o["code"])}">Copy</button></div>' if o.get("code") else ""
    read = f'<a class="read" href="/blog/{o["article"]}/">Read Kitto\'s review</a>' if o.get("article") and not in_article else ""
    search = " ".join([o["name"], o["kind"], NEEDS[o["need"]]["label"], *o.get("aliases", [])]).lower()
    return f'''<article class="card{' pick' if pick else ''}" id="{o["id"]}" data-need="{o["need"]}" data-s="{e(re.sub(r"[^a-z0-9 ]", "", search))}">
 {f'<span class="ribbon">{icon("spark",14)} Kitto\'s pick</span>' if pick else ''}
 <div class="ctop"><div><h3>{e(o["name"])}</h3><div class="kind">{e(o["kind"])}</div></div>{v}</div>
 <div class="get"><div><div class="lbl">You get</div><p>{e(o["get"])}</p></div></div>
 <details><summary>The catch and details</summary><div class="more">
  <p class="catch"><b>The catch:</b> {e(o["catch"])}</p><p>{e(o["desc"])}</p>{f'<p class="seen">Seen in: {seen_txt}</p>' if seen_txt else ''}{code}
 </div></details>
 <div class="actions">{read}<button class="btn2" type="button" data-copy="/{o["id"]}">Share</button><a class="open" href="{e(o["url"])}" target="_blank" rel="sponsored noopener">Open {icon("arrow",16)}</a></div>
</article>'''

def read_posts():
    posts = []
    for f in sorted(os.listdir(os.path.join(SRC, "posts"))):
        if not f.endswith(".md"): continue
        raw = open(os.path.join(SRC, "posts", f), encoding="utf-8").read()
        fm, body = raw.split("\n\n", 1)
        meta = dict(l.split(": ", 1) for l in fm.strip().splitlines())
        meta["slug"] = f[:-3]; meta["body"] = body
        meta["mins"] = max(1, math.ceil(len(re.findall(r"\w+", body)) / 200))
        posts.append(meta)
    return sorted(posts, key=lambda p: p["date"], reverse=True)

def post_card(p):
    tag = p.get("tags", "").split(",")[0].strip()
    return f'<a class="post" href="/blog/{p["slug"]}/"><span class="tag">{e(tag)}</span><h3>{e(p["title"])}</h3><p>{e(p["description"])}</p><time datetime="{p["date"]}">{fmt(p["date"])} · {p["mins"]} min read</time></a>'

def build():
    today = datetime.date.today().isoformat()
    posts = read_posts()
    # home
    tiles = "".join(f'<button class="need" type="button" data-need="{n["id"]}"><span class="ib">{icon(n["icon"])}</span><b>{e(n["label"])}</b><span>{e(n["blurb"])}</span></button>' for n in data["needs"])
    groups = ""
    for n in data["needs"]:
        os_ = [o for o in data["offers"] if o["need"] == n["id"]]
        os_.sort(key=lambda o: (not o.get("pick"), {"worth": 0, "skip": 2}.get(o.get("verdict"), 1)))
        groups += f'<section class="group" data-group="{n["id"]}"><h2><span class="ib">{icon(n["icon"])}</span>{e(n["label"])}</h2><p>{e(n["blurb"])}</p><div class="grid">{"".join(card(o, today) for o in os_)}</div></section>'
    home = head("Kitto's picks: cards and UPI apps, with what you get and the catch",
                "Credit cards, UPI apps and accounts Kitto has checked for salaried Indians: what you get by joining, the catch, and an honest verdict.", "/")
    home += f'''<main>
<section class="hero"><div class="wrap"><div>
 <div class="eyebrow">Honest money verdicts</div>
 <h1>What are you looking for?</h1>
 <p class="lead">Pick what you need. Kitto shows its pick, what you get by joining, and the catch, so you can decide in a minute.</p>
</div><div class="cat">{KITTO_SVG}</div></div></section>
<div class="wrap">
 <div class="needs" role="group" aria-label="What do you need?">{tiles}</div>
 <div class="tools"><label class="search">{icon("search")}<input id="q" type="search" placeholder="Search a card or app: Roar, novio, GPay…" autocomplete="off" aria-label="Search"></label><button class="reset" type="button" id="reset" hidden>Show everything</button></div>
 {groups}
 <p id="empty">Nothing matches that. Try another word.</p>
 <section class="group"><h2>From the blog</h2><p>The full maths behind Kitto's verdicts.</p><div class="posts">{"".join(post_card(p) for p in posts[:3])}</div></section>
 <div class="band"><div><h2>Get Kitto's verdicts first</h2><p>New offers, fee changes and traps, before they hit your bill.</p></div><div class="links"><a href="https://t.me/kittosays" target="_blank" rel="noopener">Telegram</a><a href="https://www.instagram.com/kittosays/" target="_blank" rel="noopener">Instagram</a><a href="https://www.youtube.com/@kittosays" target="_blank" rel="noopener">YouTube</a></div></div>
</div></main>
{foot()}
<script>
const q=document.getElementById('q'),reset=document.getElementById('reset');let need='';
const norm=s=>s.toLowerCase().replace(/[^a-z0-9 ]/g,'');
function apply(){{const t=norm(q.value.trim());let any=false;
 document.querySelectorAll('.group[data-group]').forEach(g=>{{let n=0;g.querySelectorAll('.card').forEach(c=>{{const ok=(!need||c.dataset.need===need)&&(!t||t.split(' ').every(w=>c.dataset.s.includes(w)));c.style.display=ok?'':'none';if(ok)n++}});g.style.display=n?'':'none';any=any||n>0}});
 document.querySelectorAll('.need').forEach(b=>b.classList.toggle('on',b.dataset.need===need));
 reset.hidden=!need&&!t;document.getElementById('empty').style.display=any?'none':'block'}}
document.querySelectorAll('.need').forEach(b=>b.addEventListener('click',()=>{{need=need===b.dataset.need?'':b.dataset.need;apply();if(need)document.querySelector(`.group[data-group="${{need}}"]`).scrollIntoView({{behavior:'smooth',block:'start'}})}}));
q.addEventListener('input',apply);reset.addEventListener('click',()=>{{need='';q.value='';apply()}});
function jump(){{const id=decodeURIComponent(location.hash.slice(1));const el=id&&document.getElementById(id);if(el&&el.classList.contains('card')){{need='';q.value='';apply();el.querySelector('details').open=true;el.scrollIntoView({{block:'start'}});el.classList.add('flash');setTimeout(()=>el.classList.remove('flash'),2500)}}}}
addEventListener('hashchange',jump);jump();
const p=new URLSearchParams(location.search);if(p.get('q')){{q.value=p.get('q');apply()}}if(p.get('need')&&document.querySelector(`[data-need="${{p.get('need')}}"]`)){{need=p.get('need');apply()}}
</script></body></html>'''
    open(os.path.join(ROOT, "index.html"), "w", encoding="utf-8").write(home)
    # blog index
    os.makedirs(os.path.join(ROOT, "blog"), exist_ok=True)
    bi = head("Kitto's blog: the maths behind the verdicts", "Plain-English guides to credit cards, UPI and bank fees for salaried Indians, with real ₹ maths and the catches.", "/blog/", on="blog")
    bi += f'<main class="wrap"><section class="hero" style="padding-bottom:10px"><div><div class="eyebrow">Kitto\'s blog</div><h1>The maths behind the verdicts</h1><p class="lead">Credit cards, UPI and bank fees in plain English, with real ₹ examples and the catches.</p></div></section><div class="posts">{"".join(post_card(p) for p in posts)}</div></main>{foot()}</body></html>'
    open(os.path.join(ROOT, "blog", "index.html"), "w", encoding="utf-8").write(bi)
    # posts
    md = markdown.Markdown(extensions=["tables", "sane_lists"])
    for p in posts:
        body = re.sub(r"\{\{offer:([a-z0-9-]+)\}\}", lambda m: "\n\n" + card(OFFERS[m.group(1)], today, True) + "\n\n", p["body"])
        main_html = md.reset().convert(body)
        if p.get("offer"):
            main_html += card(OFFERS[p["offer"]], today, True)
        ld = json.dumps({"@context": "https://schema.org", "@type": "Article", "headline": p["title"], "description": p["description"], "datePublished": p["date"],
                         "dateModified": p.get("updated", p["date"]), "author": {"@type": "Organization", "name": "Kitto"}, "publisher": {"@type": "Organization", "name": "Kitto"},
                         "mainEntityOfPage": BASE + f'/blog/{p["slug"]}/'}, ensure_ascii=False)
        page = head(p["title"] + " | Kitto", p["description"], f'/blog/{p["slug"]}/', "article", f'<script type="application/ld+json">{ld}</script>', on="blog")
        upd = f' · Updated {fmt(p["updated"])}' if p.get("updated") else ""
        page += f'''<main class="article"><div class="crumbs"><a href="/blog/">Blog</a> / {e(p.get("tags","").split(",")[0].strip())}</div>
<h1>{e(p["title"])}</h1><p class="dek">{e(p["description"])}</p>
<div class="meta"><span>By Kitto</span><span>{fmt(p["date"])}{upd}</span><span>{p["mins"]} min read</span></div>
<div class="prose">{main_html}</div></main>{foot()}</body></html>'''
        os.makedirs(os.path.join(ROOT, "blog", p["slug"]), exist_ok=True)
        open(os.path.join(ROOT, "blog", p["slug"], "index.html"), "w", encoding="utf-8").write(page)
    # redirects, sitemap, robots
    lines = [f'/{o["id"]}  /#{o["id"]}  302' for o in data["offers"]] + ["/gpay  /#google-pay  302", "/neu  /#tata-neu  302"]
    open(os.path.join(ROOT, "_redirects"), "w").write("\n".join(lines) + "\n")
    urls = [("/", today)] + [("/blog/", posts[0]["date"] if posts else today)] + [(f'/blog/{p["slug"]}/', p.get("updated", p["date"])) for p in posts]
    open(os.path.join(ROOT, "sitemap.xml"), "w").write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(f"<url><loc>{BASE}{u}</loc><lastmod>{d}</lastmod></url>\n" for u, d in urls) + "</urlset>\n")
    open(os.path.join(ROOT, "robots.txt"), "w").write(f"User-agent: *\nAllow: /\nSitemap: {BASE}/sitemap.xml\n")
    open(os.path.join(ROOT, ".assetsignore"), "w").write("_src\nREADME.md\n.git\n")
    print("built: index, blog index,", len(posts), "posts,", len(lines), "short links")

if __name__ == "__main__":
    build()
