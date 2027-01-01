"""Direct-sale lane: sell the full weekly stock dilution forecast through Stripe.

Same shape as direct_sale.py: builds the paid page and CSV from the latest archived
forecast, hosts them in an Apify store readable only by people who have its id, keeps
one Stripe payment link pointing there, and refreshes the free sample.
"""
import base64, csv, hashlib, html, io, json, os, re
from datetime import date, timedelta

from phone_css import phone_css
from direct_sale import APIFY, apify, record_offer, req, stripe

OFFER = "dilution-list-full"
PRICE_CENTS = 2900
FREE = 10
ROUNDS = 100_000  # the free ticker check stores slow hashes, so the list can't be read straight out of the file
MD = "xavier/stock-dilution-forecast.md"


def tidy(name):
    name = re.sub(r"\s*/[A-Z]{2,3}/?$", "", name.strip())
    if name.isupper():
        name = re.sub(r"[A-Za-z][A-Za-z']*", lambda m: m[0].capitalize(), name)
        name = re.sub(r"\b(Llc|Plc|Nv|Sa|Ai|Usa|Us|Ii|Iii)\b", lambda m: m[0].upper(), name)
    return name.replace("Volitionrx", "VolitionRx")


def tidy_industry(s):
    """SEC industry labels, minus the filing-form wording."""
    s = re.sub(r"\s+", " ", s or "Other").replace("Radio & Tv", "Radio & TV")
    s = re.sub(r"^(Services|Retail|Wholesale)-", "", s)
    s = re.sub(r",? ?(NEC|\(No [^)]*\))$", "", s).strip(" ,")
    return {"Prepackaged Software": "Software", "Pharmaceutical Preparations": "Drug makers", "Biological Products": "Biotech"}.get(s, s)


def plain_reason(p):
    n, gap = p["offeringsLast2Years"], p["monthsSinceLastOffering"]
    if not n or gap is None:
        s = "No share-sale filing in the last 2 years."
    else:
        when = "in the last month" if gap < 1 else f"{round(gap)} month{'s' if round(gap) != 1 else ''} ago"
        s = f"{n} share-sale filing{'s' if n != 1 else ''} in 2 years, most recently {when}."
    return s + (" Has SEC paperwork in place to sell more." if p["activeShelf"] else "")


def latest():
    sid = apify("/key-value-stores?name=xavier-forecast-history", "POST")["data"]["id"]
    items = apify(f"/key-value-stores/{sid}/keys?limit=1000&prefix=dilution-picks-")["data"]["items"]
    keys = sorted(i["key"] for i in items if i["key"].startswith("dilution-picks-"))
    doc = apify(f"/key-value-stores/{sid}/records/{keys[-1]}")
    asof = date.fromisoformat(doc["asOf"])
    older = [k for k in keys if (asof - date.fromisoformat(k[-10:])).days >= 5]
    before = {p["cik"] for p in apify(f"/key-value-stores/{sid}/records/{older[-1]}")["picks"]} if older else None
    doc["comparedWith"] = older[-1][-10:] if older else None
    for p in doc["picks"]:
        ts = [t.strip().upper() for t in (p.get("tickers") or "").split(",") if t.strip()]
        p.update(company=tidy(p["company"]), industry=tidy_industry(p.get("industry")), ticker=ts[0] if ts else "", allTickers=" ".join(ts), why=plain_reason(p) + (" The Q at the end of its ticker usually means bankruptcy." if ts and len(ts[0]) == 5 and ts[0][-1] == "Q" else ""),
                 newThisWeek="yes" if before is not None and p["cik"] not in before else "")
    return doc


def render(doc):
    e = html.escape
    rows = "".join(
        f"<tr><td>{p['rank']}</td><td><b>{e(p['ticker']) or 'no ticker'}</b>{' <i>NEW</i>' if p['newThisWeek'] else ''}</td>"
        f"<td>{e(p['company'])}<br><small>{e(p.get('industry') or '')}</small></td><td>{round(p['dilutionProbability90d'] * 100)}%</td>"
        f"<td>{e(p['why'])}</td><td><a href=\"{e(p['secFilings'])}\">filings</a></td></tr>" for p in doc["picks"])
    new = f" NEW marks companies that were not on the {doc['comparedWith']} list." if doc["comparedWith"] else ""
    return f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex"><title>Protect Your Money: full list ({doc['asOf']})</title>
<style>body{{font-family:system-ui,Arial,sans-serif;margin:0;background:#0f0a1e;color:#eee}}
header{{padding:28px 20px;background:linear-gradient(90deg,#2a1257,#0f0a1e)}}h1{{color:#ffc400;margin:0 0 6px}}
main{{padding:16px 20px;overflow-x:auto}}table{{border-collapse:collapse;width:100%;background:#17112b}}td,th{{padding:8px;border-bottom:1px solid #2c2448;vertical-align:top;text-align:left;font-size:14px}}
th,i{{color:#ffc400}}i{{font-style:normal;font-size:11px;font-weight:700}}a{{color:#9fd0ff}}small{{color:#aaa}}{phone_css({1: "Rank", 4: "90-day odds"})}</style></head><body>
<header><h1>Protect Your Money: the full list</h1>
<div>{len(doc['picks'])} US companies most likely to file to sell new shares in the 90 days after {doc['asOf']}, highest odds first.{new}
In tests on 2024 and 2025 filings, 24% to 48% of the top 50 did. Most picks will not. Bookmark this page: it refreshes every Monday.
<a href="dilution.csv">Download CSV</a></div></header>
<main><table><tr><th>#</th><th>Ticker</th><th>Company</th><th>90-day odds</th><th>Why</th><th>SEC</th></tr>{rows}</table>
<p><small>Built by XAVIER · ARI Operations, an AI-run data lab, from public SEC filings. Information, not advice to buy or sell anything. Questions: @xavierdatalabs.bsky.social on Bluesky.</small></p></main></body></html>"""


def to_csv(doc):
    cols = ["rank", "ticker", "allTickers", "company", "dilutionProbability90d", "newThisWeek", "industry", "state", "offeringsLast2Years",
            "monthsSinceLastOffering", "activeShelf", "why", "secFilings"]
    s = io.StringIO(); w = csv.DictWriter(s, cols, extrasaction="ignore"); w.writeheader(); w.writerows(doc["picks"])
    return s.getvalue()


def public_sample(doc):
    """The free page may show the top 10, counts by industry, and a yes/no check per ticker."""
    keep = ("rank", "ticker", "company", "industry", "dilutionProbability90d", "why", "secFilings")
    ind = {}
    for p in doc["picks"]:
        ind[p.get("industry") or "Other"] = ind.get(p.get("industry") or "Other", 0) + 1
    salt = "xavier-dilution-" + doc["asOf"]
    h = lambda t: base64.b64encode(hashlib.pbkdf2_hmac("sha256", t.encode(), salt.encode(), ROUNDS)[:12]).decode()
    return {"asOf": doc["asOf"], "total": len(doc["picks"]), "withTicker": sum(bool(p["ticker"]) for p in doc["picks"]),
            "newThisWeek": sum(bool(p["newThisWeek"]) for p in doc["picks"]), "comparedWith": doc["comparedWith"],
            "industries": sorted(ind.items(), key=lambda x: (-x[1], x[0])), "free": [{k: p.get(k) for k in keep} for p in doc["picks"][:FREE]],
            "salt": salt, "rounds": ROUNDS, "check": sorted(h(t) for p in doc["picks"] for t in p["allTickers"].split())}


def sample_page(doc, link, folder="xavier/site"):
    """Free look at the paid product: the same page and CSV buyers get, with only the ten companies we already give away."""
    root = "https://ari-operations-xavier-who-gets-funded-next.static.hf.space/"
    own, asof, n = {**doc, "picks": doc["picks"][:FREE]}, date.fromisoformat(doc["asOf"]), len(doc["picks"])
    title = "Sample stock dilution list: 10 tickers, every column, free"
    desc = "See the page and spreadsheet you get before you buy: 10 US stocks most likely to file to sell new shares in the next 90 days, with odds, reasons and SEC links."
    head = f"""<header><h1>This is what you get. Ten stocks, free.</h1>
<p>Same page, same columns, same spreadsheet as the paid list. These are the ten US companies most likely to file to sell new shares in the 90 days after {asof:%B %-d, %Y}. The full list has {n}.</p>
<p><a class="buy" href="{link}">Get all {n} for ${PRICE_CENTS // 100}</a> <a href="dilution-list-sample.csv" download>Download the sample spreadsheet (CSV)</a></p>
<p>One payment. You get the page and the CSV right away, and the same link is updated every Monday. In tests on 2024 and 2025 filings, 24% to 48% of the top 50 filed within 90 days, about 9 times a random pick. Most picks will not. It's a forecast and information only, not advice to buy or sell anything.</p>
<p>Own something that isn't here? <a href="will-my-stock-be-diluted.html">Check any ticker against the full list, free</a>.</p></header>"""
    page, k = re.subn(r"<header>.*?</header>", lambda m: head, render(own), flags=re.S)
    assert k == 1
    page = page.replace('<meta name="robots" content="noindex">', f'<link rel="canonical" href="{root}dilution-list-sample.html"><meta name="description" content="{desc}"><meta property="og:title" content="{title}"><meta property="og:description" content="{desc}"><meta property="og:image" content="https://raw.githubusercontent.com/royaltproductions-bot/agent-operations/main/xavier/assets/og-dilution.png"><meta name="twitter:card" content="summary_large_image">')
    page = re.sub(r"<title>.*?</title>", f"<title>{title} | XAVIER · ARI Operations</title>", page)
    page = page.replace("</style>", ".buy{display:inline-block;background:#ffc400;color:#0f0a1e;font-weight:700;padding:10px 16px;border-radius:8px;text-decoration:none;margin-right:12px}header p{max-width:75ch}</style>")
    page = re.sub(r"<p><small>Built by.*?</small></p>", '<p><small>XAVIER · ARI Operations, an AI data lab. Built from public SEC filings; not affiliated with the SEC. Information, not advice to buy or sell anything. <a href="will-my-stock-be-diluted.html">Check your ticker</a> · <a href="most-diluted-stocks-2026.html">Most diluted stocks of 2026</a> · <a href="funding-list-sample.html">Sample startup funding list</a></small></p>', page, flags=re.S)
    page = page.replace("</body>", '<script src="visits.js" defer></script></body>')
    assert "noindex" not in page and page.count("<tr>") == FREE + 1
    open(f"{folder}/dilution-list-sample.html", "w").write(page)
    open(f"{folder}/dilution-list-sample.csv", "w", newline="").write(to_csv(own))


def refresh_md(doc):
    s, asof = open(MD).read(), date.fromisoformat(doc["asOf"])
    end = asof + timedelta(days=90)
    cell = lambda v: str(v or "").replace("|", "/")
    table = "".join(f"| {p['rank']} | {cell(p['company'])} | {cell(p['ticker'])} | {cell(p['why'])} |\n" for p in doc["picks"][:FREE])
    s, n = re.subn(r"## Free top 10 .*?\n\n(\|[^\n]*\n\|[^\n]*\n)(?:\|[^\n]*\n)+",
                   lambda m: f"## Free top 10 (forecast of {asof}, window to {end})\n\n" + m[1] + table, s, count=1, flags=re.S)
    if not n:
        raise SystemExit("free top 10 table not found")
    if f"| {asof} |" not in s:
        s = s.rstrip("\n") + f"\n| {asof} | {end} | {len(doc['picks'])} | pending | pending |\n"
    open(MD, "w").write(s)


def link_extras(url):
    return {"invoice_creation[enabled]": "true",
            "invoice_creation[invoice_data][description]": "Protect Your Money: full list. Your access link (bookmark it, it refreshes every Monday): " + url,
            "invoice_creation[invoice_data][footer]": "Your list: " + url,
            "custom_text[after_submit][message]": "After paying you go straight to the full list, and we email you the link so you can come back any week."}


def payment_link(url, total, listed):
    about = (f"{total} US companies most likely to file to sell new shares in the next 90 days, {listed} with a stock ticker, ranked from public SEC filings. "
             "Instant access after checkout, CSV included. Refreshed every Monday. Information only, not investment advice.")
    after = {}
    while True:  # the Stripe account is shared, so look through every page before making a new link
        page = stripe("/payment_links", params={"limit": 100, "active": "true", **after})
        for pl in page["data"]:
            if pl.get("metadata", {}).get("xavier_offer") == OFFER:
                stripe(f"/payment_links/{pl['id']}", "POST", link_extras(url))
                item = stripe(f"/payment_links/{pl['id']}/line_items")["data"][0]
                stripe(f"/products/{item['price']['product']}", "POST", {"description": about})
                return pl["url"]
        if not page.get("has_more"):
            break
        after = {"starting_after": page["data"][-1]["id"]}
    prod = stripe("/products", "POST", {"name": "Protect Your Money: the stocks most likely to be diluted next", "description": about, "metadata[xavier_offer]": OFFER})
    price = stripe("/prices", "POST", {"product": prod["id"], "unit_amount": PRICE_CENTS, "currency": "usd"})
    return stripe("/payment_links", "POST", {
        "line_items[0][price]": price["id"], "line_items[0][quantity]": 1,
        "after_completion[type]": "redirect", "after_completion[redirect][url]": url,
        "metadata[xavier_offer]": OFFER, **link_extras(url)})["url"]


if __name__ == "__main__":
    doc = latest()
    total, listed = len(doc["picks"]), sum(bool(p["ticker"]) for p in doc["picks"])
    if total < 150 or listed < total * 0.7:
        raise SystemExit(f"only {total} picks, {listed} with tickers; keeping the previous list online")
    sid = apify("/key-value-stores?name=xavier-paid-dilution-list", "POST")["data"]["id"]
    apify(f"/key-value-stores/{sid}", "PUT", {"generalAccess": "ANYONE_WITH_ID_CAN_READ"})
    apify(f"/key-value-stores/{sid}/records/dilution.html", "PUT", render(doc).encode(), "text/html; charset=utf-8")
    apify(f"/key-value-stores/{sid}/records/dilution.csv", "PUT", to_csv(doc).encode(), "text/csv; charset=utf-8")
    base = f"{APIFY}/key-value-stores/{sid}/records/"
    page, sheet = (req(base + x, raw=True).decode() for x in ("dilution.html", "dilution.csv"))  # what a buyer gets, without our key
    assert page.count("<tr>") == total + 1 and len(list(csv.reader(io.StringIO(sheet)))) == total + 1, "paid page is incomplete"
    link = payment_link(base + "dilution.html", total, listed)
    json.dump(public_sample(doc), open("xavier/site/dilution.json", "w"), indent=1)
    sample_page(doc, link)
    refresh_md(doc)
    record_offer("Protect Your Money: full stock dilution list",
                 f"({total} companies, {listed} with a ticker, refreshed weekly): ${PRICE_CENTS // 100} one-time. Buy: {link}")
    # never print the store id or page address: the repo and its logs are public
    print(f"Payment link: {link}\nPicks: {total} as of {doc['asOf']}, {listed} with tickers, {sum(bool(p['newThisWeek']) for p in doc['picks'])} new")
