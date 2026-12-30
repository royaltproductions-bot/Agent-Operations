"""Link every state page from the main page it belongs to, so visitors and Google can find them.

Google lists our main pages but did not know the state pages existed. Safe to rerun: the old block is
replaced. Run from the repo root after search_pages.py, then upload the three pages to the Space.
"""
import glob, html, os, re
S = "xavier/site/"
PAGES = {"audit.html": ("companies-needing-401k-audit-", "See free companies in your state", r"<title>(.+?) companies that now"),
         "auditors.html": ("top-401k-auditors-", "Top 401(k) auditors, state by state", r"<title>Top 401\(k\) auditors in (.+?) \("),
         "money-map.html": ("most-funded-companies-", "Most funded companies, state by state", r"<title>(.+?) companies that got")}
A, Z = "<!--state-links-->", "<!--/state-links-->"
for page, (prefix, head, pat) in PAGES.items():
    links = []
    for f in glob.glob(f"{S}search/{prefix}*.html"):
        if f.endswith("-by-state.html"): continue
        m = re.search(pat, open(f).read())
        assert m, f
        links.append((html.unescape(m[1]), os.path.basename(f)))
    links.sort()
    block = (f'{A}<h2>{head}</h2>\n<p>' + ' · '.join(f'<a href="{u}">{html.escape(n)}</a>' for n, u in links) + f'</p>{Z}\n')
    t = open(S + page).read()
    t = re.sub(re.escape(A) + ".*?" + re.escape(Z) + "\n?", "", t, flags=re.S)
    assert t.count("</main>") == 1, page
    open(S + page, "w").write(t.replace("</main>", block + "</main>"))
    print(page, len(links), links[0], links[-1])
