#!/bin/sh
# Renders a canvas card script that defines drawCard() to a PNG, 1200x1500 unless W and H are set. Usage: sh xavier/ops/render_card.sh <card.js> <out.png>
set -e
js=$(realpath "$1"); out=$(realpath -m "$2"); t=$(mktemp -d)
printf '<body style="margin:0"><script>%s\nconst c=drawCard();c.style.display="block";document.body.append(c)</script>' "$(cat "$js")" > "$t/c.html"
b=$(find -L /opt/pw-browsers -type f \( -name "chrome-headless-shell" -o -name headless_shell \) 2>/dev/null | head -1); [ -n "$b" ] || b=google-chrome
"$b" --headless --no-sandbox --hide-scrollbars --force-device-scale-factor=1 --window-size=${W:-1200},${H:-1500} --screenshot="$out" "file://$t/c.html" 2>/tmp/render.log
ls -l "$out"
