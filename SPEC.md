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
