"""Free page data: which US-listed companies grew their share count the most in 2026.

Compares common shares outstanding on Dec 31, 2025 and Sep 30, 2026. Both numbers must come from the SAME
quarterly report, which restates the older one after a stock split, so splits don't look like new shares.
"""
import base64, hashlib, json, os, sys, time, urllib.error, urllib.request
from datetime import date

UA = {"User-Agent": "Xavier Data Labs " + os.environ["SEC_CONTACT_EMAIL"]}
OUT = "xavier/site/share-counts-2026.json"
START, END = "CY2025Q4I", "CY2026Q3I"


def get(url, missing_ok=False):
    for i in range(4):
        try:
            time.sleep(0.3)
            return json.load(urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=90))
        except urllib.error.HTTPError as e:
            if e.code == 404 and missing_ok:
                return {"data": []}
            if i == 3:
                raise
            time.sleep(3 * (i + 1))


def frame(tax, tag, unit, period):
    d = get(f"https://data.sec.gov/api/xbrl/frames/{tax}/{tag}/{unit}/{period}.json", missing_ok=True)["data"]
    print(tag, period, len(d))
    return {r["cik"]: r for r in d}


def main():
    a, b = (frame("us-gaap", "CommonStockSharesOutstanding", "shares", p) for p in (START, END))
    wa, wb = (frame("us-gaap", "WeightedAverageNumberOfSharesOutstandingBasic", "shares", p) for p in ("CY2025Q3", "CY2026Q3"))
    cover = {}
    for p in ("CY2026Q3I", "CY2026Q4I"):
        cover.update(frame("dei", "EntityCommonStockSharesOutstanding", "shares", p))
    public_before = set()
    for p in ("CY2025Q1I", "CY2025Q2I", "CY2025Q3I"):
        public_before |= set(frame("dei", "EntityCommonStockSharesOutstanding", "shares", p))
    proceeds = {}
    for tag in ("ProceedsFromIssuanceOfCommonStock",):
        proceeds.update(frame("us-gaap", tag, "USD", "CY2026Q3"))
    t = get("https://www.sec.gov/files/company_tickers_exchange.json")
    tick = {}
    for row in t["data"]:
        r = dict(zip(t["fields"], row))
        tick.setdefault(r["cik"], []).append((r["ticker"], r["exchange"], r["name"]))
    rows, why = [], {}
    def skip(k):
        why[k] = why.get(k, 0) + 1
    for cik, e in b.items():
        s = a.get(cik)
        if not s or cik not in tick: skip("no start or ticker"); continue
        if s["accn"] != e["accn"]: skip("different reports"); continue
        if s["val"] <= 1000 or e["val"] <= 1000: skip("tiny"); continue
        g = e["val"] / s["val"] - 1
        c = cover.get(cik)
        # the count on the report's cover must agree, which catches typing slips such as thousands for units
        if not c or c["accn"] != e["accn"] or not 0.8 <= c["val"] / e["val"] <= 3: skip("cover disagrees"); continue
        w0, w1 = wa.get(cik), wb.get(cik)
        wg = w1["val"] / w0["val"] - 1 if w0 and w1 and w0["accn"] == w1["accn"] and w0["val"] > 0 else None
        rows.append({"cik": cik, "ticker": tick[cik][0][0], "all": [x[0] for x in tick[cik]], "exchange": tick[cik][0][1],
                     "company": tick[cik][0][2], "before": s["val"], "after": e["val"], "growth": round(g, 4), "avgGrowth": wg if wg is None else round(wg, 4),
                     "public2025": cik in public_before, "accn": e["accn"], "cover": c["val"], "coverDate": c["end"]})
    rows.sort(key=lambda r: -r["growth"])
    print("kept", len(rows), "skipped", why)
    json.dump(rows, open("share_counts_raw.json", "w"))


if __name__ == "__main__":
    main()
