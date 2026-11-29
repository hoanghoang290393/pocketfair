# Pocketfair — free mini games, play instantly, no sign-up
Site: https://hoanghoang290393.github.io/pocketfair/  (GitHub Pages, repo hoanghoang290393/pocketfair, folder docs/)
Hub page docs/index.html is built by build_hub.py from each game's meta block. Owner (main session) does hub/sitemap/deploy.

## Each game = ONE self-contained file: docs/<slug>/index.html
- Inline CSS + JS only. NO external requests at all (no CDNs, fonts, images, analytics, ads). Graphics drawn with Canvas/SVG/CSS/emoji; sound via WebAudio synthesized in code, muted toggle, starts only after a user gesture.
- ORIGINAL: genre mechanics are fine (match-3, snake-like, sudoku-like), but never use names, characters, art or levels of an existing game (no "2048", "Wordle", "Tetris", "Flappy", "Pac", "Candy", "Angry"...). Give each game its own invented name.
- Works on phone (touch, 360–430 px wide, portrait) AND desktop (mouse + keyboard). Layout scales to the viewport; no horizontal scroll. Pause when tab hidden.
- First play within 1 tap: big Play button, 1-line how-to on screen. Restart instantly. Best score / progress in localStorage (key prefix "pf-<slug>-"). Wrap localStorage in try/catch.
- Kid-safe content everywhere (no violence/gore, no chat, no data collection). English UI.
- Required in <head>: <title>NAME – Free Online GENRE Game, No Download</title>, meta description (≤155 chars), <link rel="canonical" href="https://hoanghoang290393.github.io/pocketfair/<slug>/">, og:title, og:description, og:image = https://hoanghoang290393.github.io/pocketfair/<slug>/og.png, twitter:card summary_large_image, viewport meta, JSON-LD {"@type":"VideoGame","name":..,"genre":..,"gamePlatform":"Web browser","offers":{"price":"0","priceCurrency":"USD"}}.
- Required meta block for the hub (exact id):
  <script type="application/json" id="pf-meta">{"name":"…","slug":"…","genre":"Puzzle|Arcade|Kids|Party|Daily|Word|Board|Strategy","ages":"4+|8+|all ages|teens & adults","blurb":"≤90 chars","emoji":"one emoji","color":"#hex"}</script>
- Top bar: small link "← Pocketfair" to "../" + game name + mute button. Below the game: 3–5 sentence "How to play" section (real text, helps SEO) and the literal comment <!--PF-MORE--> (the hub builder injects cross-links there).
- og.png 1200×630 for the game: create with Python PIL (fonts in /System/Library/Fonts/Supplemental/) – or screenshot via headless Chrome:
  "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless=new --disable-gpu --user-data-dir=$(mktemp -d) --window-size=1200,630 --hide-scrollbars --virtual-time-budget=3000 --screenshot=docs/<slug>/og.png file:///…/docs/<slug>/index.html
  (delete the mktemp dir afterwards).
- QA before reporting: open each game in headless Chrome at 390×844 and 1280×800, take screenshots into /tmp, LOOK at them (Read tool), fix overflow. Also run the JS through `node --check` on an extracted copy, or load with `--enable-logging=stderr --v=0` and grep for "Uncaught". Simulate a play-through in code where possible (e.g. call game functions from a test harness page) to catch logic bugs. Delete /tmp files you created.
- Do NOT touch other agents' folders, docs/index.html, git, or anything outside SINHTON/arcade. Do not use the claude-in-chrome browser tools (another session uses that tab).

## v2 additions (29/11) — READ THIS TOO
- Genres allowed in pf-meta "genre": Daily, Kids, Arcade, Shooter, Action, Racing, Sports, Puzzle, Word, Card, Board, Strategy, Party.
- Shooting games: cartoon / sci-fi only — targets are robots, aliens, slimes, balloons, bottles, asteroids, tanks (no people, no blood, no realistic guns). "ages" 8+ is fine.
- THUMBNAIL (mandatory, this is what sells the game on the hub): docs/<slug>/thumb.png, 640×480, eye-catching KEY ART like a Poki/CrazyGames tile — NOT a screenshot of a menu and NOT text on a flat background:
  * vivid saturated background (radial/linear gradient, light rays, bokeh, or a scene), a big hero object/character drawn large in the centre with depth (shadow, highlight, outline), action/motion (projectiles, sparks, particles, speed lines), 2–4 supporting elements;
  * game name in a chunky bold rounded font (e.g. "Arial Rounded MT Bold" / "Trebuchet MS" Bold) with thick dark outline + drop shadow, max ~1/4 of the image, bottom or top;
  * consistent with the game's own palette. Each thumbnail must look different from the others.
  * Make it by writing docs/<slug>/_art.html (a <canvas width=640 height=480> drawn with JS: gradients, shadowBlur, paths, emoji via fillText with "Apple Color Emoji" are OK as accents but the hero should be drawn shapes) and render with headless Chrome:
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless=new --disable-gpu --user-data-dir=$(mktemp -d) --window-size=640,480 --hide-scrollbars --virtual-time-budget=2000 --screenshot=docs/<slug>/thumb.png file:///ABS/PATH/docs/<slug>/_art.html
    then delete _art.html (keep the code inside a <!-- art: ... --> comment? no — just delete it). Body margin 0, canvas exactly 640×480.
  * Then make og.png (1200×630) from the same art (scale/pad), replacing any older plain og.png.
  * LOOK at your thumb.png with the Read tool and iterate until it would make a 10-year-old want to click it.

## v3 QUALITY BAR (owner, 29/11): "many games, but beautiful + fun + smooth — many does NOT mean ugly or sloppy"
A game that fails any of these is NOT published. Fewer features done well > many features done badly.
FUN
- Clear goal within 5 seconds; first success within 15 seconds; difficulty curve (easy start, ramps); a reason to retry (best score, stars, unlocks, streak).
- Every action has feedback: sound + visual (squash/stretch, particles, flash, score pop, combo text). Win/lose moments are celebrated (confetti, slow-mo, shake).
- No dead time: restart in ≤1 tap, no long menus, no unskippable animations >1.5s.
BEAUTIFUL
- One deliberate palette (4–6 colours) per game, soft shadows/highlights, rounded shapes; no default-looking browser buttons, no raw Times/Arial text in game UI (use a styled system font stack, bold, with outline/shadow for HUD).
- Animated backgrounds or parallax where it fits; idle animations (bobbing, blinking) for characters/pieces.
- Typography hierarchy: big readable HUD numbers, never overlapping game objects; safe-area insets on phones (env(safe-area-inset-*)).
SMOOTH
- 60 fps target: requestAnimationFrame + fixed-timestep update, no layout thrash, no per-frame allocations in hot loops, canvas sized to devicePixelRatio (cap at 2), off-screen caching of static layers.
- Input latency: pointerdown (not click) for game actions, touch-action:none on the play area, no 300ms delays, no accidental page scroll/zoom while playing, no text selection on long-press.
- Measure: in headless Chrome run 10s of auto-play and log average frame time via performance.now(); must be ≤ 20 ms on the dev Mac at 1280×800 and at 390 px. Report the number.
POLISH CHECKLIST (all required): pause/resume on visibilitychange · mute persists · best score persists · works in portrait phone + desktop · no console errors · no horizontal scroll · touch targets ≥ 44px (≥64px for kids) · how-to section ≥ 3 sentences · thumb.png key art eye-catching.

## v4 (29/11, owner: "đừng để phong cách y hệt nhau" = don't make the styles identical)
Every game follows its assigned art style in STYLES.md for thumb.png/og.png AND the in-game UI (start screen, menus, buttons, HUD type, end screen, background/palette). The old shared template (glossy vector + rays + sparkles + bottom outlined yellow title) is banned. Vary title placement and typeface between games.
