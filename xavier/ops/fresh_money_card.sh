#!/bin/sh
# Redraws the link preview for recently-funded-startups.html from this week's numbers.
set -e
t=$(mktemp -d); { printf 'const D='; cat xavier/site/fresh-money.json; echo ';'; cat xavier/ops/og_fresh_card.js; } > "$t/card.js"
W=1200 H=630 sh xavier/ops/render_card.sh "$t/card.js" xavier/assets/og-fresh-money.png
