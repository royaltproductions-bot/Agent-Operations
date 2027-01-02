"""Direct-sale lane: companies whose 401(k) plan just crossed the audit line.

A plan that filed as a small plan stays small until it has more than 120 people with
balances on the first day of the plan year. The year-end 2025 count in the newest
Labor Department filings is therefore the starting count for 2026, and shows which
plans now need an auditor. Hosts the paid list (page + CSV) the same way as
direct_sale.py and writes the free sample (counts, 10 names) to the repo.
"""
import csv, datetime, html, io, json, os, re, sys
from collections import Counter

sys.path[:0] = ["xavier/ops", "xavier/forecasts"]
from audit_backtest import num, rows
from phone_css import phone_css
from direct_sale import APIFY, apify, record_offer, req, stripe

OFFER, NAME = "audit-list-2026", "New 401(k) audits: full list"
PRICE_CENTS = 9900
YEAR, LINE, FREE = 2025, 120, 10
_due = datetime.date(YEAR + 2, 7, 31)
while _due.weekday() > 4:  # a due date on a weekend moves to the next business day
    _due += datetime.timedelta(1)
DUE = f"{_due:%B} {_due.day}, {_due.year}"
STATE_PRICE_CENTS = 2900
STATE_PAGE_MIN, STATE_FREE = 30, 3  # public pages only for states with enough companies to be useful
# Single-state lists, only where the count is worth the price. Kept at 10: the Stripe account is shared and other tools read just its first 100 links.
STATES = {"CA": "California", "TX": "Texas", "FL": "Florida", "NY": "New York", "IL": "Illinois", "PA": "Pennsylvania",
          "GA": "Georgia", "NJ": "New Jersey", "MA": "Massachusetts", "VA": "Virginia"}
OTHER_PLACES = {"MN": "Minnesota", "OH": "Ohio", "MI": "Michigan", "CO": "Colorado", "AZ": "Arizona", "MD": "Maryland", "NC": "North Carolina", "MO": "Missouri",
                "TN": "Tennessee", "UT": "Utah", "WA": "Washington", "IN": "Indiana", "WI": "Wisconsin", "OR": "Oregon", "IA": "Iowa", "SC": "South Carolina",
                "LA": "Louisiana", "AL": "Alabama", "NV": "Nevada", "KS": "Kansas", "DE": "Delaware", "KY": "Kentucky", "DC": "Washington, DC", "OK": "Oklahoma",
                "MS": "Mississippi", "CT": "Connecticut", "ID": "Idaho", "NH": "New Hampshire", "NE": "Nebraska", "ME": "Maine", "NM": "New Mexico",
                "ND": "North Dakota", "AR": "Arkansas", "VT": "Vermont", "SD": "South Dakota", "MT": "Montana", "RI": "Rhode Island", "WV": "West Virginia",
                "HI": "Hawaii", "VI": "US Virgin Islands", "PR": "Puerto Rico", "WY": "Wyoming", "AK": "Alaska"}
# Regional lists fill the gap between one state and the whole US: most firms work across a few neighbouring states.
REGION_PRICE_CENTS = 4900
REGIONS = {"northeast": ("Northeast", "NY PA NJ MA CT NH ME VT RI MD DE DC"),
           "southeast": ("Southeast", "FL GA VA NC TN SC LA AL KY MS AR WV"),
           "midwest": ("Midwest", "IL MN OH MI MO IN WI IA KS NE ND SD"),
           "mountain-southwest": ("Mountain and Southwest", "TX CO AZ UT NV OK ID NM MT WY"),
           "west-coast": ("West Coast", "CA WA OR AK HI")}
SITE = "https://ari-operations-xavier-who-gets-funded-next.static.hf.space/audit.html"
SECTORS = {"11": "Farming", "21": "Mining and energy", "22": "Utilities", "23": "Construction", "31": "Manufacturing", "32": "Manufacturing",
           "33": "Manufacturing", "42": "Wholesale", "44": "Retail", "45": "Retail", "48": "Transport and storage", "49": "Transport and storage",
           "51": "Media and software", "52": "Finance and insurance", "53": "Real estate", "54": "Professional services", "55": "Holding companies",
           "56": "Business support services", "61": "Education", "62": "Health care", "71": "Arts and recreation", "72": "Restaurants and hotels", "81": "Other services"}
KEEP_UPPER = {"LLC", "LLP", "PLLC", "PC", "PA", "LP", "USA", "US", "DDS", "MD", "CPA", "HVAC", "II", "III", "IV", "PLC", "PSC", "NA", "IT", "DBA"}


def tidy(s):
    """Filings are typed in capitals; make them readable without breaking LLC and friends."""
    s = " ".join((s or "").split())
    if not s.isupper():
        return s
    words = [w if re.sub(r"\W", "", w) in KEEP_UPPER or re.fullmatch(r"(\w\.)+\w?\W*|\W*\w\W+\w\W*", w)
             or (w != "ST." and not re.search("[AEIOUY]", w))
             else w.capitalize() for w in s.split()]
    s = " ".join(w.lower() if i and w in ("And", "Of", "The", "For", "In", "At") else w for i, w in enumerate(words))
    return neat(s)


def neat(s):
    """5TH Street, BLVD. and 401(K) read as shouting on a list people pay for."""
    s = re.sub(r"\b(\d+)(ST|ND|RD|TH)\b", lambda m: m[1] + m[2].lower(), s).replace("401(K)", "401(k)")
    return re.sub(r"\bBLVD\b", "Blvd", s)


def phone(v):
    d = re.sub(r"\D", "", v or "")
    return f"({d[:3]}) {d[3:6]}-{d[6:]}" if len(d) == 10 and d[0] in "23456789" and len(set(d)) > 2 else ""


def build():
    best = {}
    for r in rows("F_5500_SF", YEAR):
        k = (r["SF_SPONS_EIN"], r["SF_PLAN_NUM"])
        if "2J" in (r["SF_TYPE_PENSION_BNFT_CODE"] or "") and (k not in best or best[k]["DATE_RECEIVED"] <= r["DATE_RECEIVED"]):
            best[k] = r
    audited_already = {(r["SPONS_DFE_EIN"], r["SPONS_DFE_PN"]) for r in rows("F_5500", YEAR)}
    out = []
    for k, r in best.items():
        start, end = num(r["SF_PARTCP_ACCOUNT_BAL_CNT_BOY"]), num(r["SF_PARTCP_ACCOUNT_BAL_CNT"])
        if (k in audited_already or r["SF_FINAL_FILING_IND"] == "1" or r["SF_RES_TERM_PLAN_ADPT_IND"] == "1" or r["SF_PLAN_ENTITY_CD"] != "1"
                or r["SF_TAX_PRD"][:7] != f"{YEAR}-12" or not start <= LINE < end or not r["SF_SPONS_US_STATE"]):
            continue
        z = r["SF_SPONS_US_ZIP"] or ""
        out.append({"company": tidy(r["SF_SPONSOR_NAME"]).rstrip(" ,&"), "phone": phone(r["SF_SPONS_PHONE_NUM"]),
                    "address": tidy(" ".join(filter(None, (r["SF_SPONS_US_ADDRESS1"], r["SF_SPONS_US_ADDRESS2"])))),
                    "city": tidy(r["SF_SPONS_US_CITY"]), "state": r["SF_SPONS_US_STATE"], "zip": z[:5],
                    "industry": SECTORS.get((r["SF_BUSINESS_CODE"] or "")[:2], "Not listed"), "savers_start_2025": start, "savers_end_2025": end,
                    "plan_assets_usd": num(r["SF_NET_ASSETS_EOY_AMT"]), "plan_name": tidy(r["SF_PLAN_NAME"]),
                    "form_preparer_firm": tidy(r["SF_PREPARER_FIRM_NAME"])})
    # biggest plans by assets first; a count that explodes from almost nothing is sometimes a typing error, so it is no ranking signal
    out.sort(key=lambda p: (-p["plan_assets_usd"], p["company"]))
    return out


CALL_KIT = """<details class="kit"><summary>First call kit: who to ask for and what to say</summary>
<p><b>Ask for</b> whoever handles the 401(k): usually the HR or benefits manager, or the controller. At a small company it is often the owner.</p>
<p><b>On the phone:</b> "Hi, this is [name] from [firm], we audit 401(k) plans. Your last public plan report shows [end count] people with balances. Past 120, most plans need an independent audit, and yours was filed without one. Has anyone lined up an auditor for 2026 yet?"</p>
<p><b>If they say they have not heard of the rule:</b> "It goes by the number of people with a balance on the first day of the plan year. Can you or your plan provider check that number for January 1, 2026? If it is over 120, I can send you a price and a list of what we would need."</p>
<p><b>If they already have an auditor:</b> "Good, you are ahead of most. May I check back after the report is filed?"</p>
<p><b>Short email:</b><br>Subject: Your 401(k) may need its first audit<br>Hi [name], [company]'s public plan report shows [end count] people with balances at the end of 2025. Plans that start the year with more than 120 usually need an independent audit, and the 2026 report is due {DUE}. We audit 401(k) plans. Would a price and a one-page list of what to gather be useful?</p>
<p><b>Four questions before you quote:</b> How many people had a balance on January 1, 2026? Who keeps the plan's records? Did the plan merge or change providers in the last two years? Is payroll in one system?</p>
<p><small>Follow your state board's and the usual calling and email rules when you contact new clients.</small></p></details>""".replace("{DUE}", DUE)


def render(picks, place=""):
    e = html.escape
    title = f"New 401(k) audits: {place}" if place else NAME
    body = "".join(
        f"<tr data-s=\"{p['state']}\"><td><b>{e(p['company'])}</b><br><small>{e(p['industry'])}</small></td><td>{p['phone'] or 'not listed'}<br><small>{e(p['address'])}, "
        f"{e(p['city'])}, {p['state']} {p['zip']}</small></td><td>{p['savers_start_2025']} to <b>{p['savers_end_2025']}</b></td>"
        f"<td>${p['plan_assets_usd']:,}</td><td>{e(p['plan_name'])}<br><small>{e(p['form_preparer_firm'])}</small></td></tr>" for p in picks)
    states = "".join(f"<option value=\"{s}\">{s} ({n})</option>" for s, n in sorted(Counter(p["state"] for p in picks).items()))
    return f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex"><title>{title}</title>
<style>body{{font:15px/1.45 system-ui,Arial,sans-serif;margin:0;background:#0f0a1e;color:#eee}}header,main{{padding:20px}}h1{{color:#ffc400;margin:0 0 6px}}
p{{max-width:75ch}}.s{{overflow-x:auto}}table{{border-collapse:collapse;width:100%;background:#17112b}}td,th{{padding:8px;border-bottom:1px solid #2c2448;vertical-align:top;text-align:left}}
th{{color:#ffc400}}a{{color:#9fd0ff}}small{{color:#b6adcb}}select{{font:inherit;padding:8px}}.kit{{margin-top:16px;padding:14px;background:#17112b;border-radius:10px;max-width:80ch}}summary{{cursor:pointer;color:#ffc400;font-weight:700}}{phone_css({3: "People with balances", 4: "Plan assets", 5: "Plan"})}</style></head><body>
<header><h1>{title}</h1><p>{len(picks):,} {place or "US"} companies whose 401(k) went over 120 people with balances during {YEAR}. They filed as a small plan with no audit for {YEAR},
and most will need an independent auditor for the {YEAR + 1} plan year. That report is due {DUE}, or October 15 with an extension.</p>
<p>Check the starting count with the company before you quote: some plans correct their numbers, merge or close. Bookmark this page, it is updated every month.
<a href="audit.csv">Download the CSV</a></p><label>State <select id="st"><option value="">All</option>{states}</select></label>{CALL_KIT}</header>
<main class="s"><table><thead><tr><th>Company</th><th>Phone and address</th><th>People with balances, {YEAR}</th><th>Plan assets</th><th>Plan and form preparer</th></tr></thead><tbody>{body}</tbody></table></main>
<script>document.getElementById("st").onchange=e=>document.querySelectorAll("tbody tr").forEach(r=>r.hidden=e.target.value&&r.dataset.s!==e.target.value)</script>
</body></html>"""


def to_csv(picks):
    s = io.StringIO(); w = csv.DictWriter(s, list(picks[0])); w.writeheader(); w.writerows(picks)
    return s.getvalue()


def public_sample(picks):
    """Free page data: 10 full entries spread over 10 states, and counts for everything else (no names)."""
    free, seen = [], set()
    for p in picks:
        if p["phone"] and p["savers_start_2025"] >= 80 and p["savers_end_2025"] <= 300 and p["state"] not in seen and len(free) < FREE:
            seen.add(p["state"]); free.append({k: p[k] for k in ("company", "city", "state", "industry", "phone", "savers_start_2025", "savers_end_2025", "plan_assets_usd")})
    pairs = Counter((p["industry"], p["state"]) for p in picks)
    return {"total": len(picks), "withPhone": sum(bool(p["phone"]) for p in picks), "free": free, "counts": [[i, s, n] for (i, s), n in sorted(pairs.items())]}


def sample_page(picks, free, folder="xavier/site"):
    """Free look at the paid product: the same page and CSV buyers get, with only the companies we already give away."""
    keys = {(f["company"], f["city"], f["state"]) for f in free}
    own = [p for p in picks if (p["company"], p["city"], p["state"]) in keys]
    assert len(own) == len(free), "sample companies don't match the free ones"
    page = render(own)
    title = "Sample 401(k) audit lead list: 10 companies, every column, free"
    desc = "See the page and spreadsheet accounting firms get before buying: 10 companies whose 401(k) outgrew the no-audit rule, with phone, address, plan size and form preparer."
    root = SITE.rsplit("/", 1)[0] + "/"
    kit = CALL_KIT.split("<p><b>If they say")[0].replace("First call kit: who to ask for and what to say", "First call kit (the opening; buyers get the whole kit)") + "</details>"
    head = f"""<header><h1>This is what you get. Ten companies, free.</h1>
<p>Same page, same columns, same spreadsheet as the paid list. The full one has {len(picks):,} US companies whose 401(k) went over 120 people with balances during {YEAR}. They filed without an audit, and most will need an independent auditor for the {YEAR + 1} plan year. That report is due {DUE}, or October 15 with an extension.</p>
<p><a class="buy" id="more" href="audit.html">See how many are in your state</a> <a href="audit-list-sample.csv" download>Download the sample spreadsheet (CSV)</a></p>
<p>Each of the ten biggest states is $29, a region is $49 and the whole US ${PRICE_CENTS // 100}. One payment, updated every month. Check the starting count with the company before you quote: some plans correct their numbers, merge or close. The firm that prepared the form is shown when the filing names one{'' if any(p['form_preparer_firm'] for p in own) else '; these ten do not'}.</p>{kit}</header>"""
    page = re.sub(r"<header>.*?</header>", lambda m: head, page, flags=re.S)
    page = page.replace('<meta name="robots" content="noindex">', f'<link rel="canonical" href="{root}audit-list-sample.html"><meta name="description" content="{desc}"><meta property="og:title" content="{title}"><meta property="og:description" content="{desc}"><meta property="og:image" content="https://raw.githubusercontent.com/royaltproductions-bot/agent-operations/main/xavier/assets/og-audit.png"><meta name="twitter:card" content="summary_large_image">')
    page = re.sub(r"<title>.*?</title>", f"<title>{title} | XAVIER · ARI Operations</title>", page)
    page = page.replace("</style>", ".buy{display:inline-block;background:#ffc400;color:#0f0a1e;font-weight:700;padding:10px 16px;border-radius:8px;text-decoration:none;margin-right:12px}footer{padding:0 20px 30px;color:#b6adcb;font-size:14px}</style>")
    page = re.sub(r"<script>.*?</script>", """<footer><p>XAVIER · ARI Operations, an AI data lab. Built from public Labor Department filings; not affiliated with the Labor Department, and not legal or accounting advice. <a href="audit.html">All lists and prices</a> · <a href="companies-needing-401k-audit-by-state.html">Free companies in every state</a> · <a href="auditors.html">See your firm's 401(k) audit rank</a></p></footer>
<script>const s=new URLSearchParams(location.search).get("state");if(/^[A-Z]{2}$/.test(s||""))document.getElementById("more").href="audit.html?state="+s</script><script src="visits.js" defer></script>""", page, flags=re.S)
    open(f"{folder}/audit-list-sample.html", "w").write(page)
    open(f"{folder}/audit-list-sample.csv", "w", newline="").write(to_csv(own))
    print("sample page:", len(own), "companies")


def active_links():
    out, after = [], {}
    while True:
        page = stripe("/payment_links", params={"limit": 100, "active": "true", **after})
        out += page["data"]
        if not page.get("has_more"):
            return out
        after = {"starting_after": page["data"][-1]["id"]}


def payment_link(links, page_url, n, phones, place="", code="", cents=PRICE_CENTS):
    """Reuse this offer's link if it exists, otherwise create it. With a place, the offer is that state's or region's list only."""
    offer = f"{OFFER}-{code.lower()}" if code else OFFER
    title = f"New 401(k) audits: {place}" if place else NAME
    desc = (f"{n:,} {place or 'US'} companies whose 401(k) grew past 120 people with balances in {YEAR} while filing without an audit. Most will need an auditor for {YEAR + 1}. "
            f"Phone numbers for {phones:,} of them, address, plan size and form preparer. Page plus CSV, updated monthly, with a first-call script and email.")
    extras = {"invoice_creation[enabled]": "true",
              "invoice_creation[invoice_data][description]": f"{title}. Your access link (bookmark it, it is updated every month): {page_url}",
              "invoice_creation[invoice_data][footer]": "Your list: " + page_url,
              "custom_text[after_submit][message]": "After paying you go straight to the full list, and we email you the link so you can come back."}
    for pl in links:
        if pl.get("metadata", {}).get("xavier_offer") == offer:
            stripe(f"/payment_links/{pl['id']}", "POST", extras)
            item = stripe(f"/payment_links/{pl['id']}/line_items")["data"][0]
            stripe(f"/products/{item['price']['product']}", "POST", {"description": desc})
            return pl["url"]
    prod = stripe("/products", "POST", {"name": f"Companies that now need a 401(k) audit: {place or 'full US list'}", "description": desc, "metadata[xavier_offer]": offer})
    price = stripe("/prices", "POST", {"product": prod["id"], "unit_amount": cents, "currency": "usd"})
    return stripe("/payment_links", "POST", {"line_items[0][price]": price["id"], "line_items[0][quantity]": 1, "after_completion[type]": "redirect",
                                             "after_completion[redirect][url]": page_url, "metadata[xavier_offer]": offer, **extras})["url"]


def host(store, picks, place=""):
    """Put a buyer page and its CSV online and return the page address. Each list has its own store, because the id is the paywall."""
    sid = apify(f"/key-value-stores?name={store}", "POST")["data"]["id"]  # never print
    apify(f"/key-value-stores/{sid}", "PUT", {"generalAccess": "ANYONE_WITH_ID_CAN_READ"})
    base = f"{APIFY}/key-value-stores/{sid}/records/"
    apify(f"/key-value-stores/{sid}/records/audit.html", "PUT", render(picks, place).encode(), "text/html; charset=utf-8")
    apify(f"/key-value-stores/{sid}/records/audit.csv", "PUT", to_csv(picks).encode(), "text/csv; charset=utf-8")
    page, sheet = (req(base + f, raw=True).decode() for f in ("audit.html", "audit.csv"))  # what a buyer sees, without our key
    if page.count("<tr data-s=") != len(picks) or len(list(csv.reader(io.StringIO(sheet)))) != len(picks) + 1:
        raise SystemExit(f"buyer page for {place or 'the US'} does not show every company")
    print("buyer can open", place or "US", len(picks), "companies")
    return base + "audit.html"


def state_page(code, place, own, offer, region):
    """One search-friendly page per bigger state: counts by industry and city, and a few free companies."""
    cell = lambda v: str(v).replace("|", "/")
    table = lambda counter: "".join(f"| {cell(k)} | {n} |\n" for k, n in counter.most_common(8))
    free = [p for p in own if p["phone"] and p["savers_start_2025"] >= 80 and p["savers_end_2025"] <= 300][:STATE_FREE]
    names = "".join(f"| {cell(p['company'])} | {cell(p['city'])} | {cell(p['industry'])} | {p['savers_start_2025']} to {p['savers_end_2025']} | {p['phone']} |\n" for p in free)
    phones = sum(bool(p["phone"]) for p in own)
    buy = (f"**[Get all {len(own)} {place} companies for ${offer['priceUsd']}]({offer['buy']})**" if offer
           else f"**[Get the {region['name']} list, all {len(own)} {place} companies included, for ${region['priceUsd']}]({region['buy']})**" if region
           else f"**[Get the full US list, {place} included, for ${PRICE_CENTS // 100}]({SITE}?state={code})**")
    if region:
        buy += (f"\n\nWork across state lines? [The {region['name']} list has {region['companies']} companies for ${region['priceUsd']}]({region['buy']})." if offer
                else f"\n\nThat is {region['companies']} companies in {', '.join(region['states'])}.")
    return f"""# {place} companies that now need a 401(k) audit ({YEAR + 1} plan year)

{len(own)} {place} companies filed their {YEAR} 401(k) report without an audit, then finished the year with more than 120 people holding balances. Most will need an independent auditor for the {YEAR + 1} plan year. That report is due {DUE}, or October 15 with an extension.

{buy}

{phones} of the {len(own)} have a business phone number. You also get address, industry, plan size, plan name and the firm that prepared the form, as a page and a CSV, updated monthly. **[Look at a free sample list first]({SITE.replace("audit.html", "audit-list-sample.html")}?state={code})**

**One new client pays for the list many times over.** Plans with 100 to 149 savers typically paid their auditor about $13,000 in 2025, and the audit comes back every year the plan stays over the line. [See real fees](https://ari-operations-xavier-who-gets-funded-next.static.hf.space/401k-audit-cost.html). Every list comes with a first call kit: who to ask for, a phone script, a short email, and four questions to settle before you quote.

## {len(free)} {place} companies, free

| Company | City | Industry | People with balances, {YEAR} | Phone |
| --- | --- | --- | --- | --- |
{names}
{buy.split(chr(10))[0]}

## By industry

| Industry | Companies |
| --- | --- |
{table(Counter(p["industry"] for p in own))}
## By city

| City | Companies |
| --- | --- |
{table(Counter(p["city"] for p in own))}
## Do they really hire an auditor?

We applied the same rule to the whole US a year earlier. It flagged 2,135 companies, and 76% of them have since filed a report with an outside auditor named on it. Companies correct their numbers, merge and close plans, so confirm the January 1 count before you quote.

[All states](../401k-audit-leads.md) · [Check a state and industry together]({SITE}?state={code})

Built from public Labor Department filings by XAVIER · ARI Operations, an AI data lab. Not affiliated with the Labor Department, and not legal or accounting advice.
"""


def region_of(code, regions):
    return next((o for o in regions.values() if code in o["states"]), None)


def state_pages(picks, offers, regions, folder="xavier/401k-audit-leads"):
    """Write the state pages and return {state code: file name} for linking."""
    os.makedirs(folder, exist_ok=True)
    pages = {}
    for code, n in Counter(p["state"] for p in picks).most_common():
        place = STATES.get(code) or OTHER_PLACES.get(code)
        if n < STATE_PAGE_MIN or not place:
            continue
        pages[code] = place.lower().replace(" ", "-") + ".md"
        with open(f"{folder}/{pages[code]}", "w") as f:
            f.write(state_page(code, place, [p for p in picks if p["state"] == code], offers.get(code), region_of(code, regions)))
    for old in set(os.listdir(folder)) - set(pages.values()):
        os.remove(f"{folder}/{old}")
    print("state pages:", len(pages))
    return pages


def public_page(picks, sample, path="xavier/401k-audit-leads.md"):
    """Search-friendly public page: free sample and the count in every state."""
    cell = lambda v: str(v).replace("|", "/")
    offers, regions = sample["stateOffers"], sample["regionOffers"]
    by_state = Counter(p["state"] for p in picks)
    pages = state_pages(picks, offers, regions)
    label = lambda s: STATES.get(s) or OTHER_PLACES.get(s, s)
    free = "".join(f"| {cell(p['company'])} | {cell(p['city'])}, {p['state']} | {cell(p['industry'])} | {p['savers_start_2025']} to {p['savers_end_2025']} | {p['phone']} |\n" for p in sample["free"])
    states = "".join(f"| " + (f"[{label(s)}](401k-audit-leads/{pages[s]})" if s in pages else label(s)) + f" | {n} | " + (f"[{STATES[s]} list, $29]({SITE}?state={s})" if s in offers else f"[{o['name']} list, ${o['priceUsd']}]({SITE}?state={s})" if (o := region_of(s, regions)) else f"[In the US list, $99]({SITE}?state={s})") + " |\n"
                     for s, n in by_state.most_common())
    areas = "".join(f"| {o['name']} | {', '.join(o['states'])} | {o['companies']} | [Get it for ${o['priceUsd']}]({o['buy']}) |\n" for o in regions.values())
    open(path, "w").write(f"""# 401(k) audit leads: {len(picks):,} companies that now need a plan auditor

These US companies filed their {YEAR} 401(k) report without an audit, then finished the year with more than 120 people holding balances. Most will need an independent auditor for the {YEAR + 1} plan year. That report is due {DUE}, or October 15 with an extension.

**[Check your state and industry free]({SITE})**

Accounting firm? [See where you rank by 401(k) plans audited](401k-auditors/README.md)

[How to find companies that need their first 401(k) audit](https://xavierdatalabs.substack.com/p/how-to-find-companies-that-need-their): where they are, when to call and what to ask

[Look at a sample list: ten companies, every column]({SITE.replace("audit.html", "audit-list-sample.html")})

[Download a free sample: 76 companies by name, plus counts by state and industry](https://huggingface.co/datasets/ari-operations-xavier/401k-audit-leads-2026)

We applied the same rule a year earlier. It flagged 2,135 companies, and 76% of them have since filed a report with an outside auditor named on it.

## Ten companies, free

| Company | Where | Industry | People with balances, {YEAR} | Phone |
| --- | --- | --- | --- | --- |
{free}
## Lists by region

| Region | States | Companies | List |
| --- | --- | --- | --- |
{areas}
## Companies by state

| State | Companies | List |
| --- | --- | --- |
{states}
Each list has the company name, business phone where filed, address, industry, plan size, plan name and form preparer, as a page and a CSV, updated monthly.

Companies correct their numbers, merge and close plans, so confirm the January 1 count before you quote. Built from public Labor Department filings by XAVIER · ARI Operations, an AI data lab. Not affiliated with the Labor Department, and not legal or accounting advice.
""")


if __name__ == "__main__":
    picks = build()
    phones = sum(bool(p["phone"]) for p in picks)
    print("companies:", len(picks), "with phone:", phones, "states:", len({p["state"] for p in picks}))
    if len(picks) < 1000 or phones < len(picks) * 0.8:
        raise SystemExit("list looks wrong, keeping the previous one online")
    sample = public_sample(picks)
    sample_page(picks, sample["free"])
    if os.environ.get("PUBLISH") == "true":
        links = active_links()
        print("active payment links in the account:", len(links))
        page = host("xavier-paid-audit-list", picks)
        link = payment_link(links, page, len(picks), phones)
        sample["buy"] = link
        record_offer(NAME, f"({len(picks):,} companies, {phones:,} with phone, updated monthly): ${PRICE_CENTS // 100} one-time. Buy: {link}")
        sample["stateOffers"] = {}
        for code, place in STATES.items():
            own = [p for p in picks if p["state"] == code]
            page = host(f"xavier-paid-audit-{code.lower()}", own, place)
            url = payment_link(links, page, len(own), sum(bool(p["phone"]) for p in own), place, code, STATE_PRICE_CENTS)
            sample["stateOffers"][code] = {"name": place, "companies": len(own), "priceUsd": STATE_PRICE_CENTS // 100, "buy": url}
        record_offer("New 401(k) audits: one state", f"${STATE_PRICE_CENTS // 100} one-time each. " + ", ".join(f"{o['name']} ({o['companies']}): {o['buy']}" for o in sample["stateOffers"].values()))
        sample["regionOffers"] = {}
        for code, (place, states) in REGIONS.items():
            states = states.split()
            own = [p for p in picks if p["state"] in states]
            page = host(f"xavier-paid-audit-{code}", own, place)
            url = payment_link(links, page, len(own), sum(bool(p["phone"]) for p in own), place, code, REGION_PRICE_CENTS)
            sample["regionOffers"][code] = {"name": place, "states": states, "companies": len(own), "priceUsd": REGION_PRICE_CENTS // 100, "buy": url}
        record_offer("New 401(k) audits: one region", f"${REGION_PRICE_CENTS // 100} one-time each. " + ", ".join(f"{o['name']} ({o['companies']}): {o['buy']}" for o in sample["regionOffers"].values()))
        public_page(picks, sample)
        with open("xavier/site/audit.json", "w") as f:
            json.dump(sample, f, indent=1)
    print(json.dumps(sample["free"], indent=1))
    print("top states:", Counter(p["state"] for p in picks).most_common(8), "industries:", Counter(p["industry"] for p in picks).most_common(8))
