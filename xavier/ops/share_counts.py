"""Free page data: which US-listed companies grew their share count the most in 2026.

Compares common shares outstanding on Dec 31, 2025 and Sep 30, 2026. Both numbers must come from the SAME
quarterly report, which restates the older one after a stock split, so splits don't look like new shares.
"""
import base64, hashlib, html, json, os, re, sys, time, urllib.error, urllib.request

sys.path.insert(0, os.path.dirname(__file__))

UA = {"User-Agent": "Xavier Data Labs " + os.environ.get("SEC_CONTACT_EMAIL", "")}
# Reports that contradict themselves on the share count, found by reading each top-50 filing on 29 Dec 2026.
DROP = {1106644, 1868419}  # China Pharma, Cycurion
PAGE = "xavier/site/most-diluted-stocks-2026.html"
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
        if cik in DROP: skip("report contradicts itself"); continue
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
    # Stocks without a clean Jan 1 comparison still get an answer from the average share counts in one report.
    have, year = {r["cik"] for r in rows}, []
    for cik, w1 in wb.items():
        w0, c = wa.get(cik), cover.get(cik)
        if cik in DROP or cik in have or cik not in tick or not w0 or w0["accn"] != w1["accn"] or min(w0["val"], w1["val"]) <= 1000:
            continue
        if w1["val"] / w0["val"] > 5:  # a jump this big needs the second check that only the main list has
            continue
        if c and not 0.5 <= c["val"] / w1["val"] <= 3 or not c and not 0.4 <= w1["val"] / w0["val"] <= 4:
            continue
        year.append({"all": [x[0] for x in tick[cik]], "company": tick[cik][0][2], "before": w0["val"], "after": w1["val"]})
    build(rows, year)


def tidy(name):
    name = re.sub(r"\s*/[A-Z]{2,3}/?$", "", name.strip())
    if name.isupper():
        name = re.sub(r"[A-Za-z][A-Za-z']*", lambda m: m[0].capitalize(), name)
        name = re.sub(r"\b(Llc|Plc|Nv|Sa|Ai|Usa|Us|Ii|Iii)\b", lambda m: m[0].upper(), name)
    return name.replace("Volitionrx", "VolitionRx").replace("Amc ", "AMC ")


def build(rows, year):
    """Ranks only Nasdaq and NYSE companies that were already public in 2025, so new listings and ETFs stay out."""
    main = [r for r in rows if r["exchange"] in ("Nasdaq", "NYSE") and r["public2025"] and r["avgGrowth"] is not None]
    top = [r for r in main if r["avgGrowth"] > 0.2][:50]  # the average count must have grown too
    f = json.load(open("xavier/site/dilution.json"))
    listed = lambda t: base64.b64encode(hashlib.pbkdf2_hmac("sha256", t.encode(), f["salt"].encode(), f["rounds"])[:12]).decode() in f["check"]
    n = len(main)
    doc = {"from": "2025-12-31", "to": "2026-09-30", "compared": n, "grew": sum(r["growth"] > 0 for r in main), "doubled": sum(r["growth"] >= 1 for r in main),
           "tenfold": sum(r["growth"] >= 9 for r in main), "shrank": sum(r["growth"] < 0 for r in main),
           "median": sorted(r["growth"] for r in main)[n // 2], "onForecast": sum(any(map(listed, r["all"])) for r in top), "forecastDate": f["asOf"],
           "top": [{"ticker": r["ticker"], "company": tidy(r["company"]), "before": r["before"], "after": r["after"],
                    "filing": f"https://www.sec.gov/Archives/edgar/data/{r['cik']}/{r['accn'].replace('-', '')}/"} for r in top],
           # ticker: [name, before, after, 1 if these are quarterly averages a year apart]
           "stocks": {t: [tidy(r["company"]), r["before"], r["after"]] + tail for group, tail in ((year, [1]), (rows, [])) for r in group for t in r["all"]}}
    json.dump(doc, open(OUT, "w"), separators=(",", ":"), ensure_ascii=False)
    s, e = open(PAGE).read(), html.escape
    lines = "".join(f"<tr><td>{i}</td><td><b><a href=\"{r['ticker'].lower()}-stock-dilution-2026.html\">{e(r['ticker'])}</a></b><small>{e(r['company'])}</small></td><td class=\"num\">{r['before']:,}</td><td class=\"num\">{r['after']:,}</td>"
                    f"<td class=\"num x\">{times(r['after'] / r['before'])}</td><td class=\"num left\">{left(r['before'] / r['after'])}</td><td class=\"why\"><a target=\"_blank\" rel=\"noopener\" href=\"{r['filing']}\">SEC filing</a></td></tr>\n" for i, r in enumerate(doc["top"], 1))
    s = re.sub(r"(<tbody id=\"rows\">).*?(</tbody>)", lambda m: m[1] + "\n" + lines + m[2], s, flags=re.S)
    for k in ("compared", "grew", "doubled", "tenfold", "onForecast"):
        s = re.sub(rf"(<b data-n=\"{k}\">)[^<]*", lambda m: m[1] + f"{doc[k]:,}", s)
    open(PAGE, "w").write(s)
    print({k: v for k, v in doc.items() if k not in ("top", "stocks")}, "stocks", len(doc["stocks"]))


def times(x):
    return f"{x:,.0f}x" if x >= 10 else f"{x:.1f}x"


def left(share):
    """What an owner of 1% would have now."""
    p = share  # 1% times the share that is left, in percent
    return f"{p:.2f}%" if p >= 0.1 else f"{p:.3f}%" if p >= 0.01 else f"{p:.4f}%"


if __name__ == "__main__":
    main()
