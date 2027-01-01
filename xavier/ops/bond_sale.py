"""Direct-sale lane: companies whose own 401(k) report says no fidelity bond (theft insurance) covers the plan. Buyers: insurance agents.

Federal law wants most 401(k) plans covered by a bond of about 10% of plan assets. The yearly report asks whether there is one.
This lists the companies with 25 or more savers that answered no, and checks how many that answered no a year earlier have a bond now.
Hosts the paid list (page + CSV) like audit_list.py and writes counts only, no names, to the repo.
"""
import csv, io, json, os, sys
from collections import Counter
from concurrent.futures import ThreadPoolExecutor

sys.path[:0] = ["xavier/ops", "xavier/forecasts"]
from audit_backtest import num, rows
from audit_list import OTHER_PLACES, SECTORS, STATES, active_links, phone, tidy
from direct_sale import APIFY, apify, record_offer, req, stripe

OFFER, NAME = "bond-list", "401(k)s with no fidelity bond: full US list"
PRICE_CENTS, YEAR, MIN_PEOPLE = 4900, 2025, 25
PLACES = {**STATES, **OTHER_PLACES}


def plans(year):
    """Newest 401(k) filing per plan that fits the list's rule, whatever it says about the bond."""
    best = {}
    for r in rows("F_5500_SF", year):
        k = (r["SF_SPONS_EIN"], r["SF_PLAN_NUM"])
        if "2J" in (r["SF_TYPE_PENSION_BNFT_CODE"] or "") and (k not in best or best[k]["DATE_RECEIVED"] <= r["DATE_RECEIVED"]):
            best[k] = r
    return best


def fits(r):
    return (r["SF_PLAN_INS_FDLTY_BOND_IND"] == "2" and r["SF_PLAN_ENTITY_CD"] == "1" and r["SF_FINAL_FILING_IND"] != "1" and r["SF_RES_TERM_PLAN_ADPT_IND"] != "1"
            and num(r["SF_PARTCP_ACCOUNT_BAL_CNT"]) >= MIN_PEOPLE and num(r["SF_NET_ASSETS_EOY_AMT"]) > 0 and r["SF_SPONS_US_STATE"] in PLACES)


def build():
    with ThreadPoolExecutor(2) as ex:
        before, now = ex.map(plans, (YEAR - 1, YEAR))
    later = Counter(now[k]["SF_PLAN_INS_FDLTY_BOND_IND"] for k, r in before.items() if fits(r) and k in now)
    proof = {"flagged": sum(fits(r) for r in before.values()), "filedAgain": sum(later.values()), "bondNow": later["1"]}
    out = []
    for k, r in now.items():
        if not fits(r):
            continue
        assets = num(r["SF_NET_ASSETS_EOY_AMT"])
        old = before.get(k)
        out.append({"company": tidy(r["SF_SPONSOR_NAME"]).rstrip(" ,&"), "phone": phone(r["SF_SPONS_PHONE_NUM"]),
                    "address": tidy(" ".join(filter(None, (r["SF_SPONS_US_ADDRESS1"], r["SF_SPONS_US_ADDRESS2"])))),
                    "city": tidy(r["SF_SPONS_US_CITY"]), "state": r["SF_SPONS_US_STATE"], "zip": (r["SF_SPONS_US_ZIP"] or "")[:5],
                    "industry": SECTORS.get((r["SF_BUSINESS_CODE"] or "")[:2], "Not listed"), "people_with_balances": num(r["SF_PARTCP_ACCOUNT_BAL_CNT"]),
                    "plan_assets_usd": assets, "bond_about_usd": min(500_000, max(1_000, round(assets / 10))),
                    "also_no_bond_2024": "yes" if old and old["SF_PLAN_INS_FDLTY_BOND_IND"] == "2" else "no",
                    "plan_name": tidy(r["SF_PLAN_NAME"]), "form_preparer_firm": tidy(r["SF_PREPARER_FIRM_NAME"])})
    out.sort(key=lambda p: (-p["plan_assets_usd"], p["company"]))
    return out, proof


KIT = """<details class="kit"><summary>First call kit: who to ask for and what to say</summary>
<p><b>Ask for</b> whoever handles the 401(k): the HR or office manager, the controller, or the owner at a small company.</p>
<p><b>On the phone:</b> "Hi, this is [name] from [agency]. I'm calling about your 401(k). Your 2025 plan report has the fidelity bond question marked no. That's the coverage that pays the plan back if somebody steals from it, and most plans are required to have it. Do you know if that answer is right?"</p>
<p><b>If they ask why it matters:</b> "The Labor Department has checked that answer before. It wrote to 1,200 plans that had marked no for 2013, and asked each to show a bond or get one."</p>
<p><b>If they say they have one:</b> "Good. Then the form may just be marked wrong, and whoever prepares it can fix that. Is the bond still about 10% of what's in the plan?"</p>
<p><b>If they don't know:</b> "It may be inside your crime or business policy, if the plan is named on it. Send me the page and I'll look."</p>
<p><b>If they don't have one:</b> "I can get you a price. I need the plan's legal name, its total assets and how many people handle the money."</p>
<p><b>If they ask what it costs:</b> Give your own carrier's price. For scale, The Hartford's November 2024 sheet lists $100 a year, or $270 for three years, for bonds up to $385,000 in most states.</p>
<p><b>Short email:</b><br>Subject: The bond question on your 401(k) report<br>Hi [name], your 2025 401(k) report says the plan isn't covered by a fidelity bond. Most plans need one for about 10% of plan assets. It could be a wrong box on the form, or it could be a gap. Want me to check, and send a price if you need it?</p>
<p><b>Then ask about the rest:</b> fiduciary liability, crime, cyber and workers' comp. The bond itself is a small policy.</p>
<p><small>Ask, don't accuse: some companies marked the wrong box, and a few plans are exempt. Follow your state's licensing rules and the usual calling and email rules.</small></p></details>"""


def render(picks):
    cols = ["company", "industry", "phone", "address", "city", "state", "zip", "people_with_balances", "plan_assets_usd", "bond_about_usd", "also_no_bond_2024", "plan_name", "form_preparer_firm"]
    data = json.dumps([[p[c] for c in cols] for p in picks], separators=(",", ":"), ensure_ascii=False).replace("<", "\\u003c")
    return """<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex"><title>__NAME__</title>
<style>body{font:15px/1.45 system-ui,Arial,sans-serif;margin:0;background:#0f0a1e;color:#eee}header,main{padding:20px}h1{color:#ffc400;margin:0 0 6px}p{max-width:75ch}
a{color:#9fd0ff}small{color:#b6adcb}select,button{font:inherit;padding:8px;margin:0 12px 8px 0}.kit{margin-top:16px;padding:14px;background:#17112b;border-radius:10px;max-width:80ch}summary{cursor:pointer;color:#ffc400;font-weight:700}
#rows{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,330px),1fr));gap:12px}#rows div{background:#17112b;border-radius:10px;padding:14px;overflow-wrap:anywhere}#rows a{color:#ffc400;font-weight:700;text-decoration:none}</style></head><body>
<header><h1>__NAME__</h1><p>__N__ US companies with __MIN__ or more people in the 401(k) whose __YEAR__ plan report says no fidelity bond covers the plan. Biggest plans first.</p>
<p>"Bond, about" is 10% of plan assets, from $1,000 up to the usual $500,000 limit. The exact amount depends on the money each person handles. Bookmark this page, it is updated every month.
<a href="list.csv">Download the CSV</a></p>
<label>State <select id="st"><option value="">All</option></select></label><label>Industry <select id="ind"><option value="">All</option></select></label><span id="n"></span>__KIT__</header>
<main><div id="rows"></div><p><button id="more">Show 100 more</button></p></main>
<script>const D=__DATA__;const $=i=>document.getElementById(i),f=n=>n.toLocaleString("en-US");let shown=100;
for(const[id,c]of[["st",5],["ind",1]]){const t={};D.forEach(r=>t[r[c]]=(t[r[c]]||0)+1);Object.keys(t).sort().forEach(k=>{const o=new Option(k+" ("+f(t[k])+")",k);$(id).add(o)});$(id).onchange=()=>{shown=100;show()}}
function show(){const s=$("st").value,i=$("ind").value,g=D.filter(r=>(!s||r[5]===s)&&(!i||r[1]===i));$("n").textContent=f(g.length)+" companies";$("more").hidden=g.length<=shown;$("rows").textContent="";
g.slice(0,shown).forEach(r=>{const d=document.createElement("div"),l=(t,tag)=>{const e=document.createElement(tag||"span");e.textContent=t;d.append(e,document.createElement("br"));return e};
l(r[0],"b");l(r[1],"small");if(r[2]){const a=l(r[2],"a");a.href="tel:"+r[2].replace(/\\D/g,"")}else l("Phone not listed","small");l(r[3]+", "+r[4]+", "+r[5]+" "+r[6],"small");
l(r[7]+" people, $"+f(r[8])+" in the plan");l("Bond, about $"+f(r[9])+(r[10]==="yes"?" · also no bond in 2024":""));l(r[11]+(r[12]?" · form by "+r[12]:""),"small");$("rows").append(d)})}
$("more").onclick=()=>{shown+=100;show()};show()</script></body></html>""".replace("__NAME__", NAME).replace("__N__", f"{len(picks):,}").replace("__MIN__", str(MIN_PEOPLE)).replace("__YEAR__", str(YEAR)).replace("__KIT__", KIT).replace("__DATA__", data)


def to_csv(picks):
    s = io.StringIO(); w = csv.DictWriter(s, list(picks[0])); w.writeheader(); w.writerows(picks)
    return s.getvalue()


def host(picks):
    sid = apify("/key-value-stores?name=xavier-paid-bond-list", "POST")["data"]["id"]  # never print, the id is the paywall
    apify(f"/key-value-stores/{sid}", "PUT", {"generalAccess": "ANYONE_WITH_ID_CAN_READ"})
    base = f"{APIFY}/key-value-stores/{sid}/records/"
    apify(f"/key-value-stores/{sid}/records/list.html", "PUT", render(picks).encode(), "text/html; charset=utf-8")
    apify(f"/key-value-stores/{sid}/records/list.csv", "PUT", to_csv(picks).encode(), "text/csv; charset=utf-8")
    page, sheet = (req(base + f, raw=True).decode() for f in ("list.html", "list.csv"))  # what a buyer sees, without our key
    shown = json.loads(page.split("const D=", 1)[1].split(";const $=", 1)[0])
    if len(shown) != len(picks) or len(list(csv.reader(io.StringIO(sheet)))) != len(picks) + 1:
        raise SystemExit("buyer page does not hold every company")
    print("buyer can open", len(shown), "companies")
    return base + "list.html"


def payment_link(url, n, phones):
    desc = (f"{n:,} US companies with {MIN_PEOPLE} or more people in the 401(k) whose {YEAR} plan report says no fidelity bond covers the plan. Phone numbers for {phones:,} of them, "
            "address, industry, plan size and about how big a bond they'd need. Page plus CSV, updated monthly, with a first-call script and email.")
    extras = {"invoice_creation[enabled]": "true",
              "invoice_creation[invoice_data][description]": f"{NAME}. Your access link (bookmark it, it is updated every month): {url}",
              "invoice_creation[invoice_data][footer]": "Your list: " + url,
              "custom_text[after_submit][message]": "After paying you go straight to the full list, and we email you the link so you can come back."}
    links = active_links()
    print("active payment links in the account:", len(links))
    for pl in links:
        if pl.get("metadata", {}).get("xavier_offer") == OFFER:
            stripe(f"/payment_links/{pl['id']}", "POST", extras)
            item = stripe(f"/payment_links/{pl['id']}/line_items")["data"][0]
            stripe(f"/products/{item['price']['product']}", "POST", {"description": desc})
            return pl["url"]
    prod = stripe("/products", "POST", {"name": "Companies with no fidelity bond on their 401(k): full US list", "description": desc, "metadata[xavier_offer]": OFFER})
    price = stripe("/prices", "POST", {"product": prod["id"], "unit_amount": PRICE_CENTS, "currency": "usd"})
    return stripe("/payment_links", "POST", {"line_items[0][price]": price["id"], "line_items[0][quantity]": 1, "after_completion[type]": "redirect",
                                             "after_completion[redirect][url]": url, "metadata[xavier_offer]": OFFER, **extras})["url"]


if __name__ == "__main__":
    picks, proof = build()
    phones = sum(bool(p["phone"]) for p in picks)
    print("companies:", len(picks), "with phone:", phones, "proof:", proof)
    if not 5_000 < len(picks) < 20_000 or phones < len(picks) * 0.9 or proof["filedAgain"] < 5_000:
        raise SystemExit("list looks wrong, keeping the previous one online")
    counts = Counter((p["industry"], p["state"]) for p in picks)
    rows_ = [p for p in picks if p["phone"]]
    # example rows carry no names: these companies reported a gap, so only buyers see who they are
    seen, examples = set(), []
    for p in rows_[::7]:  # ordinary sizes, each from a different state and industry
        if not {p["state"], p["industry"]} & seen and 400_000 <= p["plan_assets_usd"] <= 4_000_000 and p["industry"] not in ("Not listed", "Other services") and len(examples) < 8:
            seen |= {p["state"], p["industry"]}; examples.append({k: p[k] for k in ("industry", "state", "people_with_balances", "plan_assets_usd", "bond_about_usd", "also_no_bond_2024")})
    site = {"year": YEAR, "minPeople": MIN_PEOPLE, "priceUsd": PRICE_CENTS // 100, "total": len(picks), "withPhone": phones, "proof": proof,
            "twoYears": sum(p["also_no_bond_2024"] == "yes" for p in picks), "assets": sum(p["plan_assets_usd"] for p in picks),
            "examples": examples, "counts": [[i, s, n] for (i, s), n in sorted(counts.items())]}
    if os.environ.get("PUBLISH") == "true":
        site["buy"] = payment_link(host(picks), len(picks), phones)
        record_offer(NAME, f"({len(picks):,} companies, {phones:,} with phone, updated monthly): ${PRICE_CENTS // 100} one-time. Buy: {site['buy']}")
        with open("xavier/site/bond.json", "w") as f:
            json.dump(site, f, indent=1)
    print(json.dumps({k: v for k, v in site.items() if k != "counts"}, indent=1))
    print("states:", Counter(p["state"] for p in picks).most_common(12), "industries:", Counter(p["industry"] for p in picks).most_common(10))
