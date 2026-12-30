"""Early look at both forecasts: which past picks have already filed since we listed them.
Reads the archived weekly picks (Apify store xavier-forecast-history) and each company's SEC filing list.
Funding hit = a new Form D (amendments don't count). Dilution hit = a new 424B5. Same rules as the backtests.
Writes xavier/early-hits.json (counts, plus hit names only) and prints a summary. Runs in workflow xavier-early-score."""
import json, os, time, urllib.request
from datetime import date
A = "https://api.apify.com/v2"; AT = os.environ["APIFY_TOKEN"]
UA = f"XavierDataLabs research {os.environ['SEC_CONTACT_EMAIL']}"

def get(url, h):
    for i in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=h), timeout=60) as r: return json.load(r)
        except Exception as e:
            print("retry", i, type(e).__name__); time.sleep(3 * (i + 1))
    return None

H = {"Authorization": f"Bearer {AT}"}
sid = [s for s in get(f"{A}/key-value-stores?limit=1000", H)["data"]["items"] if s["name"] == "xavier-forecast-history"][0]["id"]
keys = sorted(k["key"] for k in get(f"{A}/key-value-stores/{sid}/keys?limit=1000", H)["data"]["items"])
print("archive:", keys)
subs = {}
def filings(cik):
    if cik not in subs:
        d = get(f"https://data.sec.gov/submissions/CIK{int(cik):010d}.json", {"User-Agent": UA}); time.sleep(0.13)
        r = d["filings"]["recent"] if d else None
        subs[cik] = list(zip(r["form"], r["filingDate"], r["accessionNumber"])) if r else None
    return subs[cik]

out = {"checked": date.today().isoformat(), "lists": []}
for k in keys:
    if "backtest" in k: continue
    doc = get(f"{A}/key-value-stores/{sid}/records/{k}", H)
    if not isinstance(doc, dict) or "picks" not in doc: continue
    form = "424B5" if "dilution" in k else "D"
    hits, unread = [], 0
    for i, p in enumerate(doc["picks"], 1):
        f = filings(p["cik"])
        if f is None: unread += 1; continue
        new = sorted((d, a) for fm, d, a in f if fm == form and d >= doc["asOf"])
        if new: hits.append({"rank": p.get("rank", i), "company": p["company"], "ticker": p.get("ticker"), "state": p.get("state"),
                             "industry": p.get("industry"), "filed": new[0][0], "cik": p["cik"], "accession": new[0][1]})
    row = {"key": k, "form": form, "asOf": doc["asOf"], "days": (date.today() - date.fromisoformat(doc["asOf"])).days,
           "picks": len(doc["picks"]), "unread": unread, "hits": len(hits), "top50Hits": sum(h["rank"] <= 50 for h in hits), "companies": hits}
    out["lists"].append(row); print({x: row[x] for x in row if x != "companies"})
    for h in hits: print("  ", h["rank"], h["company"], h["state"], h["filed"])
json.dump(out, open("xavier/early-hits.json", "w"), indent=1)
