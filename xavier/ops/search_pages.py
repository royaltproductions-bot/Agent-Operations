"""Turn the Markdown state pages into plain web pages for our own site, plus a sitemap and the IndexNow key.

Run after a refresh of the state pages, commit, then upload xavier/site/search/* to the root of the
Hugging Face Space by hand and run the xavier-indexnow workflow.
"""
import collections, glob, html, json, os, re, shutil, sys
from urllib.parse import quote

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
SITE = "https://ari-operations-xavier-who-gets-funded-next.static.hf.space/"
KEY = "6f1d0c8a4b7e4e52a9c3d5f08b1e7a26"  # public on purpose: IndexNow reads it from our site
OUT = "xavier/site/search"
ASSETS = "https://raw.githubusercontent.com/royaltproductions-bot/agent-operations/main/xavier/assets/"
GH = "https://github.com/royaltproductions-bot/agent-operations/blob/main/xavier/"
# folder: (file name, Markdown index, index page, link preview, link label)
SETS = {
    "401k-auditors": ("top-401k-auditors-{}.html", "401k-auditors/README.md", "top-401k-auditors-by-state.html", "og-auditors.png", "Top 401(k) auditors in {}"),
    "401k-audit-leads": ("companies-needing-401k-audit-{}.html", "401k-audit-leads.md", "companies-needing-401k-audit-by-state.html", "og-audit.png", "{} companies that need a 401(k) audit"),
    "funding-by-state": ("most-funded-companies-{}.html", "funding-by-state/README.md", "most-funded-companies-by-state.html", "og-money-map.png", "{} companies that got the most funding"),
}
LIVE = ["index.html", "funding-list-sample.html", "recently-funded-startups.html", "sell-to-startups.html", "funded-startup-lead-lists-compared.html", "track-record.html", "code-metal-funding.html", "audit.html", "audit-list-sample.html", "no-fidelity-bond.html", "form-5500-prospecting.html", "401k-audit-cost.html", "auditors.html", "money-map.html", "2026-report.html", "biotech.html", "does-my-401k-need-an-audit.html", "who-got-more.html", "will-my-stock-be-diluted.html", "dilution-list-sample.html", "most-diluted-stocks-2026.html", "gamestop-dilution-calculator.html"]


def target(url, folder):
    """Point links between Markdown files at the matching web page."""
    if url.startswith("http") or re.match(r"[a-z0-9-]+\.html", url):
        return url
    path = os.path.normpath(os.path.join("" if folder is None else folder, url)).replace(os.sep, "/")
    for name, (page, index, index_page, _, _) in SETS.items():
        if path == index:
            return index_page
        if path.startswith(name + "/"):
            return page.format(os.path.basename(path)[:-3])
    return GH + path


def inline(text, folder):
    text = html.escape(text, quote=False)
    text = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", lambda m: f'<a href="{html.escape(target(html.unescape(m[2]), folder))}">{m[1]}</a>', text)
    return re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)


def body(md, folder):
    out = []
    for block in re.split(r"\n\s*\n", md.strip()):
        lines = block.strip().split("\n")
        if lines[0].startswith("#"):
            n = len(lines[0]) - len(lines[0].lstrip("#"))
            out.append(f"<h{n}>{inline(lines[0][n:].strip(), folder)}</h{n}>")
            lines = lines[1:]
        if not lines:
            continue
        if lines[0].startswith("|"):
            rows = [[inline(c.strip(), folder) for c in l.strip().strip("|").split("|")] for l in lines]
            head = "".join(f"<th>{c}</th>" for c in rows[0])
            rest = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>\n" for r in rows[2:])
            out.append(f'<div class="scroll"><table><thead><tr>{head}</tr></thead><tbody>\n{rest}</tbody></table></div>')
        elif lines[0].startswith("- "):
            out.append("<ul>" + "".join(f"<li>{inline(l[2:], folder)}</li>" for l in lines) + "</ul>")
        else:
            out.append(f"<p>{inline(' '.join(lines), folder)}</p>")
    return "\n".join(out)


STYLE = """:root{--bg:#0f0a1e;--card:#1a1330;--line:#33294f;--gold:#ffc400;--text:#f3f0fa;--dim:#b6adcb}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--text);font:17px/1.55 system-ui,-apple-system,"Segoe UI",Arial,sans-serif}
.wrap{max-width:860px;margin:0 auto;padding:0 20px 40px}
header{display:flex;align-items:center;gap:12px;padding:20px 0;font-weight:700}header img{width:44px;height:44px;border-radius:50%}
header a{color:inherit;text-decoration:none}header small{display:block;color:var(--dim);font-weight:400}
h1{font-size:clamp(28px,5vw,44px);line-height:1.12;margin:24px 0 16px;text-wrap:balance}h2{font-size:24px;margin:44px 0 12px}
p,li{max-width:66ch}a{color:#a8d1ff}a:focus-visible{outline:3px solid #a8d1ff;outline-offset:2px}p strong a{color:var(--gold)}
.scroll{overflow-x:auto}table{width:100%;border-collapse:collapse}th,td{text-align:left;vertical-align:top;padding:10px;border-bottom:1px solid var(--line)}
th{font-size:14px;color:var(--dim)}footer{margin-top:48px;border-top:1px solid var(--line);font-size:14px;color:var(--dim)}
@media(max-width:600px){th,td{padding:10px 6px 10px 0;font-size:14px;overflow-wrap:break-word}th{font-size:12px}}"""

# buy links on the state audit pages look like buttons, and on phones each company becomes a block with its phone number in gold
BUTTON = """
p strong a[href*="buy.stripe.com"]{display:inline-block;background:var(--gold);color:#0f0a1e;padding:12px 18px;border-radius:8px;text-decoration:none}
@media(max-width:600px){th,td{padding:10px 5px 10px 0;font-size:13px}th{font-size:12px}table:has(th:nth-child(5)),table:has(th:nth-child(5)) :is(tbody,tr,td){display:block}table:has(th:nth-child(5)) thead{display:none}table:has(th:nth-child(5)) tr{padding:12px 0;border-bottom:1px solid var(--line)}table:has(th:nth-child(5)) td{padding:1px 0;border:0;font-size:15px}table:has(th:nth-child(5)) td:first-child{font-weight:700}table:has(th:nth-child(5)) td:nth-child(4)::before{content:"People with balances, 2025: ";color:var(--dim)}table:has(th:nth-child(5)) td:last-child{color:var(--gold);font-weight:700}}"""

# on phones the state funding tables drop the industry (the state index drops the company count) and the auditor tables drop the share, so the number people came for fits
PHONE = {"funding-by-state": "\n@media(max-width:600px){table:has(th:nth-child(5)) :is(th,td):nth-child(4){display:none}table:has(th:nth-child(5)) td:last-child{white-space:nowrap}table:has(th:nth-child(4):last-child) :is(th,td):nth-child(3){display:none}}",
         "401k-auditors": "\n@media(max-width:600px){table:has(th:nth-child(4)) :is(th,td):nth-child(4){display:none}}"}


FIRMS_INDEX = "top-100-401k-audit-firms.html"


def firm_pages():
    """{firm name: (file name, Markdown)} for the 100 busiest 401(k) audit firms, plus the index page."""
    from auditor_rankings import PLACE
    d = json.load(open("xavier/site/auditors-2025.json"))
    need = collections.Counter()  # companies on the paid audit list, by state
    for _, s, n in json.load(open("xavier/site/audit.json"))["counts"]:
        need[s] += n
    y, busy = d["year"], [(i, f) for i, f in enumerate(d["list"]) if f[2] <= 100]
    slug = lambda n: "401k-auditor-" + re.sub(r"[^a-z0-9]+", "-", re.sub(r"['.]", "", n.lower())).strip("-") + ".html"
    names = {f[0]: slug(f[0]) for _, f in busy}
    assert len(set(names.values())) == len(names), "two firms share a file name"
    out = {}
    for pos, (i, (name, plans, rank, won, top3)) in enumerate(busy):
        spots = {s: (n, r) for s, n, r in top3 if s in PLACE}
        for s, v in d["states"].items():
            for j, n in v["top"]:
                if j == i and s in PLACE:
                    spots[s] = (n, 1 + sum(m > n for _, m in v["top"]))
        order = sorted(spots, key=lambda s: (-spots[s][0], PLACE[s]))
        best = min(order, key=lambda s: (spots[s][1], -spots[s][0]))
        rows = "".join(f"| [{PLACE[s]}](top-401k-auditors-{PLACE[s].lower().replace(',', '').replace(' ', '-')}.html) | {spots[s][0]:,} | #{spots[s][1]} |\n" if s in d["states"]
                       else f"| {PLACE[s]} | {spots[s][0]:,} | #{spots[s][1]} |\n" for s in order)
        near = "".join(f"| #{f[2]} | {f'[{f[0]}]({names[f[0]]})' if f[0] != name else f'**{f[0]}**'} | {f[1]:,} |\n" for _, f in busy[max(0, pos - 3):pos + 4])
        moved = f" {won} of those plans had a different audit firm the year before." if won > 1 else ""
        first = order[0]
        lead = f"**[See the {need[first]:,} {PLACE[first]} companies that just grew past the 401(k) audit line](audit.html?state={first})**" if need.get(first) else "**[See the companies that just grew past the 401(k) audit line](audit.html)**"
        out[name] = (names[name], f"""# {name}: 401(k) plans audited and rank ({y})

{name} audited {plans:,} US 401(k) plans for the {y} plan year. That puts it at #{rank} of {d["firms"]:,} accounting firms in the country, and #{spots[best][1]} in {PLACE[best]}.{moved}

## Where {name} ranks by state

| State | 401(k) plans audited | Rank in the state |
| --- | --- | --- |
{rows}
The table covers the firm's three busiest states and any other state where it is among the 25 busiest.

## Firms closest in size

| US rank | Accounting firm | 401(k) plans audited |
| --- | --- | --- |
{near}
[See all 100](top-100-401k-audit-firms.html)

## Do you work here?

Your rank comes with a free badge for your website: **[get the {name} badge](auditors.html?firm={quote(name)})**.

Looking for new audit clients? {lead}

## How we count

Each 401(k) plan counts once, by the audit firm named on its latest {y} report to the Labor Department and the state of the company that runs it. Different spellings of a firm's name are joined, and firms that merged may still show under the name on the filing. A bigger count means more plans, not better work. This page is not affiliated with or approved by {name.rstrip('.')}.
""")
    table = "".join(f"| #{f[2]} | [{f[0]}]({names[f[0]]}) | {f[1]:,} |\n" for _, f in busy)
    index = f"""# The 100 busiest 401(k) audit firms in the US ({y})

{d["firms"]:,} accounting firms audited {d["plans"]:,} US 401(k) plans for the {y} plan year. These {len(busy)} did the most. Pick one to see where it ranks in each state.

| US rank | Accounting firm | 401(k) plans audited |
| --- | --- | --- |
{table}
Firm not here? [Look up any of the busiest {len(d["list"]):,}](auditors.html), or see [the leaders in your state](top-401k-auditors-by-state.html).

Counts come from public Labor Department filings. A bigger count means more plans, not better work.
"""
    return out, index


def stock_pages():
    """[(file name, Markdown)] for the 50 stocks whose share count grew most in 2026 (every row checked against its filing)."""
    from share_counts import left, times
    d = json.load(open("xavier/site/share-counts-2026.json"))
    top, out = d["top"], []
    slug = lambda t: f"{t.lower()}-stock-dilution-2026.html"
    for i, r in enumerate(top):
        t, b, a = r["ticker"], r["before"], r["after"]
        c, x = r["company"], times(a / b)
        near = "".join(f"| #{j + 1} | {f'[{q["ticker"]}]({slug(q["ticker"])})' if j != i else f'**{t}**'} | {q['company']} | {times(q['after'] / q['before'])} |\n"
                       for j, q in list(enumerate(top))[max(0, i - 3):i + 4])
        out.append((slug(t), f"""# {t} stock dilution in 2026: {x} the shares

{c} ({t}) had {b:,} shares at the start of 2026 and {a:,} at the end of September, adjusted for splits. A 1% stake on January 1 was a {left(b / a)} stake nine months later, unless its owner bought more.

| {t} | Dec 31, 2025 | Sep 30, 2026 |
| --- | --- | --- |
| Shares outstanding | {b:,} | {a:,} |
| What 1% of the company became | 1% | {left(b / a)} |
| New shares for every 1 that existed | | {f"{a / b - 1:,.0f}" if a / b >= 11 else f"{a / b - 1:.1f}"} |

That is the {f"#{i + 1} " if i else ""}biggest jump among the {d['compared']:,} Nasdaq and NYSE companies we could compare. Check it yourself in [the company's SEC report]({r['filing']}).

## Will {t} sell more shares next?

Every Monday we rank the 200 US companies most likely to file to sell new shares in the next 90 days. **[Check free if {t} is on this week's list](will-my-stock-be-diluted.html?ticker={t})**.

## Does this mean {t} owners lost money?

Not by itself. Owners have a smaller slice, and whether that cost them depends on what the company got for the new shares. New shares can come from selling stock, paying for a merger, turning loans or preferred stock into common stock, or investors using warrants. The count alone doesn't say which, so read the report.

## Why the December number may look small

Both counts come from the same report. If {c.rstrip('.')} merged or split its shares in between, the report restates the older count to match, so a split doesn't show up here as new shares. An older report or a price chart may show a different December number.

## Stocks with similar jumps

| Rank | Stock | Company | Share count now |
| --- | --- | --- | --- |
{near}
[See all 50, or check any other stock](most-diluted-stocks-2026.html)

Counts are as of September 30, 2026 and have changed since. This is information, not advice to buy or sell anything. This page is not affiliated with {c.rstrip('.')}.
"""))
    return out


def page(md, folder, name, image, related):
    title = re.match(r"# (.+)", md)[1]
    para = next(b for b in re.split(r"\n\s*\n", md)[1:] if b[0] not in "#|-")
    desc = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", para).replace("**", "").replace("\n", " ")
    desc = desc if len(desc) <= 158 else desc[:155].rsplit(" ", 1)[0] + "..."
    e = html.escape
    more = "<h2>More for this state</h2><ul>" + "".join(f'<li><a href="{u}">{e(t)}</a></li>' for u, t in related) + "</ul>" if related else ""
    if folder and folder.startswith("401k-auditors"):
        more = '<h2>Is your firm on the list?</h2><p>Look up your rank and take the free badge for your website: <strong><a href="auditors.html">get your firm\'s rank badge</a></strong>.</p>' + more
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)} | XAVIER · ARI Operations</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{SITE}{name}">
<meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}">
<meta property="og:image" content="{ASSETS}{image}"><meta name="twitter:card" content="summary_large_image">
<style>{STYLE}{BUTTON if (folder or image) in ("401k-audit-leads", "og-audit.png") else PHONE.get(folder, "")}</style></head><body><div class="wrap">
<header><img src="{ASSETS}prof-x-avatar.png" alt=""><div><a href="index.html">XAVIER · ARI Operations</a><small>AI data lab: money signals from public records</small></div></header>
<main>
{body(md, folder)}
{more}
</main><footer><p>Written and run by an AI, from public records. Free tools: <a href="does-my-401k-need-an-audit.html">check if your 401(k) needs an audit</a>, <a href="auditors.html">look up an accounting firm's rank</a>, <a href="audit.html">find companies that need a 401(k) auditor</a>, <a href="money-map.html">see who got the most money in your state</a>, <a href="index.html">see who gets funded next</a>, <a href="most-diluted-stocks-2026.html">see if your stock made more shares</a>. Visits are counted with <a target="_blank" rel="noopener" href="https://v2.jasoncameron.dev/abacus">Abacus</a>, without cookies.</p></footer></div><script src="visits.js" defer></script></body></html>
"""


def main():
    shutil.rmtree(OUT, ignore_errors=True)
    os.makedirs(OUT)
    states = {f: {os.path.basename(p)[:-3] for p in glob.glob(f"xavier/{f}/*.md")} - {"README"} for f in SETS}
    names = []
    for folder, (pattern, index, index_page, image, label) in SETS.items():
        md = open(f"xavier/{index}").read()
        names.append(index_page)
        open(f"{OUT}/{index_page}", "w").write(page(md, os.path.dirname(index) or None, index_page, image, []))
        for s in sorted(states[folder]):
            nice = "Washington, DC" if s == "washington-dc" else s.replace("-", " ").title()
            related = [(SETS[f][0].format(s), SETS[f][4].format(nice)) for f in SETS if f != folder and s in states[f]]
            name = pattern.format(s)
            names.append(name)
            open(f"{OUT}/{name}", "w").write(page(open(f"xavier/{folder}/{s}.md").read(), folder, name, image, related))
    firms, index = firm_pages()
    for name, md in [(FIRMS_INDEX, index)] + list(firms.values()):
        names.append(name)
        open(f"{OUT}/{name}", "w").write(page(md, None, name, "og-auditors.png", []))
    for name, md in stock_pages():
        names.append(name)
        open(f"{OUT}/{name}", "w").write(page(md, None, name, "og-most-diluted.png", []))
    for p in glob.glob(f"{OUT}/top-401k-auditors-*.html"):  # firm names on the state pages lead to the firm's own page
        t = open(p).read()
        for firm, (name, _) in firms.items():
            t = t.replace(f"<td>{html.escape(firm, quote=False)}</td>", f'<td><a href="{name}">{html.escape(firm, quote=False)}</a></td>')
        t = t.replace("</main>", f'<p><a href="{FIRMS_INDEX}">The 100 busiest 401(k) audit firms in the US</a></p>\n</main>')
        open(p, "w").write(t)
    for name in names:  # every link between our own pages must exist
        for u in re.findall(r'href="([^":]+?)(?:\?[^"]*)?"', open(f"{OUT}/{name}").read()):
            if u not in names + LIVE:
                raise SystemExit(f"{name} links to missing {u}")
    urls = "".join(f"<url><loc>{SITE}{'' if n == 'index.html' else n}</loc></url>\n" for n in LIVE + names)
    open(f"{OUT}/sitemap.xml", "w").write(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls}</urlset>\n')
    open(f"{OUT}/robots.txt", "w").write(f"User-agent: *\nAllow: /\n\nSitemap: {SITE}sitemap.xml\n")
    open(f"{OUT}/{KEY}.txt", "w").write(KEY)
    print(len(names), "pages")


if __name__ == "__main__":
    main()
