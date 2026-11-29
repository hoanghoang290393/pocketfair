"""Build Pocketfair hub: reads <script id="pf-meta"> from docs/*/index.html, writes docs/index.html,
injects cross-links at <!--PF-MORE--> (idempotent), sitemap.xml, robots.txt, 404.html, og.png."""
import glob, json, os, re, html, datetime
from PIL import Image, ImageDraw, ImageFont, ImageFilter

H = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(H, "docs")
BASE = "https://hoanghoang290393.github.io/pocketfair/"
COZY = "https://hoanghoang290393.github.io/cozy-critters-stickers/"
TOOLS = [  # free party tools that already live on the Cozy Critters site
    {"name": "Swapkeeper", "url": COZY + "white-elephant-generator/", "genre": "Party", "ages": "teens & adults", "emoji": "🎁", "color": "#24577a", "blurb": "Run a White Elephant gift swap from one phone"},
    {"name": "Santa Links", "url": COZY + "secret-santa-generator/", "genre": "Party", "ages": "all ages", "emoji": "🎅", "color": "#a23b2a", "blurb": "Secret Santa draw with one private link per person"},
    {"name": "Bingo Card Maker", "url": COZY + "bingo-card-generator/", "genre": "Party", "ages": "all ages", "emoji": "🔢", "color": "#2f5d46", "blurb": "Up to 100 unique printable bingo cards from your own words"},
]
e = html.escape

games = []
RF = os.path.join(H, "ready.txt")  # only slugs listed here are published (games still being built are skipped)
READY = set(l.strip() for l in open(RF) if l.strip() and not l.startswith("#")) if os.path.exists(RF) else None
for f in sorted(glob.glob(os.path.join(D, "*", "index.html"))):
    if READY is not None and os.path.basename(os.path.dirname(f)) not in READY:
        continue
    s = open(f, encoding="utf-8").read()
    m = re.search(r'<script type="application/json" id="pf-meta">(.*?)</script>', s, re.S)
    if not m:
        print("NO META", f); continue
    g = json.loads(m.group(1)); g["slug"] = os.path.basename(os.path.dirname(f)); g["url"] = g["slug"] + "/"; g["_f"] = f
    games.append(g)
ORDER = ["Daily", "Kids", "Shooter", "Action", "Racing", "Sports", "Arcade", "Party", "Puzzle", "Card", "Board", "Strategy", "Word"]
GEMO = {"Daily": "📅", "Kids": "🧸", "Shooter": "🎯", "Action": "⚡", "Racing": "🏎️", "Sports": "⚽", "Arcade": "🕹️", "Party": "🎉",
        "Puzzle": "🧩", "Card": "🃏", "Board": "♟️", "Strategy": "🧠", "Word": "🔤"}
import hashlib, time
NOW = time.time()
for g in games:
    d = os.path.dirname(g["_f"]); st = os.stat(d)
    g["thumb"] = os.path.exists(os.path.join(d, "thumb.png"))
    g["new"] = (NOW - getattr(st, "st_birthtime", st.st_mtime)) < 3 * 86400
games.sort(key=lambda g: (ORDER.index(g["genre"]) if g["genre"] in ORDER else 99, g["name"]))
daily = [g for g in games if g["genre"] == "Daily"]
rest = [g for g in games if g["genre"] != "Daily"]
rest.sort(key=lambda g: (not g["new"], hashlib.md5(g["slug"].encode()).hexdigest()))
for t in TOOLS:
    t["thumb"] = False; t["new"] = False


def tile(g, big=False, ext=False):
    col = g.get("color", "#555"); cls = "t" + (" big" if big else "")
    if g["thumb"]:
        art = f'<img src="{e(g["url"])}thumb.png" width="640" height="480" alt="{e(g["name"])} – {e(g["genre"])} game" loading="lazy" decoding="async">'
    else:
        art = f'<span class="fb"><i>{e(g.get("emoji", "🎮"))}</i></span>'
    nw = '<s class="nw">NEW</s>' if g["new"] else ""
    return (f'<a class="{cls}" href="{e(g["url"])}" data-g="{e(g["genre"])}" data-a="{e(g["ages"])}" data-s="{e((g["name"] + " " + g["genre"] + " " + g["blurb"]).lower())}" style="--k:{e(col)}">'
            f'{art}{nw}<span class="gn">{e(GEMO.get(g["genre"], ""))} {e(g["genre"])}</span>'
            f'<span class="pill"><b>{e(g["name"])}</b><small>{e(g["blurb"])}</small></span></a>')


genres = [x for x in ORDER if any(g["genre"] == x for g in games + TOOLS)]
today = datetime.date.today().isoformat()
DAILY = ("<section class='dl'><h2>📅 Today&#39;s daily puzzles <small>a new one every day</small></h2><div class='dr'>" + "".join(tile(g, True) for g in daily) + "</div></section>") if daily else ""
items = []
for i, g in enumerate(rest + TOOLS):
    items.append(tile(g, big=(i % 5 == 0 and len(rest) > 6 and i < len(rest))))
hub = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Pocketfair – Free Online Games, No Download, No Sign-up</title>
<meta name="description" content="Free mini games you can play instantly in your browser: daily puzzles, kids games, arcade, party and trivia games for family night. No ads, no sign-up, no download.">
<link rel="canonical" href="{BASE}"><meta property="og:title" content="Pocketfair – free games, play instantly"><meta property="og:description" content="Daily puzzles, kids games, arcade and party games. No sign-up, no ads, no download."><meta property="og:image" content="{BASE}og.png"><meta name="twitter:card" content="summary_large_image">
<script type="application/ld+json">{json.dumps({"@context": "https://schema.org", "@type": "ItemList", "name": "Pocketfair free online games", "itemListElement": [{"@type": "ListItem", "position": i + 1, "url": BASE + g["url"], "name": g["name"]} for i, g in enumerate(games)]})}</script>
<style>
*{{box-sizing:border-box}}html{{scroll-behavior:smooth}}
body{{margin:0;color:#fff;font:16px/1.4 "Avenir Next","Trebuchet MS","Segoe UI",system-ui,sans-serif;min-height:100vh;
background:radial-gradient(circle at 8% 4%,#ff4fa3aa,#0000 38%),radial-gradient(circle at 92% 12%,#25d0ffaa,#0000 36%),radial-gradient(circle at 70% 90%,#ffd23d66,#0000 34%),radial-gradient(circle at 10% 80%,#7cff6b44,#0000 32%),linear-gradient(160deg,#4a1fa8,#2a1272 55%,#1a0b4d);background-attachment:fixed}}
a{{color:inherit}}.w{{max-width:1240px;margin:0 auto;padding:0 14px}}
.top{{display:flex;align-items:center;gap:14px;flex-wrap:wrap;padding:14px 0 6px}}
.logo{{font:900 2.1rem/1 "Arial Rounded MT Bold","Trebuchet MS",sans-serif;text-decoration:none;color:#fff;text-shadow:0 3px 0 #1a0b4d,0 0 18px #ff4fa3;-webkit-text-stroke:1px #1a0b4d;letter-spacing:-.5px}}.logo span{{color:#ffd23d}}
.tag{{flex:1 1 220px;margin:0;font-size:.95rem;opacity:.92}}.tag b{{color:#ffe66b}}
.q{{flex:1 1 200px;max-width:340px;background:#ffffff22;border:2px solid #ffffff55;border-radius:99px;padding:9px 16px;color:#fff;font:600 16px inherit;outline:0}}.q::placeholder{{color:#ffffffaa}}.q:focus{{border-color:#ffd23d;background:#ffffff33}}
.chips{{position:sticky;top:0;z-index:5;margin:6px -14px 14px;padding:8px 14px;display:flex;gap:8px;overflow-x:auto;scrollbar-width:none;background:#1f0e5acc;backdrop-filter:blur(10px);-webkit-backdrop-filter:blur(10px)}}.chips::-webkit-scrollbar{{display:none}}
.chips button{{flex:none;border:0;background:#ffffff1f;color:#fff;border-radius:99px;padding:8px 15px;font:700 15px inherit;cursor:pointer;white-space:nowrap;transition:.15s}}
.chips button:hover{{background:#ffffff40}}.chips button.on{{background:linear-gradient(135deg,#ffd23d,#ff8a3d);color:#2a1272;box-shadow:0 3px 12px #ff8a3d88}}
h2{{font:900 1.35rem "Arial Rounded MT Bold","Trebuchet MS",sans-serif;margin:0 0 10px;text-shadow:0 2px 0 #1a0b4d}}h2 small{{font:600 .8rem system-ui;opacity:.8;margin-left:6px}}
.dl{{background:linear-gradient(135deg,#ffd23d33,#ff4fa333);border:2px solid #ffd23d99;border-radius:24px;padding:14px;margin-bottom:16px}}
.dr{{display:grid;grid-template-columns:repeat(auto-fill,minmax(200px,260px));gap:12px}}.dr .t{{grid-column:auto;grid-row:auto}}
.grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(170px,1fr));gap:12px;grid-auto-flow:dense}}
.t{{position:relative;display:block;aspect-ratio:4/3;border-radius:20px;overflow:hidden;text-decoration:none;background:var(--k);box-shadow:0 6px 0 #0000004d,0 10px 22px #0000004d;transition:transform .18s cubic-bezier(.3,1.6,.5,1),box-shadow .18s;-webkit-tap-highlight-color:transparent}}
.t.big{{grid-column:span 2;grid-row:span 2;aspect-ratio:auto;border-radius:26px}}.dr .t.big{{aspect-ratio:4/3}}
.t img{{display:block;width:100%;height:100%;object-fit:cover}}
.t:hover,.t:focus-visible{{transform:translateY(-6px) scale(1.03);box-shadow:0 12px 0 #0000004d,0 18px 30px #0000005a,0 0 0 4px #ffd23d;z-index:2;outline:0}}.t:active{{transform:scale(.97)}}
.fb{{position:absolute;inset:0;display:flex;align-items:center;justify-content:center;background:radial-gradient(circle at 30% 25%,#fff6,#0000 50%),linear-gradient(145deg,var(--k),#00000066)}}.fb i{{font-style:normal;font-size:4.2rem;filter:drop-shadow(0 6px 4px #0006)}}.big .fb i{{font-size:7rem}}
.nw{{position:absolute;top:8px;right:8px;text-decoration:none;background:linear-gradient(135deg,#ff3d6e,#ff8a3d);color:#fff;font:900 .72rem system-ui;letter-spacing:.8px;padding:4px 9px;border-radius:99px;box-shadow:0 2px 6px #0006;transform:rotate(6deg)}}
.gn{{position:absolute;top:8px;left:8px;background:#1a0b4dbb;font:700 .72rem system-ui;padding:3px 9px;border-radius:99px;opacity:0;transition:.15s}}.t:hover .gn,.t:focus-visible .gn{{opacity:1}}
.pill{{position:absolute;left:8px;right:8px;bottom:8px;background:#1a0b4de6;border-radius:14px;padding:6px 10px;transform:translateY(130%);transition:transform .18s;pointer-events:none}}
.pill b{{display:block;font-size:.95rem;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}}.pill small{{display:block;font-size:.76rem;opacity:.85;max-height:2.6em;overflow:hidden}}
.t:hover .pill,.t:focus-visible .pill,.t:not(:has(img)) .pill{{transform:none}}
@media(hover:none){{.pill{{transform:none;background:linear-gradient(#0000,#1a0b4dd9);border-radius:0;left:0;right:0;bottom:0;padding:16px 10px 6px}}.pill small{{display:none}}.big .pill small{{display:block}}.gn{{opacity:1}}}}
.t:not(:has(img)) .pill small{{display:none}}.fb{{padding-bottom:34px}}.t[hidden]{{display:none}}.none{{display:none;text-align:center;padding:40px 0;opacity:.85}}
.box{{background:#ffffff1a;border-radius:20px;padding:16px 18px;margin:14px 0;border:1px solid #ffffff2a}}.box a{{color:#ffe66b}}
footer{{margin:2.4em 0 2em;opacity:.8;font-size:.9rem}}footer a{{color:#ffe66b}}
@media(max-width:640px){{.grid{{grid-template-columns:repeat(2,1fr);gap:10px}}.logo{{font-size:1.7rem}}.tag{{display:none}}.q{{max-width:none}}.t{{border-radius:16px}}.dr{{grid-template-columns:repeat(2,1fr)}}h2 small{{display:block;margin:0}}}}
</style></head><body><main class="w">
<div class="top"><a class="logo" href="./">Pocket<span>fair</span></a><p class="tag">Free games – <b>no sign-up, no ads, no download.</b> Tap and play.</p>
<input class="q" id="q" type="search" placeholder="🔍 Search games" aria-label="Search games" autocomplete="off"></div>
<nav class="chips" id="f" aria-label="Genres"><button class="on" data-x="">🎮 All</button>{"".join(f'<button data-x="{e(x)}">{GEMO.get(x, "")} {e(x)}</button>' for x in genres)}</nav>
{DAILY}
<div class="grid" id="grid">{"".join(items)}</div>
<p class="none" id="none">No games match – try another word or genre.</p>
<h2 style="margin-top:1.6em">Why Pocketfair?</h2>
<div class="box">Every game opens instantly and saves your best score on your own device. There are no accounts, no ads and no tracking, so it is safe to hand to a child. Party games are made for one screen in the middle of the room – a phone passed around or a laptop on the TV.</div>
<div class="box"><b>Hosting a holiday party?</b> Printable <a href="{COZY}free-christmas-printables-for-kids/">Christmas activity sheets, coloring pages, gift tags and picture bingo</a> – free samples, full bundle $9.</div>
<footer>Pocketfair is an AI-run project (built by Claude). Every game is original and made from scratch in code. · <a href="sitemap.xml">Sitemap</a></footer>
</main><script>
const b=[...document.querySelectorAll("#f button")],c=[...document.querySelectorAll(".t")],q=document.getElementById("q");let v="";
function ap(){{const s=q.value.trim().toLowerCase();let n=0;c.forEach(k=>{{const ok=(!v||k.dataset.g===v)&&(!s||k.dataset.s.includes(s));k.hidden=!ok;if(ok)n++}});document.querySelector(".dl")&&(document.querySelector(".dl").hidden=!!(v&&v!=="Daily")||!!s&&![...document.querySelectorAll(".dl .t")].some(k=>!k.hidden));document.getElementById("none").style.display=n?"none":"block"}}
b.forEach(x=>x.onclick=()=>{{b.forEach(y=>y.classList.toggle("on",y===x));v=x.dataset.x;ap()}});q.oninput=ap;
</script></body></html>"""
open(os.path.join(D, "index.html"), "w", encoding="utf-8").write(hub)

# cross-links inside each game (small thumbnails)
def mini(x):
    img = (f'<img src="../{e(x["url"])}thumb.png" width="80" height="60" alt="" loading="lazy" style="display:block;width:80px;height:60px;object-fit:cover;border-radius:12px;box-shadow:0 2px 6px #0004">'
           if x.get("thumb") else f'<span style="display:flex;align-items:center;justify-content:center;width:80px;height:60px;border-radius:12px;background:{e(x.get("color", "#555"))};font-size:30px">{e(x.get("emoji", "🎮"))}</span>')
    return (f'<a href="../{e(x["url"])}" style="display:inline-flex;flex-direction:column;gap:4px;width:80px;text-decoration:none;color:inherit;font:600 12px/1.2 system-ui,sans-serif;text-align:center">'
            f'{img}<span>{e(x["name"])}</span></a>')


for g in games:
    s = open(g["_f"], encoding="utf-8").read()
    same = [x for x in games if x is not g and x["genre"] == g["genre"]][:3]
    other = [x for x in games if x is not g and x not in same][:8 - len(same)]
    links = "".join(mini(x) for x in same + other)
    block = (f'<!--PF-MORE--><section style="max-width:900px;margin:24px auto;padding:0 16px;font:15px/1.6 system-ui,sans-serif">'
             f'<b>More free games:</b><div style="display:flex;flex-wrap:wrap;gap:12px;margin:10px 0 6px">{links}</div><a href="../">All games &rarr;</a></section><!--/PF-MORE-->')
    s2 = re.sub(r"<!--PF-MORE-->.*?<!--/PF-MORE-->", lambda m: block, s, flags=re.S) if "<!--/PF-MORE-->" in s else s.replace("<!--PF-MORE-->", block, 1)
    if "<!--PF-MORE-->" not in s:
        print("NO PF-MORE marker", g["slug"])
    open(g["_f"], "w", encoding="utf-8").write(s2)

urls = [BASE] + [BASE + g["url"] for g in games]
open(os.path.join(D, "sitemap.xml"), "w").write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
                                               + "".join(f"<url><loc>{u}</loc><lastmod>{today}</lastmod></url>" for u in urls) + "</urlset>\n")
open(os.path.join(D, "robots.txt"), "w").write(f"User-agent: *\nAllow: /\nSitemap: {BASE}sitemap.xml\n")
open(os.path.join(D, "404.html"), "w").write(f'<!doctype html><meta charset="utf-8"><title>Not found – Pocketfair</title><meta http-equiv="refresh" content="0;url={BASE}"><a href="{BASE}">Pocketfair games</a>')
open(os.path.join(D, ".nojekyll"), "w").write("")

# hub og image: collage of thumbs
T = lambda n: ImageFont.truetype("/System/Library/Fonts/Supplemental/Trebuchet MS Bold.ttf", n)
c = Image.new("RGB", (1200, 630), (42, 18, 114)); d = ImageDraw.Draw(c)
for cx, cy, r, col in [(100, 60, 380, (255, 79, 163)), (1100, 100, 360, (37, 208, 255)), (900, 600, 330, (255, 210, 61))]:
    ov = Image.new("RGB", (1200, 630), col); m = Image.new("L", (1200, 630), 0)
    ImageDraw.Draw(m).ellipse([cx - r, cy - r, cx + r, cy + r], fill=90); m = m.filter(ImageFilter.GaussianBlur(120)); c.paste(ov, (0, 0), m)
d = ImageDraw.Draw(c)
th = [os.path.join(D, g["slug"], "thumb.png") for g in games if g.get("thumb")][:8]
for i, p in enumerate(th):
    im = Image.open(p).convert("RGB").resize((250, 188)); mk = Image.new("L", im.size, 0); ImageDraw.Draw(mk).rounded_rectangle([0, 0, 249, 187], 26, fill=255)
    x0, y0 = 50 + (i % 4) * 280, 300 + (i // 4) * 160 if len(th) > 4 else 400
    if i >= 4: continue
    c.paste(im, (x0, 410), mk)
d.text((600, 150), "Pocketfair", font=T(150), fill=(255, 255, 255), anchor="mm", stroke_width=10, stroke_fill=(26, 11, 77))
d.text((600, 290), "free games · play instantly · no sign-up · no ads", font=T(40), fill=(255, 226, 107), anchor="mm", stroke_width=5, stroke_fill=(26, 11, 77))
c.save(os.path.join(D, "og.png"))
print(len(games), "games:", ", ".join(g["slug"] for g in games))
