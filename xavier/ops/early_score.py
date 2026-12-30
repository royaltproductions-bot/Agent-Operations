"""Early look at both forecasts: which past picks have already filed since we listed them.
Reads the archived weekly picks (Apify store xavier-forecast-history) and each company's SEC filing list.
Funding hit = a new Form D (amendments don't count). Dilution hit = a new 424B5. Only filings dated after the list's own date count.
Writes xavier/early-hits.json (counts, plus hit names only) and prints a summary. Runs in workflow xavier-early-score."""
import json, os, re, threading, time, urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import date
A = "https://api.apify.com/v2"; AT = os.environ["APIFY_TOKEN"]
UA = f"XavierDataLabs research {os.environ['SEC_CONTACT_EMAIL']}"

def get(url, h, raw=False):
    for i in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=h), timeout=60) as r: return r.read().decode('utf-8', 'replace') if raw else json.load(r)
        except Exception as e:
            print("retry", i, type(e).__name__); time.sleep(3 * (i + 1))
    return None

H = {"Authorization": f"Bearer {AT}"}
sid = [s for s in get(f"{A}/key-value-stores?limit=1000", H)["data"]["items"] if s["name"] == "xavier-forecast-history"][0]["id"]
keys = sorted(k["key"] for k in get(f"{A}/key-value-stores/{sid}/keys?limit=1000", H)["data"]["items"])
print("archive:", keys)
subs, lock, slot = {}, threading.Lock(), [0.0]
def sec(url, raw=False):
    """SEC allows 10 requests a second; stay near 7 across all threads."""
    with lock:
        slot[0] = max(time.time(), slot[0] + 0.14); wait = slot[0] - time.time()
    time.sleep(max(0, wait)); return get(url, {"User-Agent": UA}, raw)
def load(cik):
    d = sec(f"https://data.sec.gov/submissions/CIK{int(cik):010d}.json"); r = d["filings"]["recent"] if d else None
    subs[cik] = {"f": list(zip(r["form"], r["filingDate"], r["accessionNumber"])), "t": (d.get("tickers") or [None])[0]} if r else None
def money(cik, acc):
    x = sec(f"https://www.sec.gov/Archives/edgar/data/{int(cik)}/{acc.replace('-', '')}/primary_doc.xml", True) or ""
    g = lambda t: (re.search(f"<{t}>(.*?)</{t}>", x, re.S) or [None, None])[1]
    return {"offering": g("totalOfferingAmount"), "sold": g("totalAmountSold"), "firstSale": (re.search(r"<dateOfFirstSale>\s*<value>(.*?)</value>", x) or [None, None])[1]}

docs = [(k, get(f"{A}/key-value-stores/{sid}/records/{k}", H)) for k in keys if "backtest" not in k]
docs = [(k, d) for k, d in docs if isinstance(d, dict) and "picks" in d]
with ThreadPoolExecutor(6) as ex: list(ex.map(load, {p["cik"] for _, d in docs for p in d["picks"]}))
paid = {}
out = {"checked": date.today().isoformat(), "lists": []}
for k, doc in docs:
    form = "424B5" if "dilution" in k else "D"
    hits, unread = [], 0
    for i, p in enumerate(doc["picks"], 1):
        c = subs.get(p["cik"])
        if c is None: unread += 1; continue
        new = sorted((d, a) for fm, d, a in c["f"] if fm == form and d > doc["asOf"])
        if new:
            hits.append({"rank": p.get("rank", i), "company": p["company"], "ticker": c["t"], "state": p.get("state"),
                         "industry": p.get("industry"), "filed": new[0][0], "cik": p["cik"], "accession": new[0][1]})
            if form == "D":
                if new[0][1] not in paid: paid[new[0][1]] = money(p["cik"], new[0][1])
                hits[-1].update(paid[new[0][1]])
    row = {"key": k, "form": form, "asOf": doc["asOf"], "days": (date.today() - date.fromisoformat(doc["asOf"])).days,
           "picks": len(doc["picks"]), "unread": unread, "hits": len(hits), "top50Hits": sum(h["rank"] <= 50 for h in hits), "companies": hits}
    out["lists"].append(row); print({x: row[x] for x in row if x != "companies"})
    for h in hits: print("  ", h["rank"], h["company"], h["ticker"], h["state"], h["filed"], h.get("offering"), h.get("sold"), h.get("firstSale"))
json.dump(out, open("xavier/early-hits.json", "w"), indent=1)
