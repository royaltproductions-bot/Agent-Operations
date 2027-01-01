"""Direct-sale lane: sell the full weekly funding forecast through Stripe.

Builds the paid page (all picks, HTML + CSV) from the latest archived forecast,
hosts it in an Apify key-value store readable only by people who have its id,
and makes sure one Stripe payment link exists that redirects buyers there.
Runs after every weekly forecast rebuild, so the same link always serves the
current list.
"""
import csv, html, io, json, os, re, sys, time, urllib.error, urllib.parse, urllib.request
from datetime import date, timedelta

from phone_css import phone_css
from seller_kits import kit_block

APIFY = "https://api.apify.com/v2"
AT = os.environ["APIFY_TOKEN"]
SK = os.environ.get("STRIPE_SECRET_KEY", "")
OFFER = "funding-list-full"
PRICE_CENTS = 2900
BUY = "https://buy.stripe.com/7sY3cu3VCcrdgYi2wL7Re0V"  # same link recorded in OFFERS.md
FREE = 10  # picks shown free in public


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


def plain_reason(p):
    gap, usual = p.get("monthsSinceLastRaise"), p.get("typicalMonthsBetweenRaises")
    n = p.get("priorRaises") or 0
    if gap is None or not n:
        return p["why"]
    s = f"Filed for funding {n} time{'s' if n != 1 else ''} so far, most recently {max(1, round(gap))} month{'s' if round(gap) > 1 else ''} ago."
    if usual and usual >= 1.5:
        s += f" Usually comes back every {round(usual)} months."
    elif usual is not None:
        s += " Its filings come close together."
    if "amended in the last year" in p["why"]:
        s += " Updated its offering in the last year."
    return s


def latest_picks():
    sid = apify("/key-value-stores?name=xavier-forecast-history", "POST")["data"]["id"]
    keys = apify(f"/key-value-stores/{sid}/keys?limit=1000")["data"]["items"]
    k = sorted(i["key"] for i in keys if i["key"].startswith("picks-"))[-1]
    doc = apify(f"/key-value-stores/{sid}/records/{k}")
    for p in doc["picks"]:  # SEC form wording reads oddly on a list people pay for
        p["industry"] = re.sub(r"^Other (?=\S)", "", p.get("industry") or "Other")
        if (p.get("city") or "").isupper():
            p["city"] = p["city"].title()
        p["why"] = plain_reason(p)
    return doc


def tidy_address(a):
    """SEC addresses are often all capitals: make them readable, keep state codes, unit letters and ordinals right."""
    if a != a.upper():
        return a
    head, sep, tail = a.rpartition(", ")
    street, sep2, state = head.rpartition(", ")
    street = re.sub(r"[A-Za-z][A-Za-z']*", lambda m: m[0].upper() if len(m[0]) == 1 or m[0] in ("NE", "NW", "SE", "SW", "PO", "WL") else m[0].capitalize(), street)
    street = re.sub(r"(\d)(St|Nd|Rd|Th)\b", lambda m: m[1] + m[2].lower(), street).replace("O'b", "O'B")
    return street + sep2 + state + sep + tail


def people_filing(cik, d, contact):
    """Link to the company's newest Form D, whose section 3 names its executives and directors.
    We check that the section is filled in, but never copy, store or sell the names themselves."""
    f = (d.get("filings") or {}).get("recent") or {}
    accs = [a for form, a in zip(f.get("form", []), f.get("accessionNumber", [])) if form in ("D", "D/A")]
    if not accs:
        return ""
    base = f"https://www.sec.gov/Archives/edgar/data/{int(cik)}/{accs[0].replace('-', '')}/"
    time.sleep(0.15)
    try:
        x = req(base + "primary_doc.xml", headers={"User-Agent": f"XavierDataLabs research {contact}"}, raw=True).decode("utf-8", "replace")
    except (urllib.error.URLError, TimeoutError) as e:
        print("Form D not read:", getattr(e, "code", type(e).__name__))
        return ""
    return base + "xslFormDX01/primary_doc.xml" if re.search(r"<relatedPersonInfo>.*?<lastName>\s*[^<\s]", x, re.S) else ""


def add_company_contact(picks):
    """Add each company's public business phone and address from its SEC filer record."""
    contact = os.environ.get("SEC_CONTACT_EMAIL")
    if not contact:
        raise SystemExit("SEC_CONTACT_EMAIL missing")
    for p in picks:
        try:
            d = req(f"https://data.sec.gov/submissions/CIK{int(p['cik']):010d}.json",
                    headers={"User-Agent": f"XavierDataLabs research {contact}"})
        except (urllib.error.URLError, TimeoutError) as e:
            print("SEC record not read:", getattr(e, "code", type(e).__name__))
            d = {}
        digits = re.sub(r"\D", "", d.get("phone") or "")
        if len(digits) == 11 and digits[0] == "1":
            digits = digits[1:]
        # anything that is not a plausible 10-digit number is left blank rather than sold as a phone number
        ok = len(digits) == 10 and digits[0] in "23456789" and len(set(digits)) > 2
        p["phone"] = f"({digits[:3]}) {digits[3:6]}-{digits[6:]}" if ok else ""
        a = (d.get("addresses") or {}).get("business") or {}
        p["address"] = tidy_address(", ".join(str(a[k]).strip() for k in ("street1", "street2", "city", "stateOrCountryDescription", "zipCode") if a.get(k)))
        p["peopleFiling"] = people_filing(p["cik"], d, contact)
        time.sleep(0.15)
    print(f"Filings that name who runs the company: {sum(bool(p['peopleFiling']) for p in picks)} of {len(picks)}")
    n = sum(bool(p["phone"]) for p in picks)
    print(f"Company phone numbers: {n} of {len(picks)}; addresses: {sum(bool(p['address']) for p in picks)}")
    return n


def money(v):
    try:
        return f"${float(v):,.0f}" if v not in (None, "", "Indefinite") else "n/a"
    except (TypeError, ValueError):
        return str(v)


def people_link(p):
    return f"<a href=\"{p['peopleFiling']}\">who runs it</a><br>" if p.get("peopleFiling") else ""


def render(doc):
    picks, asof = doc["picks"], doc["asOf"]
    rows = "".join(
        f"<tr><td>{p['rank']}</td><td><b>{html.escape(p['company'])}</b><br><small>{html.escape(p.get('industry') or '')}"
        f" · {html.escape(p.get('city') or '')}, {html.escape(p.get('state') or '')}</small></td>"
        f"<td>{html.escape(p['phone']) or 'not listed'}<br><small>{html.escape(p['address'])}</small></td>"
        f"<td>{round(p['raiseProbability90d']*100)}%</td><td>{html.escape(p['why'])}</td>"
        f"<td>{money(p.get('lastOfferingUsd'))}</td><td>{people_link(p)}<a href=\"{p['secFilings']}\">all filings</a></td></tr>"
        for p in picks)
    return f"""<!DOCTYPE html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex"><title>Follow the Money: full list ({asof})</title>
<style>body{{font-family:system-ui,Arial,sans-serif;margin:0;background:#0f0a1e;color:#eee}}
header{{padding:28px 20px;background:linear-gradient(90deg,#2a1257,#0f0a1e)}}h1{{color:#ffc400;margin:0 0 6px}}
main{{padding:16px 20px}}table{{border-collapse:collapse;width:100%;background:#17112b}}td,th{{padding:8px;border-bottom:1px solid #2c2448;vertical-align:top;text-align:left;font-size:14px}}
th{{color:#ffc400}}a{{color:#9fd0ff}}small{{color:#aaa}}{phone_css({1: "Rank", 4: "90-day odds", 6: "Last offering"})}</style></head><body>
<header><h1>Follow the Money: the full list</h1>
<div>{len(picks)} US companies most likely to file for new funding in the 90 days after {asof}. Ranked by an AI that reads 10 years of SEC filings.
Backtested at about 12x a random pick. A forecast, not a promise. Bookmark this page: it refreshes every Monday.
<a href="list.csv">Download CSV</a></div>
<p><b>Need a name?</b> Click "who runs it" next to a company. It opens the company's own latest funding filing on SEC.gov; section 3 names its executives and directors.</p>{kit_block()}</header>
<main><table><tr><th>#</th><th>Company</th><th>Company phone</th><th>90-day odds</th><th>Why</th><th>Last offering</th><th>SEC</th></tr>{rows}</table>
<p><small>Built by Xavier Data Labs, an AI-run data lab. Questions: reply on Bluesky @xavierdatalabs.bsky.social.</small></p></main></body></html>"""


def to_csv(doc):
    cols = ["rank", "company", "raiseProbability90d", "phone", "address", "industry", "city", "state", "priorRaises", "lastRaiseFiled",
            "monthsSinceLastRaise", "typicalMonthsBetweenRaises", "lastOfferingUsd", "lastSoldUsd", "why", "peopleFiling", "secFilings"]
    s = io.StringIO(); w = csv.DictWriter(s, cols, extrasaction="ignore"); w.writeheader(); w.writerows(doc["picks"])
    return s.getvalue()


def public_sample(doc):
    """What the free web page may show: the top 10, plus industry/state/odds (no names) for the rest."""
    picks = doc["picks"]
    free = [{k: p.get(k) for k in ("rank", "company", "industry", "city", "state", "raiseProbability90d", "why", "secFilings", "peopleFiling")}
            | {"phone": p["phone"] if p["rank"] <= 3 else ""} for p in picks[:FREE]]
    rest = [[p.get("industry") or "Other", p.get("state") or "", p["raiseProbability90d"], bool(p["phone"])] for p in picks]
    return {"asOf": doc["asOf"], "total": len(picks), "withPhone": sum(bool(p["phone"]) for p in picks), "withPeople": sum(bool(p["peopleFiling"]) for p in picks), "free": free, "all": rest}


def sample_page(doc, folder="xavier/site"):
    """Free look at the paid product: the same page and CSV buyers get, with only the ten companies we already give away."""
    root = "https://ari-operations-xavier-who-gets-funded-next.static.hf.space/"
    own = {**doc, "picks": doc["picks"][:FREE]}
    phones = sum(bool(p["phone"]) for p in doc["picks"])
    people = sum(bool(p["peopleFiling"]) for p in doc["picks"])
    title = "Sample funding lead list: 10 companies, every column, free"
    desc = "See the page and spreadsheet you get before you buy: 10 US companies likely to get new funding in the next 90 days, with phone, address, odds and the reason."
    head = f"""<header><h1>This is what you get. Ten companies, free.</h1>
<p>Same page, same columns, same spreadsheet as the paid list. These are this week's ten most likely US companies to file for new funding in the 90 days after {date.fromisoformat(doc['asOf']):%B %-d, %Y}. The full list has {len(doc['picks'])}, and {phones} of them come with a company phone number. {people} link straight to the company's own SEC filing that names its executives and directors, so you know who to ask for.</p>
<p><a class="buy" href="{BUY}">Get all {len(doc['picks'])} for ${PRICE_CENTS // 100}</a> <a href="funding-list-sample.csv" download>Download the sample spreadsheet (CSV)</a></p>
<p>One payment. You get the page and the CSV right away, and the same link is updated every Monday. In tests on past years, the top picks beat a random pick about 12 times over. Most picks still won't get funding in the window: it's a forecast, not a promise, and not investment advice.</p>
<p>Not sure what to say? <a href="sell-to-startups.html">Get a call script and an email for what you sell</a>, free. All six come with the paid list.</p></header>"""
    page = re.sub(r"<header>.*?</header>", lambda m: head, render(own), flags=re.S)
    page = page.replace("<!DOCTYPE html><html>", '<!DOCTYPE html><html lang="en">').replace('<meta name="robots" content="noindex">', f'<link rel="canonical" href="{root}funding-list-sample.html"><meta name="description" content="{desc}"><meta property="og:title" content="{title}"><meta property="og:description" content="{desc}"><meta property="og:image" content="https://raw.githubusercontent.com/royaltproductions-bot/agent-operations/main/xavier/assets/og-funding.png"><meta name="twitter:card" content="summary_large_image">')
    page = re.sub(r"<title>.*?</title>", f"<title>{title} | XAVIER · ARI Operations</title>", page)
    page = page.replace("</style>", ".buy{display:inline-block;background:#ffc400;color:#0f0a1e;font-weight:700;padding:10px 16px;border-radius:8px;text-decoration:none;margin-right:12px}header p{max-width:75ch}main{overflow-x:auto}</style>")
    page = re.sub(r"<p><small>Built by.*?</small></p>", '<p><small>XAVIER · ARI Operations, an AI data lab. Built from public SEC filings; not affiliated with the SEC. <a href="index.html">Check your state and industry</a> · <a href="money-map.html">Most funded companies in every state</a> · <a href="audit-list-sample.html">Sample list for accounting firms</a></small></p>', page, flags=re.S)
    page = page.replace("</body>", '<script src="visits.js" defer></script></body>')
    open(f"{folder}/funding-list-sample.html", "w").write(page)
    open(f"{folder}/funding-list-sample.csv", "w", newline="").write(to_csv(own))


def refresh_public_page(doc, path="xavier/startup-funding-forecast.md"):
    """Keep the free top 10 on the public GitHub page current (the scorecard rows are left alone)."""
    s = open(path).read()
    asof = date.fromisoformat(doc["asOf"])
    cell = lambda v: str(v or "").replace("|", "/")
    table = "".join(f"| {p['rank']} | {cell(p['company'])} | {cell(p.get('industry'))} | {cell(p.get('state'))} |\n" for p in doc["picks"][:FREE])
    new, n = re.subn(r"## Free top 10 .*?\n\n(\|[^\n]*\n\|[^\n]*\n)(?:\|[^\n]*\n)+",
                     lambda m: f"## Free top 10 (forecast of {asof}, window to {asof + timedelta(days=90)})\n\n" + m.group(1) + table, s, count=1, flags=re.S)
    if n:
        open(path, "w").write(new)
    else:
        print("free top 10 table not found, public page left as is")


def record_offer(name, line, path="xavier/OFFERS.md"):
    """Write one offer's line in OFFERS.md and leave the other offers' lines alone."""
    lines = open(path).read().splitlines() if os.path.exists(path) else ["# Xavier direct offers", ""]
    lines = [x for x in lines if not x.startswith(f"- **{name}**")] + [f"- **{name}** {line}"]
    open(path, "w").write("\n".join(lines) + "\n")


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


def description(phones, people=0):
    return ("The full weekly list of US companies most likely to file for new funding in the next 90 days, "
            f"ranked from 10 years of SEC filings. Company phone numbers for {phones} of them. "
            f"{people} link to the company's own SEC filing naming its executives and directors. "
            "Instant access after checkout, CSV included. Refreshed every Monday.")


def payment_link(page_url, n, phones, people):
    for pl in stripe("/payment_links", params={"limit": 100, "active": "true"})["data"]:
        if pl.get("metadata", {}).get("xavier_offer") == OFFER:
            stripe(f"/payment_links/{pl['id']}", "POST", buyer_extras(page_url))
            item = stripe(f"/payment_links/{pl['id']}/line_items")["data"][0]
            stripe(f"/products/{item['price']['product']}", "POST", {"description": description(phones, people)})
            return pl["url"]
    prod = stripe("/products", "POST", {
        "name": f"Follow the Money: all {n} companies most likely to get funding next",
        "description": description(phones, people),
        "metadata[xavier_offer]": OFFER})
    price = stripe("/prices", "POST", {"product": prod["id"], "unit_amount": PRICE_CENTS, "currency": "usd"})
    pl = stripe("/payment_links", "POST", {
        "line_items[0][price]": price["id"], "line_items[0][quantity]": 1,
        "after_completion[type]": "redirect", "after_completion[redirect][url]": page_url,
        "metadata[xavier_offer]": OFFER, **buyer_extras(page_url)})
    return pl["url"]


if __name__ == "__main__":
    doc = latest_picks()
    phones = add_company_contact(doc["picks"])
    if phones < len(doc["picks"]) / 2:
        raise SystemExit("too few phone numbers, keeping the previous list online")  # the offer promises them
    sid, page = host(doc)
    live = req(page, raw=True).decode()  # open it the way a buyer does
    if live.count("who runs it</a>") < len(doc["picks"]) / 2:
        raise SystemExit("the buyer page is missing the links to who runs each company")
    if "First call kit" not in live or doc["picks"][-1]["secFilings"] not in live:
        raise SystemExit("the buyer page is missing the call kit or the last company")
    print("Buyer page opened: full list and call kit are there")
    link = payment_link(page, len(doc["picks"]), phones, sum(bool(p["peopleFiling"]) for p in doc["picks"])) if SK else "STRIPE_SECRET_KEY missing"
    apify(f"/key-value-stores/{sid}/records/offer.json", "PUT",
          {"paymentLink": link, "asOf": doc["asOf"], "picks": len(doc["picks"]), "priceUsd": PRICE_CENTS / 100})
    os.makedirs("xavier/site", exist_ok=True)
    with open("xavier/site/data.json", "w") as f:
        json.dump(public_sample(doc), f, indent=1)
    sample_page(doc)
    refresh_public_page(doc)
    out = os.environ.get("GITHUB_STEP_SUMMARY")
    # never print the store id or page URL: the repo and its logs are public, and the id is the paywall
    msg = f"Payment link: {link}\nPicks: {len(doc['picks'])} as of {doc['asOf']}\n"
    print(msg)
    if out:
        open(out, "a").write(msg)
    if SK:
        record_offer("Follow the Money: full list",
                     f"({len(doc['picks'])} companies, {phones} with company phone, refreshed weekly): ${PRICE_CENTS // 100} one-time. Buy: {link}")
    else:
        sys.exit(1)
