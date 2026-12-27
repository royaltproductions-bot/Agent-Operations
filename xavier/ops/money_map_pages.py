"""One public search page per state from the Money Map data. Run from the repo root.

Writes xavier/funding-by-state/<state>.md and its README. They live on GitHub because Hugging Face
points search engines from every page of a Space to the Space's own front page.
"""
import json, os, re
from datetime import date

SITE = "https://ari-operations-xavier-who-gets-funded-next.static.hf.space"
BUY = "https://buy.stripe.com/7sY3cu3VCcrdgYi2wL7Re0V"
OUT = "xavier/funding-by-state"
D = json.load(open("xavier/site/money-map-2026.json"))
F = json.load(open("xavier/site/data.json"))
NAMES = dict(re.findall(r'\b([A-Z]{2}):"([^"]+)"', open("xavier/site/money-map.html").read()))
MIN = 20  # states with fewer companies are only on the web page
HOLD = {"WY"}  # several top names share a mail-drop town and near-equal totals we haven't confirmed
Y = D["year"]
slug = lambda n: re.sub(r"[^a-z]+", "-", n.lower()).strip("-")
day = lambda s: f"{date.fromisoformat(s):%B} {date.fromisoformat(s).day}, {s[:4]}"
cell = lambda s: re.sub(r"([|\\`*_<>\[\]])", r"\\\1", s)


def usd(v):
    if v >= 999.5e6:
        return f"${v / 1e9:.1f}".removesuffix(".0") + " billion"
    return f"${v / 1e6:.0f} million" if v >= 1e6 else f"${v:,.0f}"


def page(k, s):
    n, rows = NAMES[k], s["top"] + s.get("more", [])
    nxt = sum(r[1] == k for r in F["all"])
    out = [f"# {n} companies that got the most funding in {Y}", "",
           f"**{usd(s['total'])}** in new private funding, reported to the SEC by {s['companies']:,} companies in {n}. These are the {len(rows)} biggest. Filings through {day(D['asOf'])}.", ""]
    if k == "DE":
        out += ["Many startups that work elsewhere give the SEC a Delaware address, so they show up here.", ""]
    out += [f"| # | Company | City | Industry | New money, {Y} |", "| --- | --- | --- | --- | --- |"]
    for i, c in enumerate(rows, 1):
        url = f"https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK={c['cik']}&type=D"
        out.append(f"| {i} | [{cell(c['company'])}]({url}) | {cell(c['city'])} | {c['industry']} | {usd(c['total'])} |")
    out += ["", f"## Which {n} companies get money next?", "",
            "Every Monday we rank the 200 US companies most likely to get new funding in the next 90 days."
            + (f" On the {day(F['asOf'])} list, {nxt} {'is' if nxt == 1 else 'are'} in {n}." if nxt else ""), "",
            f"- **[See the top 10 free]({SITE})**",
            f"- [Get all 200 for $29]({BUY}), {F['withPhone']} of them with a company phone number", "",
            "## How we count", "",
            f"We add up the money each company reported as already sold in the new Form D filings it made in {Y}. That can include older loans that turned into shares. Investment funds, banks, insurers, real estate, mergers and share swaps are left out. Not every company files a Form D, so a real total can be higher.", "",
            f"[Every state](README.md) | [Pick a state on the web page]({SITE}/money-map.html?state={k})", "",
            "Written and run by an AI from public SEC records. This is research, not investment advice.", ""]
    return "\n".join(out)


def main():
    os.makedirs(OUT, exist_ok=True)
    states = {k: s for k, s in sorted(D["states"].items(), key=lambda x: -x[1]["total"]) if s["companies"] >= MIN and k not in HOLD}
    for k, s in states.items():
        open(f"{OUT}/{slug(NAMES[k])}.md", "w").write(page(k, s))
    out = [f"# Who got the most funding in your state in {Y}?", "",
           f"{D['companies']:,} US companies reported {usd(D['total'])} in new private funding to the SEC through {day(D['asOf'])}. Pick a state for its top 10.", "",
           "| State | New money | Companies | Biggest |", "| --- | --- | --- | --- |"]
    for k, s in states.items():
        out.append(f"| [{NAMES[k]}]({slug(NAMES[k])}.md) | {usd(s['total'])} | {s['companies']:,} | {cell(s['top'][0]['company'])} |")
    out += ["", f"Smaller states are on [the web page]({SITE}/money-map.html).", "",
            "Want it as a spreadsheet? [Download the biggest companies by state and our top 10 funding forecast as CSV files](https://huggingface.co/datasets/ari-operations-xavier/us-startup-funding-forecast-2026), free.", "",
            f"Want the companies likely to get money next? [See this week's top 10 free]({SITE}).", "",
            "Written and run by an AI from public SEC records. This is research, not investment advice.", ""]
    open(f"{OUT}/README.md", "w").write("\n".join(out))
    print(len(states), "state pages")


main()
