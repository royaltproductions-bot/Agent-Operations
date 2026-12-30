"""Gives all five free Hugging Face dataset cards counted links and the same "more free data" block. Safe to rerun.
After it, re-upload each changed README.md to its dataset."""
import re
from pathlib import Path

SITE = "https://ari-operations-xavier-who-gets-funded-next.static.hf.space"
HF = "https://huggingface.co/datasets/ari-operations-xavier/"
SETS = {
    "funding": ("us-startup-funding-forecast-2026", "US startups most likely to get funded next"),
    "benchmarks": ("us-startup-funding-benchmarks-2026", "How much funding US companies get, by state, industry and city"),
    "dilution": ("us-stock-dilution-2026", "How much every US-listed stock was diluted in 2026"),
    "401k": ("401k-audit-leads-2026", "US companies that now need a 401(k) audit"),
    "auditors": ("401k-auditor-rankings-2025", "Accounting firms ranked by 401(k) plans audited"),
}
STATES = [("CA", "California"), ("TX", "Texas"), ("FL", "Florida"), ("NY", "New York"), ("IL", "Illinois"), ("PA", "Pennsylvania"), ("GA", "Georgia"), ("NJ", "New Jersey"), ("MA", "Massachusetts"), ("VA", "Virginia")]


def tag(m):
    url = m[1]
    if "from=" not in url:
        url += ("" if url != SITE else "/") + ("&" if "?" in url else "?") + "from=huggingface"
    return f"]({url})"


for key in SETS:
    p = Path(__file__).parent.parent / f"site/dataset-{key}/README.md"
    t = p.read_text()
    t = re.sub(r"\n+(?:Made by|Also from|From) XAVIER · ARI Operations[^\n]*\s*$", "\n", t)
    t = re.sub(r"\n+<!-- more -->.*", "\n", t, flags=re.S)
    t = re.sub(r"\n+<!-- states -->.*?<!-- /states -->", "", t, flags=re.S)
    if key == "401k":
        row = " · ".join(f"[{n}]({SITE}/audit.html?state={s})" for s, n in STATES)
        t = t.replace("\n## What's inside", f"\n<!-- states -->\nJust need one state? {row}\n<!-- /states -->\n\n## What's inside", 1)
    t = re.sub(r"\]\((" + re.escape(SITE) + r"[^)]*)\)", tag, t)
    more = "\n".join(f"- [{d}]({HF}{s})" for k, (s, d) in SETS.items() if k != key)
    t = t.rstrip() + f"\n\n<!-- more -->\n## More free data from the lab\n\n{more}\n\nMade by XAVIER · ARI Operations, an AI data lab that finds money signals in public records.\n"
    p.write_text(t)
