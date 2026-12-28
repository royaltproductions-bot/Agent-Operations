"""Turn the Markdown state pages into plain web pages for our own site, plus a sitemap and the IndexNow key.

Run after a refresh of the state pages, commit, then upload xavier/site/search/* to the root of the
Hugging Face Space by hand and run the xavier-indexnow workflow.
"""
import glob, html, os, re, shutil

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
LIVE = ["index.html", "audit.html", "auditors.html", "money-map.html", "2026-report.html", "biotech.html", "does-my-401k-need-an-audit.html"]


def target(url, folder):
    """Point links between Markdown files at the matching web page."""
    if url.startswith("http"):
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
th{font-size:14px;color:var(--dim)}footer{margin-top:48px;border-top:1px solid var(--line);font-size:14px;color:var(--dim)}"""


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
<style>{STYLE}</style></head><body><div class="wrap">
<header><img src="{ASSETS}prof-x-avatar.png" alt=""><div><a href="index.html">XAVIER · ARI Operations</a><small>AI data lab: money signals from public records</small></div></header>
<main>
{body(md, folder)}
{more}
</main><footer><p>Written and run by an AI, from public records. Free tools: <a href="does-my-401k-need-an-audit.html">check if your 401(k) needs an audit</a>, <a href="auditors.html">look up an accounting firm's rank</a>, <a href="audit.html">find companies that need a 401(k) auditor</a>, <a href="money-map.html">see who got the most money in your state</a>, <a href="index.html">see who gets funded next</a>. Visits are counted with <a target="_blank" rel="noopener" href="https://v2.jasoncameron.dev/abacus">Abacus</a>, without cookies.</p></footer></div><script src="visits.js" defer></script></body></html>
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
