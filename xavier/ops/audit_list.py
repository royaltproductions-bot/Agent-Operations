"""Direct-sale lane: companies whose 401(k) plan just crossed the audit line.

A plan that filed as a small plan stays small until it has more than 120 people with
balances on the first day of the plan year. The year-end 2025 count in the newest
Labor Department filings is therefore the starting count for 2026, and shows which
plans now need an auditor. Hosts the paid list (page + CSV) the same way as
direct_sale.py and writes the free sample (counts, 10 names) to the repo.
"""
import csv, html, io, json, os, re, sys
from collections import Counter

sys.path[:0] = ["xavier/ops", "xavier/forecasts"]
from audit_backtest import num, rows
from direct_sale import APIFY, apify, record_offer, req, stripe

OFFER, NAME = "audit-list-2026", "New 401(k) audits: full list"
PRICE_CENTS = 9900
YEAR, LINE, FREE = 2025, 120, 10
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
    return " ".join(w.lower() if i and w in ("And", "Of", "The", "For", "In", "At") else w for i, w in enumerate(words))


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


def render(picks):
    e = html.escape
    body = "".join(
        f"<tr data-s=\"{p['state']}\"><td><b>{e(p['company'])}</b><br><small>{e(p['industry'])}</small></td><td>{p['phone'] or 'not listed'}<br><small>{e(p['address'])}, "
        f"{e(p['city'])}, {p['state']} {p['zip']}</small></td><td>{p['savers_start_2025']} to <b>{p['savers_end_2025']}</b></td>"
        f"<td>${p['plan_assets_usd']:,}</td><td>{e(p['plan_name'])}<br><small>{e(p['form_preparer_firm'])}</small></td></tr>" for p in picks)
    states = "".join(f"<option value=\"{s}\">{s} ({n})</option>" for s, n in sorted(Counter(p["state"] for p in picks).items()))
    return f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex"><title>{NAME}</title>
<style>body{{font:15px/1.45 system-ui,Arial,sans-serif;margin:0;background:#0f0a1e;color:#eee}}header,main{{padding:20px}}h1{{color:#ffc400;margin:0 0 6px}}
p{{max-width:75ch}}.s{{overflow-x:auto}}table{{border-collapse:collapse;width:100%;background:#17112b}}td,th{{padding:8px;border-bottom:1px solid #2c2448;vertical-align:top;text-align:left}}
th{{color:#ffc400}}a{{color:#9fd0ff}}small{{color:#b6adcb}}select{{font:inherit;padding:8px}}</style></head><body>
<header><h1>{NAME}</h1><p>{len(picks):,} US companies whose 401(k) went over 120 people with balances during {YEAR}. They filed as a small plan with no audit for {YEAR},
and most will need an independent auditor for the {YEAR + 1} plan year. That report is due July 31, {YEAR + 2}, or October 15 with an extension.</p>
<p>Check the starting count with the company before you quote: some plans correct their numbers, merge or close. Bookmark this page, it is updated every month.
<a href="audit.csv">Download the CSV</a></p><label>State <select id="st"><option value="">All</option>{states}</select></label></header>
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


def payment_link(page_url, n, phones):
    desc = (f"{n:,} US companies whose 401(k) grew past 120 people with balances in {YEAR} while filing without an audit. Most will need an auditor for {YEAR + 1}. "
            f"Phone numbers for {phones:,} of them, address, plan size and form preparer. Page plus CSV, updated monthly.")
    extras = {"invoice_creation[enabled]": "true",
              "invoice_creation[invoice_data][description]": f"{NAME}. Your access link (bookmark it, it is updated every month): {page_url}",
              "invoice_creation[invoice_data][footer]": "Your list: " + page_url,
              "custom_text[after_submit][message]": "After paying you go straight to the full list, and we email you the link so you can come back."}
    for pl in stripe("/payment_links", params={"limit": 100, "active": "true"})["data"]:
        if pl.get("metadata", {}).get("xavier_offer") == OFFER:
            stripe(f"/payment_links/{pl['id']}", "POST", extras)
            item = stripe(f"/payment_links/{pl['id']}/line_items")["data"][0]
            stripe(f"/products/{item['price']['product']}", "POST", {"description": desc})
            return pl["url"]
    prod = stripe("/products", "POST", {"name": "Companies that now need a 401(k) audit: full US list", "description": desc, "metadata[xavier_offer]": OFFER})
    price = stripe("/prices", "POST", {"product": prod["id"], "unit_amount": PRICE_CENTS, "currency": "usd"})
    return stripe("/payment_links", "POST", {"line_items[0][price]": price["id"], "line_items[0][quantity]": 1, "after_completion[type]": "redirect",
                                             "after_completion[redirect][url]": page_url, "metadata[xavier_offer]": OFFER, **extras})["url"]


if __name__ == "__main__":
    picks = build()
    phones = sum(bool(p["phone"]) for p in picks)
    print("companies:", len(picks), "with phone:", phones, "states:", len({p["state"] for p in picks}))
    if len(picks) < 1000 or phones < len(picks) * 0.8:
        raise SystemExit("list looks wrong, keeping the previous one online")
    sample = public_sample(picks)
    if os.environ.get("PUBLISH") == "true":
        sid = apify("/key-value-stores?name=xavier-paid-audit-list", "POST")["data"]["id"]  # never print: the id is the paywall
        apify(f"/key-value-stores/{sid}", "PUT", {"generalAccess": "ANYONE_WITH_ID_CAN_READ"})
        base = f"{APIFY}/key-value-stores/{sid}/records/"
        apify(f"/key-value-stores/{sid}/records/audit.html", "PUT", render(picks).encode(), "text/html; charset=utf-8")
        apify(f"/key-value-stores/{sid}/records/audit.csv", "PUT", to_csv(picks).encode(), "text/csv; charset=utf-8")
        for f in ("audit.html", "audit.csv"):  # what a buyer sees, without our key
            print("buyer can open", f, len(req(base + f, raw=True)), "bytes")
        link = payment_link(base + "audit.html", len(picks), phones)
        sample["buy"] = link
        record_offer(NAME, f"({len(picks):,} companies, {phones:,} with phone, updated monthly): ${PRICE_CENTS // 100} one-time. Buy: {link}")
        with open("xavier/site/audit.json", "w") as f:
            json.dump(sample, f, indent=1)
    print(json.dumps(sample["free"], indent=1))
    print("top states:", Counter(p["state"] for p in picks).most_common(8), "industries:", Counter(p["industry"] for p in picks).most_common(8))
