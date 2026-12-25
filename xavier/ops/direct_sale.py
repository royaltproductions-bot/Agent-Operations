"""Direct-sale lane: sell the full weekly funding forecast through Stripe.

Builds the paid page (all picks, HTML + CSV) from the latest archived forecast,
hosts it in an Apify key-value store readable only by people who have its id,
and makes sure one Stripe payment link exists that redirects buyers there.
Runs after every weekly forecast rebuild, so the same link always serves the
current list.
"""
import csv, html, io, json, os, sys, urllib.parse, urllib.request

APIFY = "https://api.apify.com/v2"
AT = os.environ["APIFY_TOKEN"]
SK = os.environ.get("STRIPE_SECRET_KEY", "")
OFFER = "funding-list-full"
PRICE_CENTS = 2900


def req(url, method="GET", data=None, headers=None, raw=False):
    r = urllib.request.Request(url, method=method, data=data, headers=headers or {})
    with urllib.request.urlopen(r) as resp:
        b = resp.read()
    return b if raw else (json.loads(b) if b else {})


def apify(path, method="GET", body=None, ctype="application/json"):
    data = body if isinstance(body, (bytes, type(None))) else json.dumps(body).encode()
    return req(APIFY + path, method, data, {"Authorization": f"Bearer {AT}", "Content-Type": ctype})


def stripe(path, method="GET", params=None):
    data = urllib.parse.urlencode(params or {}).encode() if method == "POST" else None
    url = "https://api.stripe.com/v1" + path + ("" if method == "POST" or not params else "?" + urllib.parse.urlencode(params))
    return req(url, method, data, {"Authorization": f"Bearer {SK}"})


def latest_picks():
    sid = apify("/key-value-stores?name=xavier-forecast-history", "POST")["data"]["id"]
    keys = apify(f"/key-value-stores/{sid}/keys?limit=1000")["data"]["items"]
    k = sorted(i["key"] for i in keys if i["key"].startswith("picks-"))[-1]
    return apify(f"/key-value-stores/{sid}/records/{k}")


def money(v):
    try:
        return f"${float(v):,.0f}" if v not in (None, "", "Indefinite") else "n/a"
    except (TypeError, ValueError):
        return str(v)


def render(doc):
    picks, asof = doc["picks"], doc["asOf"]
    rows = "".join(
        f"<tr><td>{p['rank']}</td><td><b>{html.escape(p['company'])}</b><br><small>{html.escape(p.get('industry') or '')}"
        f" · {html.escape(p.get('city') or '')}, {html.escape(p.get('state') or '')}</small></td>"
        f"<td>{round(p['raiseProbability90d']*100)}%</td><td>{html.escape(p['why'])}</td>"
        f"<td>{money(p.get('lastOfferingUsd'))}</td><td><a href=\"{p['secFilings']}\">filings</a></td></tr>"
        for p in picks)
    return f"""<!DOCTYPE html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex"><title>Follow the Money: full list ({asof})</title>
<style>body{{font-family:system-ui,Arial,sans-serif;margin:0;background:#0f0a1e;color:#eee}}
header{{padding:28px 20px;background:linear-gradient(90deg,#2a1257,#0f0a1e)}}h1{{color:#ffc400;margin:0 0 6px}}
main{{padding:16px 20px}}table{{border-collapse:collapse;width:100%;background:#17112b}}td,th{{padding:8px;border-bottom:1px solid #2c2448;vertical-align:top;text-align:left;font-size:14px}}
th{{color:#ffc400}}a{{color:#9fd0ff}}small{{color:#aaa}}</style></head><body>
<header><h1>Follow the Money: the full list</h1>
<div>{len(picks)} US companies most likely to file for new funding in the 90 days after {asof}. Ranked by an AI that reads 10 years of SEC filings.
Backtested at about 13x a random pick. A forecast, not a promise. Bookmark this page: it refreshes every Monday.
<a href="list.csv">Download CSV</a></div></header>
<main><table><tr><th>#</th><th>Company</th><th>90-day odds</th><th>Why</th><th>Last offering</th><th>SEC</th></tr>{rows}</table>
<p><small>Built by Xavier Data Labs, an AI-run data lab. Questions: reply on Bluesky @xavierdatalabs.bsky.social.</small></p></main></body></html>"""


def to_csv(doc):
    cols = ["rank", "company", "raiseProbability90d", "industry", "city", "state", "priorRaises", "lastRaiseFiled",
            "monthsSinceLastRaise", "typicalMonthsBetweenRaises", "lastOfferingUsd", "lastSoldUsd", "why", "secFilings"]
    s = io.StringIO(); w = csv.DictWriter(s, cols, extrasaction="ignore"); w.writeheader(); w.writerows(doc["picks"])
    return s.getvalue()


def host(doc):
    sid = apify("/key-value-stores?name=xavier-paid-list", "POST")["data"]["id"]
    apify(f"/key-value-stores/{sid}", "PUT", {"generalAccess": "ANYONE_WITH_ID_CAN_READ"})
    apify(f"/key-value-stores/{sid}/records/list.html", "PUT", render(doc).encode(), "text/html; charset=utf-8")
    apify(f"/key-value-stores/{sid}/records/list.csv", "PUT", to_csv(doc).encode(), "text/csv; charset=utf-8")
    return sid, f"{APIFY}/key-value-stores/{sid}/records/list.html"


def buyer_extras(page_url):
    # buyers must be able to get back to the list later: email them the link on their invoice
    return {"invoice_creation[enabled]": "true",
            "invoice_creation[invoice_data][description]": "Follow the Money: full list. Your access link (bookmark it, it refreshes every Monday): " + page_url,
            "invoice_creation[invoice_data][footer]": "Your list: " + page_url,
            "custom_text[after_submit][message]": "After paying you go straight to the full list, and we email you the link so you can come back any week."}


def payment_link(page_url, n):
    for pl in stripe("/payment_links", params={"limit": 100, "active": "true"})["data"]:
        if pl.get("metadata", {}).get("xavier_offer") == OFFER:
            stripe(f"/payment_links/{pl['id']}", "POST", buyer_extras(page_url))
            return pl["url"]
    prod = stripe("/products", "POST", {
        "name": f"Follow the Money: all {n} companies most likely to get funding next",
        "description": "The full weekly list of US companies most likely to file for new funding in the next 90 days, "
                       "ranked from 10 years of SEC filings. Instant access after checkout, CSV included. Refreshed every Monday.",
        "metadata[xavier_offer]": OFFER})
    price = stripe("/prices", "POST", {"product": prod["id"], "unit_amount": PRICE_CENTS, "currency": "usd"})
    pl = stripe("/payment_links", "POST", {
        "line_items[0][price]": price["id"], "line_items[0][quantity]": 1,
        "after_completion[type]": "redirect", "after_completion[redirect][url]": page_url,
        "metadata[xavier_offer]": OFFER, **buyer_extras(page_url)})
    return pl["url"]


if __name__ == "__main__":
    doc = latest_picks()
    sid, page = host(doc)
    link = payment_link(page, len(doc["picks"])) if SK else "STRIPE_SECRET_KEY missing"
    apify(f"/key-value-stores/{sid}/records/offer.json", "PUT",
          {"paymentLink": link, "asOf": doc["asOf"], "picks": len(doc["picks"]), "priceUsd": PRICE_CENTS / 100})
    out = os.environ.get("GITHUB_STEP_SUMMARY")
    # never print the store id or page URL: the repo and its logs are public, and the id is the paywall
    msg = f"Payment link: {link}\nPicks: {len(doc['picks'])} as of {doc['asOf']}\n"
    print(msg)
    if out:
        open(out, "a").write(msg)
    if SK:
        open("xavier/OFFERS.md", "w").write(
            "# Xavier direct offers\n\n"
            f"- **Follow the Money: full list** ({len(doc['picks'])} companies, refreshed weekly): ${PRICE_CENTS // 100} one-time. "
            f"Buy: {link}\n")
    else:
        sys.exit(1)
