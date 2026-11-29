"""Build Pocketfair hub: reads <script id="pf-meta"> from docs/*/index.html, writes docs/index.html,
injects cross-links at <!--PF-MORE--> (idempotent), sitemap.xml, robots.txt, 404.html, og.png."""
import glob, json, os, re, html, datetime
from PIL import Image, ImageDraw, ImageFont, ImageFilter

H = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(H, "docs")
BASE = "https://play.macappkit.com/"
COZY = "https://cozy.macappkit.com/"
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


# ---------------------------------------------------------------- design (v2 arcade look)
import random
GEMO.update({"Shooter": "🔫", "Card": "🃏", "Board": "♟️", "Strategy": "🧠"})
CATS = [  # (row title, emoji, tagline, genres)
    ("Shooting", "🔫", "Aim, blast and pop", ["Shooter"]), ("Racing", "🏎️", "Pedal to the metal", ["Racing"]),
    ("Sports", "⚽", "Score the winning point", ["Sports"]), ("Action", "⚡", "Fast fingers only", ["Action"]),
    ("Arcade", "🕹️", "One more try!", ["Arcade"]), ("Puzzle", "🧩", "Think it through", ["Puzzle"]),
    ("Cards & Board", "🃏", "Table classics", ["Card", "Board"]), ("Strategy", "♟️", "Outsmart the computer", ["Strategy"]),
    ("For little kids", "🧸", "Big buttons, zero stress", ["Kids"]), ("Party", "🎉", "Pass the phone around", ["Party"]),
    ("Word games", "🔤", "Letters and lightbulbs", ["Word"]),
]
known = {x for c in CATS for x in c[3]} | {"Daily"}
for x in sorted({g["genre"] for g in games + TOOLS} - known):
    CATS.append((x, GEMO.get(x, "🎮"), "More fun", [x]))
hh = lambda s: int(hashlib.md5(s.encode()).hexdigest(), 16)
newest = sorted([g for g in games if g["new"]], key=lambda g: -os.stat(os.path.dirname(g["_f"])).st_ctime)[:10]
for g in games:
    g["new"] = g in newest
    g["hot"] = (not g["new"]) and g["thumb"] and hh(g["slug"]) % 5 == 0 and g["genre"] != "Daily"
N = len(games); today = datetime.date.today().isoformat()
OFF_URL = "https://buy.polar.sh/polar_cl_KalBanEho5opD2IwXpJfyTP8Qyyazq9SGdwrw0wUbmr"
OFFLINE = (f'<a href="{OFF_URL}" rel="noopener" style="display:flex;flex-wrap:wrap;align-items:center;gap:10px 14px;box-sizing:border-box;width:calc(100% - 28px);max-width:1100px;margin:18px auto 0;padding:14px 18px;border-radius:18px;background:linear-gradient(90deg,#ffd84a,#ff9f43);color:#2a1600;text-decoration:none;font-weight:800;box-shadow:0 6px 0 #b8641a">'
           f'<span style="font-size:30px">💾</span><span style="flex:1 1 190px">Play with no internet: download all {N} games in one ZIP<br><small style="font-weight:600;opacity:.8">Plane, classroom, laptop with no Wi-Fi. Unzip, open index.html, play. One-time $2.</small></span>'
           '<span style="background:#2a1600;color:#ffd84a;padding:9px 14px;border-radius:12px;white-space:nowrap">GET THE PACK ›</span></a>')

def tile(g, grid=False, eager=False):
    k = e(g.get("color", "#555"))
    if g["thumb"]:
        art = f'<img src="{e(g["url"])}thumb.png" width="640" height="480" alt="{e(g["name"])} – free {e(g["genre"])} game" loading="{"eager" if eager else "lazy"}" decoding="async">'
    else:
        art = f'<span class="fb"><i>{e(g.get("emoji", "🎮"))}</i></span>'
    rb = '<i class="rb n">NEW</i>' if g["new"] else ('<i class="rb h">HOT</i>' if g.get("hot") else "")
    ext = ' rel="noopener"' if g["url"].startswith("http") else ""
    data = f' data-g="{e(g["genre"])}" data-s="{e((g["name"] + " " + g["genre"] + " " + g["blurb"]).lower())}"' if grid else ""
    sm = f'<small>{e(g["blurb"])}</small>' if grid else ""
    return (f'<a class="t" href="{e(g["url"])}"{ext}{data} style="--k:{k}"><span class="ph">{art}{rb}<span class="pl">▶</span></span>'
            f'<b>{e(g["name"])}</b><em>{GEMO.get(g["genre"], "")} {e(g["genre"])} · {e(g["ages"])}</em>{sm}</a>')

def rail(title, emo, tag, tiles, genre="", cls=""):
    more = f'<button class="all" data-x="{e(genre)}">See all</button>' if genre else ""
    return (f'<section class="row {cls}"><div class="rh"><h2><i>{emo}</i> {e(title)} <small>{e(tag)}</small></h2>{more}'
            f'<span class="ar"><button aria-label="Scroll left" data-d="-1">‹</button><button aria-label="Scroll right" data-d="1">›</button></span></div>'
            f'<div class="rail">{"".join(tiles)}</div></section>')

HERO_G = ["Shooter", "Racing", "Sports", "Action", "Arcade", "Puzzle", "Kids", "Party", "Strategy"]
hero = []
for hg in HERO_G:
    c = sorted([g for g in games if g["genre"] == hg and g["thumb"]], key=lambda g: hh(g["slug"] + "h"))
    if c: hero.append(c[0])
hero = hero[:6]
if len(hero) < 3:
    hero += [g for g in games if g["thumb"] and g not in hero][:3 - len(hero)]
slides = []
for i, g in enumerate(hero):
    k = e(g.get("color", "#555")); u = e(g["url"]); th = f'{u}thumb.png'
    slides.append(
        f'<article class="sl" style="--k:{k}"><img class="bgi" src="{th}" alt="" width="640" height="480" loading="lazy" decoding="async">'
        f'<a class="fr" href="{u}" tabindex="-1" aria-hidden="true"><img src="{th}" width="640" height="480" alt="{e(g["name"])} – free {e(g["genre"])} game" loading="{"eager" if i == 0 else "lazy"}"{" fetchpriority=high" if i == 0 else ""} decoding="async"></a>'
        f'<div class="tx"><span class="chip">{GEMO.get(g["genre"], "")} {e(g["genre"])} · {e(g["ages"])}</span><h2>{e(g["name"])}</h2><p>{e(g["blurb"])}</p>'
        f'<a class="btn" href="{u}">▶ PLAY NOW</a></div></article>')
DOTS = "".join('<button aria-label="Slide %d"></button>' % (i + 1) for i in range(len(slides)))
HERO = (f'<section class="hero" aria-label="Featured games"><div class="hs" id="hs">{"".join(slides)}</div>'
        f'<div class="dots" id="dots">{DOTS}</div></section>') if slides else ""

daily = [g for g in games if g["genre"] == "Daily"]
dtxt = datetime.date.today().strftime("%A, %b %-d")
DAILY = (f'<section class="row dly"><div class="rh"><h2><i>📅</i> Today&#39;s daily puzzles <small>{dtxt} · fresh every day</small></h2></div>'
         f'<div class="rail">{"".join(tile(g) for g in daily)}</div></section>') if daily else ""
hot = [g for g in games if g.get("hot")][:12] or [g for g in games if g["thumb"] and g["genre"] != "Daily"][:8]
ROWS = rail("Hot right now", "🔥", "players' favourites", [tile(g) for g in hot], cls="hotr") if hot else ""
for title, emo, tag, gl in CATS:
    ts = [g for g in games + TOOLS if g["genre"] in gl and g["genre"] != "Daily"]
    ts.sort(key=lambda g: (not g["new"], hh(g["slug"] if "slug" in g else g["name"])))
    if ts: ROWS += rail(title, emo, tag, [tile(g) for g in ts], gl[0])

rest = [g for g in games if g["genre"] != "Daily"]
rest.sort(key=lambda g: (ORDER.index(g["genre"]) if g["genre"] in ORDER else 99, g["name"]))
GRID = "".join(tile(g, grid=True) for g in daily + rest + TOOLS)
genres = [x for x in ORDER if any(g["genre"] == x for g in games + TOOLS)] + sorted({g["genre"] for g in games + TOOLS} - set(ORDER))

SYMBOL = """<svg width="0" height="0" style="position:absolute" aria-hidden="true"><defs>
<linearGradient id="mg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ff8fcb"/><stop offset="1" stop-color="#ff3d8e"/></linearGradient>
<symbol id="mas" viewBox="0 0 120 100"><g stroke="#1a0b4d" stroke-width="4" stroke-linejoin="round" stroke-linecap="round">
<path d="M20 34 L26 6 L50 24Z" fill="#ffd23d"/><path d="M100 34 L94 6 L70 24Z" fill="#ffd23d"/>
<path d="M22 32Q22 22 34 22H86Q98 22 98 32V62Q98 92 82 92Q72 92 68 80H52Q48 92 38 92Q22 92 22 62Z" fill="url(#mg)"/>
<path d="M30 30H90" stroke="#fff" stroke-opacity=".55" stroke-width="5" fill="none"/>
<circle cx="45" cy="50" r="11" fill="#fff"/><circle cx="75" cy="50" r="11" fill="#fff"/>
<circle cx="47" cy="52" r="5.5" fill="#1a0b4d" stroke="none"/><circle cx="77" cy="52" r="5.5" fill="#1a0b4d" stroke="none"/>
<circle cx="49" cy="49.5" r="2" fill="#fff" stroke="none"/><circle cx="79" cy="49.5" r="2" fill="#fff" stroke="none"/>
<path d="M52 66Q60 75 68 66" fill="#fff" stroke-width="3.5"/>
<path d="M28 70h14M35 63v14" stroke="#25d0ff" stroke-width="5.5"/>
<circle cx="84" cy="72" r="4.5" fill="#ffd23d" stroke-width="2.5"/><circle cx="93" cy="65" r="4.5" fill="#7cff6b" stroke-width="2.5"/></g>
<circle cx="35" cy="60" r="0" /></symbol></defs></svg>"""
LOGO = '<svg class="mas" viewBox="0 0 120 100" aria-hidden="true"><use href="#mas"/></svg>'

random.seed(7)
PART = "".join(
    f'<i style="left:{random.randint(0, 98)}%;--s:{random.randint(14, 34)}px;--d:{random.randint(16, 34)}s;--w:-{random.randint(0, 30)}s;--c:{random.choice(["#ff4fa3", "#25d0ff", "#ffd23d", "#7cff6b", "#b58cff"])};--r:{random.randint(-200, 200)}deg" class="p{n % 4}"></i>'
    for n in range(16))

CSS = r"""
*{box-sizing:border-box;-webkit-tap-highlight-color:transparent}html{scroll-behavior:smooth;-webkit-text-size-adjust:100%}
:root{--f:ui-rounded,"SF Pro Rounded","Arial Rounded MT Bold","Trebuchet MS",system-ui,sans-serif;--ink:#1a0b4d;--gold:#ffd23d}
body{margin:0;color:#fff;font:16px/1.4 system-ui,-apple-system,"Segoe UI",sans-serif;min-height:100vh;overflow-x:hidden;background:#2a1272}
.bgl{position:fixed;inset:0;z-index:-2;background:radial-gradient(circle at 8% 4%,#ff4fa3aa,#0000 38%),radial-gradient(circle at 92% 12%,#25d0ffaa,#0000 36%),radial-gradient(circle at 70% 95%,#ffd23d55,#0000 34%),linear-gradient(165deg,#4a1fa8,#2a1272 55%,#1a0b4d)}
.bgl:after{content:"";position:absolute;inset:0;background:repeating-linear-gradient(115deg,#ffffff08 0 28px,#0000 28px 56px)}
.pt{position:fixed;inset:0;z-index:-1;overflow:hidden;pointer-events:none}
.pt i{position:absolute;bottom:-60px;width:var(--s);height:var(--s);background:var(--c);opacity:.28;animation:fl var(--d) linear var(--w) infinite;will-change:transform}
.p0{border-radius:50%}.p1{border-radius:4px}.p2{clip-path:polygon(50% 0,100% 100%,0 100%)}.p3{clip-path:polygon(50% 0,62% 36%,100% 38%,70% 60%,80% 100%,50% 76%,20% 100%,30% 60%,0 38%,38% 36%)}
@keyframes fl{to{transform:translateY(-120vh) rotate(var(--r))}}
a{color:inherit}.w{max-width:1240px;margin:0 auto;padding:0 14px}
.top{display:flex;align-items:center;gap:10px;padding:12px 0 8px}
.brand{display:flex;align-items:center;gap:8px;text-decoration:none}.mas{width:54px;height:45px;filter:drop-shadow(0 4px 0 #1a0b4d88);animation:bob 3.2s ease-in-out infinite}
@keyframes bob{50%{transform:translateY(-3px) rotate(-3deg)}}
.wm{font:900 2rem/1 var(--f);letter-spacing:-.5px;color:#fff;paint-order:stroke fill;-webkit-text-stroke:7px var(--ink);text-shadow:0 5px 0 var(--ink),0 0 22px #ff4fa3}.wm span{color:var(--gold)}
.cnt{margin-left:auto;display:flex;align-items:center;gap:6px;background:#0000004d;border:2px solid #ffffff40;border-radius:99px;padding:6px 12px;font:800 .85rem var(--f);white-space:nowrap}.cnt b{color:#7cff6b;font-size:1.05rem}
.btn{display:inline-flex;align-items:center;justify-content:center;gap:8px;text-decoration:none;font:900 1.1rem/1 var(--f);letter-spacing:.5px;color:#4a2300;padding:15px 26px;border-radius:18px;border:0;cursor:pointer;
background:linear-gradient(#fff08a,#ffc21a 55%,#ff9d00);box-shadow:inset 0 2px 0 #fffc,inset 0 -3px 0 #c8680044,0 6px 0 #b45f00,0 10px 16px #0006;text-shadow:0 1px 0 #fff9;transition:transform .08s,box-shadow .08s}
.btn:active{transform:translateY(5px);box-shadow:inset 0 2px 0 #fffc,0 1px 0 #b45f00,0 3px 6px #0006}
.hero{margin:6px 0 4px}.hs{display:flex;gap:12px;overflow-x:auto;scroll-snap-type:x mandatory;scrollbar-width:none;padding:6px 14px 10px;margin:0 -14px;scroll-padding-left:14px;overscroll-behavior-x:contain}.hs::-webkit-scrollbar{display:none}
.sl{position:relative;flex:0 0 88%;scroll-snap-align:start;border-radius:26px;overflow:hidden;background:linear-gradient(150deg,var(--k),#1a0b4d);border:3px solid #ffffff55;box-shadow:0 8px 0 #0004,0 16px 30px #0006;display:flex;flex-direction:column}
.bgi{display:none}.fr{display:block;aspect-ratio:4/3;position:relative}.fr img{display:block;width:100%;height:100%;object-fit:cover}.fr:after{content:"";position:absolute;inset:auto 0 0;height:40%;background:linear-gradient(#0000,#1a0b4dcc)}
.tx{padding:2px 16px 16px;margin-top:-34px;position:relative;z-index:1;display:flex;flex-direction:column;gap:6px;align-items:flex-start}
.tx h2{font:900 1.7rem/1.05 var(--f);margin:0;text-shadow:0 3px 0 var(--ink),0 0 14px #0008;-webkit-text-stroke:0}.tx p{margin:0;font-size:.92rem;opacity:.95;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}.tx .btn{margin-top:6px;padding:13px 24px}
.chip{background:#1a0b4dcc;border:1px solid #ffffff44;border-radius:99px;padding:3px 10px;font:800 .72rem var(--f);letter-spacing:.3px}
.dots{display:flex;justify-content:center;gap:8px;margin-top:2px}.dots button{width:10px;height:10px;border-radius:99px;border:0;padding:0;background:#ffffff55;transition:.25s}.dots button.on{width:28px;background:var(--gold);box-shadow:0 0 10px var(--gold)}
.trust{display:flex;gap:8px;overflow-x:auto;scrollbar-width:none;margin:10px -14px 4px;padding:2px 14px 6px}.trust::-webkit-scrollbar{display:none}
.trust span{flex:none;background:#ffffff1c;border:1.5px solid #ffffff30;border-radius:14px;padding:7px 12px;font:800 .8rem var(--f);white-space:nowrap}
.row{margin:18px 0 6px}.rh{display:flex;align-items:center;gap:8px;margin-bottom:2px}
h2{font:900 1.3rem/1.1 var(--f);margin:0;text-shadow:0 3px 0 var(--ink)}h2 i{font-style:normal;display:inline-block;filter:drop-shadow(0 2px 0 #0006)}h2 small{display:block;font:700 .74rem system-ui;opacity:.78;text-shadow:none;margin-top:3px}
.all{margin-left:auto;border:0;background:#ffffff26;color:#fff;font:800 .8rem var(--f);padding:7px 13px;border-radius:99px;cursor:pointer}.all:active{background:#ffffff55}
.ar{display:none;gap:6px}.rh .all+.ar,.rh h2+.ar{margin-left:8px}.ar button{width:34px;height:34px;border-radius:50%;border:0;background:#ffffff26;color:#fff;font:900 1.3rem/1 var(--f);cursor:pointer}.ar button:hover{background:var(--gold);color:var(--ink)}
@media(hover:hover) and (min-width:700px){.ar{display:flex}}
.rail{display:flex;gap:12px;overflow-x:auto;scroll-snap-type:x proximity;scrollbar-width:none;margin:0 -14px;padding:14px 14px 18px;scroll-padding-left:14px;overscroll-behavior-x:contain}.rail::-webkit-scrollbar{display:none}
.t{position:relative;flex:0 0 172px;scroll-snap-align:start;display:flex;flex-direction:column;gap:3px;text-decoration:none;transition:transform .2s cubic-bezier(.3,1.6,.5,1)}
.ph{position:relative;display:block;aspect-ratio:4/3;border-radius:20px;overflow:hidden;background:var(--k);border:3px solid #ffffff4d;box-shadow:0 5px 0 #0000004d,0 10px 18px #0004;transition:box-shadow .2s,border-color .2s}
.ph img{display:block;width:100%;height:100%;object-fit:cover}
.pl{position:absolute;right:8px;bottom:8px;width:34px;height:34px;border-radius:50%;display:flex;align-items:center;justify-content:center;font-size:.8rem;padding-left:2px;color:#4a2300;background:linear-gradient(#fff08a,#ffb020);box-shadow:0 3px 0 #b45f00,0 4px 8px #0006;opacity:0;transform:scale(.6);transition:.18s}
.t b{font:900 .95rem/1.15 var(--f);margin-top:5px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;text-shadow:0 2px 0 #1a0b4d99}.t em{font:700 .7rem system-ui;font-style:normal;opacity:.78;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}.t small{display:none}
@media(hover:hover){.t:hover{transform:translateY(-8px) rotate(-1.4deg) scale(1.04);z-index:2}.t:hover .ph{border-color:var(--gold);box-shadow:0 8px 0 #0004,0 0 0 3px #ffd23d66,0 0 30px var(--k)}.t:hover .pl{opacity:1;transform:none}}
.t:focus-visible{outline:0}.t:focus-visible .ph{border-color:var(--gold);box-shadow:0 0 0 4px var(--gold)}.t:active{transform:scale(.95)}.t:active .ph{box-shadow:0 1px 0 #0004}
.rb{position:absolute;top:9px;left:-4px;font:900 .68rem var(--f);font-style:normal;letter-spacing:1px;padding:3px 10px 3px 9px;color:#fff;border-radius:0 8px 8px 0;box-shadow:0 3px 6px #0006;text-shadow:0 1px 0 #0005}
.rb.n{background:linear-gradient(135deg,#ff3d6e,#ff8a3d)}.rb.h{background:linear-gradient(135deg,#ff7a00,#ffcf1a);color:#5a2400;text-shadow:none}
.fb{position:absolute;inset:0;display:flex;align-items:center;justify-content:center;background:radial-gradient(circle at 30% 25%,#fff6,#0000 50%),linear-gradient(145deg,var(--k),#00000066)}.fb i{font-style:normal;font-size:3.6rem;filter:drop-shadow(0 6px 4px #0006)}
.dly{background:linear-gradient(135deg,#ffd23d33,#ff4fa322);border:2px solid #ffd23daa;border-radius:26px;padding:12px 14px 0;box-shadow:inset 0 0 40px #ffd23d22}.dly .rail{margin:0 -14px;padding-top:10px}.dly .t{flex-basis:210px}
.hotr h2 i{animation:fire 1.2s ease-in-out infinite alternate}@keyframes fire{to{transform:scale(1.2) rotate(-8deg)}}
.hs-all{margin-top:30px}.bar{position:sticky;top:0;z-index:20;margin:0 -14px 14px;padding:10px 14px 8px;background:#24106bf2;border-bottom:2px solid #ffffff22;box-shadow:0 8px 14px #0004}
.q{width:100%;background:#00000040;border:2px solid #ffffff44;border-radius:99px;padding:10px 18px;color:#fff;font:700 16px var(--f);outline:0;margin-bottom:8px}.q::placeholder{color:#ffffffaa}.q:focus{border-color:var(--gold)}
.chips{display:flex;gap:8px;overflow-x:auto;scrollbar-width:none}.chips::-webkit-scrollbar{display:none}
.chips button{flex:none;border:0;background:#ffffff22;color:#fff;border-radius:99px;padding:8px 14px;font:800 .85rem var(--f);cursor:pointer;white-space:nowrap}
.chips button.on{background:linear-gradient(#fff08a,#ffa800);color:#4a2300;box-shadow:0 3px 0 #b45f00}
.grid{display:grid;grid-template-columns:repeat(2,1fr);gap:16px 12px;padding:6px 0}.grid .t{flex:none}.t[hidden]{display:none}
.none{display:none;text-align:center;padding:40px 0;opacity:.85}
.ft{margin:44px -14px 0;padding:26px 14px 34px;background:linear-gradient(#0000,#12073a 40%);text-align:center}
.shop{display:flex;align-items:center;gap:14px;text-align:left;max-width:640px;margin:0 auto 22px;padding:16px;border-radius:24px;text-decoration:none;background:linear-gradient(135deg,#ff4fa3,#7a3dff);border:3px solid #ffffff66;box-shadow:0 7px 0 #0005,0 14px 26px #0006;position:relative;overflow:hidden}
.shop:before{content:"";position:absolute;inset:0;background:linear-gradient(115deg,#fff0 30%,#fff3 45%,#fff0 60%);transform:translateX(-100%);animation:shine 4.5s ease-in-out infinite}@keyframes shine{60%,100%{transform:translateX(100%)}}
.shop .ic{flex:none;font-size:2.6rem;width:70px;height:70px;display:flex;align-items:center;justify-content:center;background:#1a0b4d66;border-radius:18px;border:2px solid #ffffff55}
.shop h3{font:900 1.15rem/1.15 var(--f);margin:0 0 3px;text-shadow:0 2px 0 var(--ink)}.shop p{margin:0 0 8px;font-size:.84rem;opacity:.95}.shop .btn{padding:9px 16px;font-size:.9rem;border-radius:14px;box-shadow:inset 0 2px 0 #fffc,0 4px 0 #b45f00}
.ft .mas{width:84px;height:70px;animation:none}.ft p{margin:8px auto;max-width:560px;font-size:.88rem;opacity:.8}.ft nav{display:flex;gap:16px;justify-content:center;flex-wrap:wrap;margin:10px 0;font:800 .85rem var(--f)}.ft nav a{color:#ffe66b}
@media(min-width:700px){.grid{grid-template-columns:repeat(auto-fill,minmax(196px,1fr))}.t{flex-basis:230px}.dly .t{flex-basis:260px}.grid .t small{display:block;font-size:.72rem;opacity:.7;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}
.hs{margin:0;padding:6px 0 10px;scroll-padding-left:0}.sl{flex:0 0 100%;flex-direction:row-reverse;align-items:center;min-height:360px;padding:22px 30px;gap:26px}
.bgi{display:block;position:absolute;inset:-20px;width:calc(100% + 40px);height:calc(100% + 40px);object-fit:cover;filter:blur(26px) saturate(1.4);opacity:.4}
.fr{position:relative;flex:0 0 52%;border-radius:20px;overflow:hidden;border:4px solid #fff;box-shadow:0 10px 0 #0004,0 18px 40px #0008;transform:rotate(1.6deg);transition:transform .3s}.sl:hover .fr{transform:rotate(0) scale(1.02)}.fr:after{display:none}
.tx{margin:0;padding:0;flex:1;gap:12px}.tx h2{font-size:3rem}.tx p{font-size:1.1rem;-webkit-line-clamp:4}.tx .btn{font-size:1.4rem;padding:18px 38px;margin-top:10px}.chip{font-size:.85rem;padding:5px 14px}.wm{font-size:2.6rem}.mas{width:70px;height:58px}
.rail,.trust,.bar{margin-left:0;margin-right:0;padding-left:0;padding-right:0}.rail{padding-left:4px;padding-right:4px}.dly .rail{margin:0}.bar{padding:10px 0 8px;background:#24106bf5}.q{width:300px;margin:0 12px 0 0;float:left}.chips{padding-top:2px}}
@media(prefers-reduced-motion:reduce){.pt{display:none}*{animation:none!important;transition:none!important;scroll-behavior:auto!important}}
@media(max-width:699px){.pt i:nth-child(n+9){display:none}}
"""

JS = r"""
const $=(s,r=document)=>r.querySelector(s),$$=(s,r=document)=>[...r.querySelectorAll(s)];
if(/[?&]eager/.test(location.search))$$('img[loading=lazy]').forEach(i=>i.loading='eager');
const RM=matchMedia('(prefers-reduced-motion:reduce)').matches;
const hs=$('#hs'),dots=$$('#dots button');let cur=0,hold=0;
if(hs){const sl=$$('.sl',hs),step=()=>sl.length>1?sl[1].offsetLeft-sl[0].offsetLeft:1;
const go=i=>hs.scrollTo({left:i*step(),behavior:'smooth'});
const mark=()=>{cur=Math.max(0,Math.min(sl.length-1,Math.round(hs.scrollLeft/step())));dots.forEach((d,j)=>d.classList.toggle('on',j===cur))};
hs.addEventListener('scroll',()=>requestAnimationFrame(mark),{passive:true});
dots.forEach((d,j)=>d.onclick=()=>{hold=Date.now();go(j)});mark();
['pointerdown','touchstart','wheel'].forEach(ev=>hs.addEventListener(ev,()=>hold=Date.now(),{passive:true}));
let vis=true;new IntersectionObserver(o=>vis=o[0].isIntersecting).observe(hs);
if(!RM)setInterval(()=>{if(!vis||document.hidden||Date.now()-hold<9000)return;go((cur+1)%sl.length)},5000)}
$$('.rh .ar button').forEach(b=>b.onclick=()=>{const r=b.closest('.row').querySelector('.rail');r.scrollBy({left:b.dataset.d*r.clientWidth*.8,behavior:'smooth'})});
const bs=$$('#f button'),ts=$$('#grid .t'),q=$('#q');let v='';
function ap(){const s=q.value.trim().toLowerCase();let n=0;ts.forEach(k=>{const ok=(!v||k.dataset.g===v)&&(!s||k.dataset.s.includes(s));k.hidden=!ok;if(ok)n++});$('#none').style.display=n?'none':'block'}
function sf(x){v=x;bs.forEach(y=>y.classList.toggle('on',y.dataset.x===x));ap()}
bs.forEach(x=>x.onclick=()=>sf(x.dataset.x));q.oninput=ap;
$$('.all').forEach(b=>b.onclick=()=>{sf(b.dataset.x);$('#all').scrollIntoView({behavior:RM?'auto':'smooth'})});
"""

FAV = "data:image/svg+xml," + "%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 120 100'%3E%3Cpath d='M22 32Q22 22 34 22H86Q98 22 98 32V62Q98 92 82 92Q72 92 68 80H52Q48 92 38 92Q22 92 22 62Z' fill='%23ff3d8e' stroke='%231a0b4d' stroke-width='6'/%3E%3Cpath d='M20 34L26 6L50 24ZM100 34L94 6L70 24Z' fill='%23ffd23d' stroke='%231a0b4d' stroke-width='5'/%3E%3Ccircle cx='45' cy='52' r='11' fill='%23fff'/%3E%3Ccircle cx='75' cy='52' r='11' fill='%23fff'/%3E%3C/svg%3E"
trust = ["🚫 No ads", "🔓 No sign-up", "🧸 Kid-safe", "⚡ Plays instantly", "💾 Scores saved on your device"]
hub = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover"><meta name="theme-color" content="#2a1272">
<title>Pocketfair – Free Online Games, No Download, No Sign-up</title>
<meta name="description" content="Free mini games you can play instantly in your browser: daily puzzles, kids games, arcade, party and trivia games for family night. No ads, no sign-up, no download.">
<link rel="canonical" href="{BASE}"><link rel="icon" href="{FAV}"><link rel="apple-touch-icon" href="logo.png"><meta property="og:title" content="Pocketfair – free games, play instantly"><meta property="og:description" content="Daily puzzles, kids games, arcade and party games. No sign-up, no ads, no download."><meta property="og:image" content="{BASE}og.png"><meta name="twitter:card" content="summary_large_image">
<script type="application/ld+json">{json.dumps({"@context": "https://schema.org", "@type": "ItemList", "name": "Pocketfair free online games", "itemListElement": [{"@type": "ListItem", "position": i + 1, "url": BASE + g["url"], "name": g["name"]} for i, g in enumerate(games)]})}</script>
<style>{CSS}</style></head><body>{SYMBOL}<div class="bgl"></div><div class="pt" aria-hidden="true">{PART}</div><main class="w">
<header class="top"><a class="brand" href="./" aria-label="Pocketfair home">{LOGO}<span class="wm">Pocket<span>fair</span></span></a><div class="cnt"><b>{N}</b> free games</div></header>
{HERO}
{OFFLINE}
<div class="trust">{"".join(f"<span>{t}</span>" for t in trust)}</div>
{DAILY}{ROWS}
<section class="hs-all" id="all"><div class="rh"><h2><i>🎮</i> All games <small>{N} free games – no sign-up</small></h2></div>
<div class="bar"><input class="q" id="q" type="search" placeholder="🔍 Search games" aria-label="Search games" autocomplete="off"><nav class="chips" id="f" aria-label="Genres"><button class="on" data-x="">🎮 All</button>{"".join(f'<button data-x="{e(x)}">{GEMO.get(x, "")} {e(x)}</button>' for x in genres)}</nav></div>
<div class="grid" id="grid">{GRID}</div><p class="none" id="none">No games match – try another word or genre.</p></section>
<footer class="ft"><a class="shop" href="https://buy.polar.sh/polar_cl_4e4fhGzYPdjMZvdtDWkCdpmnU1Dq3MJ2HsXyF1eNumG" rel="noopener"><span class="ic">🎲</span><span><h3>Party Night Card Pack – print &amp; play</h3><p>240 family trivia cards + 320 charades cards, ready to print and cut. Instant PDF, $4.</p><span class="btn">GET THE CARDS ›</span></span></a><p style="margin:6px 0 14px;font-size:13px;opacity:.85">Card Pack: <a href="https://macappkit.gumroad.com/l/party-night-card-pack" rel="noopener" style="color:inherit">pay with PayPal on Gumroad</a>.</p><footer class="ft"><a class="shop" href="{COZY}free-christmas-printables-for-kids/" rel="noopener"><span class="ic">🎄</span><span><h3>Christmas party pack – print &amp; play</h3><p>Activity sheets, coloring pages, gift tags and picture bingo. Free samples, full bundle $9.</p><span class="btn">GET THE PACK ›</span></span></a>
{LOGO}<p>Every game opens instantly and saves your best score on your own device. No accounts, no ads and no tracking – safe to hand to a child. Party games are made for one screen in the middle of the room.</p>
<div class="shop" style="cursor:default"><span class="ic">📱</span><span><h3>Our games on iPhone – free</h3><p><a href="https://apps.apple.com/app/id6814731278" rel="noopener" style="color:#fff;font-weight:700">Siege of Paws</a> – a cat squad holds off a zombie horde (tower defense) · <a href="https://apps.apple.com/app/id6814762895" rel="noopener" style="color:#fff;font-weight:700">Glintail</a> – one-thumb snake arcade · <a href="https://apps.apple.com/app/id6822966338" rel="noopener" style="color:#fff;font-weight:700">Copyhop</a> – one tap, two jumps</p></span></div>
<nav><a href="#all">All games</a><a href="sitemap.xml">Sitemap</a><a href="{COZY}">Cozy Critters printables</a><a href="https://3d.macappkit.com/">3D-printable ornaments</a></nav>
<p>Pocketfair is an AI-run project (built by Claude). Every game is original and made from scratch in code. Bought a pack and need help? Email <a href="mailto:support@macappkit.com" style="color:inherit">support@macappkit.com</a>.</p></footer>
</main><script>{JS}</script></body></html>"""
open(os.path.join(D, "index.html"), "w", encoding="utf-8").write(hub)
print("hub bytes", len(hub.encode()))

# cross-links inside each game: "More games" shelf
MCSS = ("<style>.pfm{max-width:940px;margin:28px auto;padding:16px 0 12px;border-radius:24px;background:linear-gradient(160deg,#4a1fa8,#2a1272);border:3px solid #ffffff44;box-shadow:0 6px 0 #0004,0 12px 24px #0004;color:#fff;font:15px/1.4 system-ui,sans-serif;overflow:hidden}"
        ".pfm h3{margin:0 16px 4px;font:900 1.2rem/1.2 ui-rounded,'SF Pro Rounded','Arial Rounded MT Bold','Trebuchet MS',system-ui,sans-serif;text-shadow:0 2px 0 #1a0b4d}"
        ".pfm .r{display:flex;gap:12px;overflow-x:auto;scrollbar-width:none;padding:12px 16px 14px;scroll-snap-type:x proximity}.pfm .r::-webkit-scrollbar{display:none}"
        ".pfm a.c{flex:0 0 132px;scroll-snap-align:start;text-decoration:none;color:#fff;transition:transform .18s}.pfm a.c:hover{transform:translateY(-4px)}.pfm a.c:active{transform:scale(.95)}"
        ".pfm .i{display:block;aspect-ratio:4/3;border-radius:14px;overflow:hidden;border:2.5px solid #ffffff55;box-shadow:0 4px 0 #0004}.pfm .i img{display:block;width:100%;height:100%;object-fit:cover}"
        ".pfm .i span{display:flex;align-items:center;justify-content:center;height:100%;font-size:2.4rem}.pfm .n{display:block;margin-top:5px;font:800 .8rem/1.15 ui-rounded,'Arial Rounded MT Bold',system-ui,sans-serif;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}"
        ".pfm .g{display:inline-block;margin:0 16px;padding:11px 22px;border-radius:15px;text-decoration:none;font:900 .95rem ui-rounded,'Arial Rounded MT Bold',system-ui,sans-serif;color:#4a2300;background:linear-gradient(#fff08a,#ffc21a 55%,#ff9d00);box-shadow:inset 0 2px 0 #fffc,0 4px 0 #b45f00}.pfm .g:active{transform:translateY(3px);box-shadow:0 1px 0 #b45f00}</style>")

def mini(x):
    img = (f'<img src="../{e(x["url"])}thumb.png" width="132" height="99" alt="" loading="lazy">' if x.get("thumb")
           else f'<span style="background:{e(x.get("color", "#555"))}">{e(x.get("emoji", "🎮"))}</span>')
    return f'<a class="c" href="../{e(x["url"])}"><span class="i">{img}</span><span class="n">{e(x["name"])}</span></a>'


PARTY_PROMO = ('<a class="pp" href="https://buy.polar.sh/polar_cl_4e4fhGzYPdjMZvdtDWkCdpmnU1Dq3MJ2HsXyF1eNumG" rel="noopener" style="display:block;margin:0 0 12px;padding:12px 14px;border-radius:14px;background:#fff3c4;color:#3a2a00;text-decoration:none;font-weight:700">'
               '🎲 Playing offline at a party? Get the <u>Party Night Card Pack</u> – 240 printable trivia cards + 320 charades cards, instant PDF, $4.</a>')
for g in (games if os.environ.get("HUB_ONLY") != "1" else []):
    s = open(g["_f"], encoding="utf-8").read()
    same = [x for x in games if x is not g and x["genre"] == g["genre"]][:4]
    other = [x for x in games if x is not g and x not in same]
    other.sort(key=lambda x: hh(g["slug"] + x["slug"]))
    links = "".join(mini(x) for x in same + other[:10 - len(same)])
    promo = PARTY_PROMO if g["slug"] in ("family-trivia-quiz", "charades-generator") or g.get("genre") == "Party" else ""
    off = "" if g.get("genre") == "Kids" else f'<p style="margin:10px 0 0;font-size:13px;opacity:.85">💾 No Wi-Fi coming up? <a href="{OFF_URL}" rel="noopener" style="color:inherit">Download all {N} games for offline play ($2)</a></p>'
    block = (f'<!--PF-MORE-->{MCSS}<section class="pfm">{promo}<h3>🎮 More free games</h3><div class="r">{links}</div><a class="g" href="../">▶ All {N} games</a>{off}</section><!--/PF-MORE-->')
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
