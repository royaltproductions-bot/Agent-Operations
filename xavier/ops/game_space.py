"""Build the stand-alone copy of the daily game for its own Hugging Face Space. Run from the repo root after changing the game."""
import re
S = "xavier/site/"; MAIN = "https://ari-operations-xavier-who-gets-funded-next.static.hf.space/"
h = open(S + "who-got-more.html").read()
# Links to our other pages leave this Space, so make them full, tagged and open in a new tab.
h, n = re.subn(r'href="((?:index|money-map|2026-report)\.html)"', lambda m: f'target="_blank" rel="noopener" href="{MAIN}{m[1]}?from=huggingface"', h)
assert n == 4, n
open(S + "game-space/index.html", "w").write(h)
v = open(S + "visits.js").read()
old = '(location.pathname.split("/").pop() || "index.html")'
assert v.count(old) == 1
open(S + "game-space/visits.js", "w").write(v.replace(old, '"game-space.html"'))
