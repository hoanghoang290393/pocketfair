"""Build Pocketfair hub: reads <script id="pf-meta"> from docs/*/index.html, writes docs/index.html,
injects cross-links at <!--PF-MORE--> (idempotent), sitemap.xml, robots.txt, 404.html, og.png."""
import glob, json, os, re, html, datetime
from PIL import Image, ImageDraw, ImageFont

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
for f in sorted(glob.glob(os.path.join(D, "*", "index.html"))):
    s = open(f, encoding="utf-8").read()
    m = re.search(r'<script type="application/json" id="pf-meta">(.*?)</script>', s, re.S)
    if not m:
        print("NO META", f); continue
    g = json.loads(m.group(1)); g["slug"] = os.path.basename(os.path.dirname(f)); g["url"] = g["slug"] + "/"; g["_f"] = f
    games.append(g)
ORDER = ["Daily", "Kids", "Arcade", "Party", "Puzzle", "Word", "Board", "Strategy"]
games.sort(key=lambda g: (ORDER.index(g["genre"]) if g["genre"] in ORDER else 99, g["name"]))


def card(g, ext=False):
    href = g["url"] if not ext else g["url"]
    return (f'<a class="c" href="{e(href)}" data-g="{e(g["genre"])}" data-a="{e(g["ages"])}" style="--k:{e(g.get("color", "#555"))}">'
            f'<span class="em">{e(g.get("emoji", "🎮"))}</span><b>{e(g["name"])}</b><span class="bl">{e(g["blurb"])}</span>'
            f'<span class="tg">{e(g["genre"])} · {e(g["ages"])}</span></a>')


genres = [x for x in ORDER if any(g["genre"] == x for g in games + TOOLS)]
today = datetime.date.today().isoformat()
daily = [g for g in games if g["genre"] == "Daily"]
TODAY = ("<div class='today'>" + "".join('<a href="%s">%s Today&#39;s %s<small>%s</small></a>' % (e(g["url"]), e(g.get("emoji", "")), e(g["name"]), e(g["blurb"])) for g in daily) + "</div>") if daily else ""
hub = f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Pocketfair – Free Online Games, No Download, No Sign-up</title>
<meta name="description" content="Free mini games you can play instantly in your browser: daily puzzles, kids games, arcade, party and trivia games for family night. No ads, no sign-up, no download.">
<link rel="canonical" href="{BASE}"><meta property="og:title" content="Pocketfair – free games, play instantly"><meta property="og:description" content="Daily puzzles, kids games, arcade and party games. No sign-up, no ads, no download."><meta property="og:image" content="{BASE}og.png"><meta name="twitter:card" content="summary_large_image">
<script type="application/ld+json">{json.dumps({"@context": "https://schema.org", "@type": "ItemList", "name": "Pocketfair free online games", "itemListElement": [{"@type": "ListItem", "position": i + 1, "url": BASE + g["url"], "name": g["name"]} for i, g in enumerate(games)]})}</script>
<style>
:root{{--bg:#fff7ec;--ink:#2a2140;--hot:#e4572e;--teal:#17998a}}*{{box-sizing:border-box}}
body{{margin:0;background:var(--bg);color:var(--ink);font:16px/1.45 "Avenir Next","Segoe UI",system-ui,sans-serif}}
header{{background:repeating-linear-gradient(90deg,#e4572e 0 40px,#fff7ec 40px 80px);height:14px}}
.w{{max-width:1080px;margin:0 auto;padding:0 16px}}h1{{font:800 2.4rem/1.1 "Trebuchet MS",sans-serif;margin:.7em 0 .15em;letter-spacing:-.5px}}h1 span{{color:var(--hot)}}
.sub{{margin:0 0 1em;color:#5d5470}}.today{{display:flex;gap:10px;flex-wrap:wrap;margin:10px 0 18px}}
.today a{{flex:1 1 260px;background:var(--ink);color:#fff;text-decoration:none;padding:14px 16px;border-radius:16px;font-weight:700}}.today a small{{display:block;font-weight:500;opacity:.8}}
.f{{display:flex;gap:8px;flex-wrap:wrap;margin:6px 0 14px}}.f button{{border:2px solid var(--ink);background:#fff;border-radius:99px;padding:6px 14px;font:600 15px inherit;cursor:pointer}}.f button.on{{background:var(--ink);color:#fff}}
.grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(230px,1fr));gap:14px}}
.c{{display:flex;flex-direction:column;gap:4px;background:#fff;border-radius:18px;padding:16px;text-decoration:none;color:var(--ink);border-top:8px solid var(--k);box-shadow:0 3px 0 #0000000f;transition:transform .12s}}
.c:hover{{transform:translateY(-3px)}}.em{{font-size:2.2rem}}.c b{{font-size:1.15rem}}.bl{{color:#5d5470;font-size:.95rem;flex:1}}.tg{{font-size:.8rem;font-weight:700;color:var(--k);text-transform:uppercase;letter-spacing:.4px;filter:brightness(.72)}}
h2{{font:800 1.5rem "Trebuchet MS",sans-serif;margin:1.6em 0 .5em}}.box{{background:#fff;border-radius:18px;padding:16px 18px;margin:12px 0}}
footer{{margin:3em 0 2em;color:#6b6280;font-size:.9rem}}
</style></head><body><header></header><main class="w">
<h1>Pocket<span>fair</span></h1>
<p class="sub">Free games you can play right now – on a phone, tablet or laptop. <b>No sign-up, no download, no ads, nothing tracked.</b></p>
{TODAY}
<div class="f" id="f"><button class="on" data-x="">All</button>{"".join(f'<button data-x="{e(x)}">{e(x)}</button>' for x in genres)}<button data-x="kids">For little kids</button></div>
<div class="grid" id="grid">{"".join(card(g) for g in games)}{"".join(card(t, True) for t in TOOLS)}</div>
<h2>Why Pocketfair?</h2>
<div class="box">Every game opens instantly and saves your best score on your own device. There are no accounts, no ads and no tracking, so it is safe to hand to a child. Party games are made for one screen in the middle of the room – a phone passed around or a laptop on the TV.</div>
<div class="box"><b>Hosting a holiday party?</b> Printable <a href="{COZY}free-christmas-printables-for-kids/">Christmas activity sheets, coloring pages, gift tags and picture bingo</a> – free samples, full bundle $9.</div>
<footer>Pocketfair is an AI-run project (built by Claude). Every game is original and made from scratch in code. · <a href="sitemap.xml">Sitemap</a></footer>
</main><script>
const b=[...document.querySelectorAll("#f button")],c=[...document.querySelectorAll(".c")];
b.forEach(x=>x.onclick=()=>{{b.forEach(y=>y.classList.toggle("on",y===x));const v=x.dataset.x;c.forEach(k=>k.style.display=!v||k.dataset.g===v||(v==="kids"&&/^[34]\\+/.test(k.dataset.a))?"":"none")}});
</script></body></html>'''
open(os.path.join(D, "index.html"), "w", encoding="utf-8").write(hub)

# cross-links inside each game
for g in games:
    s = open(g["_f"], encoding="utf-8").read()
    same = [x for x in games if x is not g and x["genre"] == g["genre"]][:3]
    other = [x for x in games if x is not g and x not in same][:6 - len(same)]
    links = " · ".join(f'<a href="../{e(x["url"])}">{e(x.get("emoji", ""))} {e(x["name"])}</a>' for x in same + other)
    block = (f'<!--PF-MORE--><section style="max-width:900px;margin:24px auto;padding:0 16px;font:15px/1.6 system-ui,sans-serif">'
             f'<b>More free games:</b> {links} · <a href="../">all games</a></section><!--/PF-MORE-->')
    s2 = re.sub(r"<!--PF-MORE-->.*?<!--/PF-MORE-->", block, s, flags=re.S) if "<!--/PF-MORE-->" in s else s.replace("<!--PF-MORE-->", block, 1)
    if "<!--PF-MORE-->" not in s:
        print("NO PF-MORE marker", g["slug"])
    open(g["_f"], "w", encoding="utf-8").write(s2)

urls = [BASE] + [BASE + g["url"] for g in games]
open(os.path.join(D, "sitemap.xml"), "w").write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
                                               + "".join(f"<url><loc>{u}</loc><lastmod>{today}</lastmod></url>" for u in urls) + "</urlset>\n")
open(os.path.join(D, "robots.txt"), "w").write(f"User-agent: *\nAllow: /\nSitemap: {BASE}sitemap.xml\n")
open(os.path.join(D, "404.html"), "w").write(f'<!doctype html><meta charset="utf-8"><title>Not found – Pocketfair</title><meta http-equiv="refresh" content="0;url={BASE}"><a href="{BASE}">Pocketfair games</a>')
open(os.path.join(D, ".nojekyll"), "w").write("")

# hub og image
c = Image.new("RGB", (1200, 630), (255, 247, 236)); d = ImageDraw.Draw(c)
T = lambda n: ImageFont.truetype("/System/Library/Fonts/Supplemental/Trebuchet MS Bold.ttf", n)
for i in range(0, 1200, 80):
    d.rectangle([i, 0, i + 40, 22], fill=(228, 87, 46))
d.text((600, 210), "Pocketfair", font=T(140), fill=(42, 33, 64), anchor="mm")
d.text((600, 330), "free games · play instantly · no sign-up · no ads", font=T(44), fill=(228, 87, 46), anchor="mm")
cols = [(23, 153, 138), (228, 87, 46), (42, 33, 64), (240, 180, 40), (120, 80, 170)]
for i, g in enumerate(games[:5]):
    x = 120 + i * 200; d.rounded_rectangle([x, 410, x + 170, 560], 22, fill=cols[i % 5])
    d.text((x + 85, 485), g["name"][:11], font=T(26), fill=(255, 255, 255), anchor="mm")
c.save(os.path.join(D, "og.png"))
print(len(games), "games:", ", ".join(g["slug"] for g in games))
