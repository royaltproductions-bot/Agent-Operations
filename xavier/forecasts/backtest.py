"""Open Forecasts backtest: can filing history predict a new Form D within 90 days?

Data: SEC EDGAR quarterly full-index (form.idx), Form D and D/A only.
Train on forecast dates in 2021-2023, test out-of-sample on 2024-2025.
Pass gate: top-ranked picks must beat the base rate (random pick) by >= 2x.
Contact email comes from env SEC_CONTACT_EMAIL (never hard-coded).
"""
import os, re, sys, time, json, urllib.request
from datetime import date, timedelta
from collections import defaultdict

UA = f"XavierDataLabs research {os.environ['SEC_CONTACT_EMAIL']}"
LINE = re.compile(r"^(D|D/A)\s+(.+?)\s{2,}(\d+)\s+(\d{4}-\d{2}-\d{2})\s+(\S+)\s*$")
FUNDY = re.compile(r"\b(FUND|FUNDS|L\.?P\.?|PARTNERS|INVESTORS|PORTFOLIO|SERIES|SPV|TRUST|REIT|CO-INVEST|FEEDER|OPPORTUNITY|OPPORTUNITIES|VENTURES|CAPITAL)\b")

def fetch(y, q):
    url = f"https://www.sec.gov/Archives/edgar/full-index/{y}/QTR{q}/form.idx"
    for i in range(4):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            return urllib.request.urlopen(req, timeout=120).read().decode("latin-1")
        except Exception as e:
            print("retry", url, e, file=sys.stderr); time.sleep(5 * (i + 1))
    raise SystemExit(f"failed {url}")

def load(y0=2016, y1=2026):
    rows = []  # (cik, date, is_amend, name)
    for y in range(y0, y1 + 1):
        for q in range(1, 5):
            if date(y, 3 * q - 2, 1) > date.today(): continue
            try:
                txt = fetch(y, q)
            except SystemExit:
                continue
            n = 0
            for ln in txt.splitlines():
                if not (ln.startswith("D ") or ln.startswith("D/A ")): continue
                m = LINE.match(ln)
                if not m: continue
                f, name, cik, d, _ = m.groups()
                rows.append((int(cik), date.fromisoformat(d), f == "D/A", name.strip(), _)); n += 1
            print(y, q, n, file=sys.stderr); time.sleep(0.3)
    return rows

def features(hist, T):
    """hist: sorted list of (date, is_amend) before T for one CIK."""
    origs = [d for d, a in hist if not a]
    if not origs: return None
    gap = (T - origs[-1]).days / 30.4
    if gap > 60: return None
    gb = next(i for i, b in enumerate([6, 12, 18, 24, 36, 61]) if gap < b)
    n = min(len(origs), 4)
    recent_amend = int(any(a and (T - d).days <= 365 for d, a in hist))
    cadence = 0
    if len(origs) >= 2:
        avg = (origs[-1] - origs[0]).days / 30.4 / (len(origs) - 1)
        cadence = 1 if avg <= 0 else (2 if gap >= 0.8 * avg else 3)  # 2 = "due" by own rhythm
    return (gb, n, recent_amend, cadence)

NON_OP = {"Pooled Investment Fund", "REITS and Finance", "Other Real Estate", "Residential",
          "Commercial", "Investing", "Commercial Banking", "Insurance", "Investment Banking",
          "Other Banking and Financial Services", "Lodging and Conventions", "Construction"}
_cache = {}
def doc(cik, fn):
    """Fetch primary_doc.xml for a filing; return dict of key fields."""
    key = (cik, fn)
    if key in _cache: return _cache[key]
    adsh = fn.rsplit("/", 1)[-1].replace(".txt", "").replace("-", "")
    url = f"https://www.sec.gov/Archives/edgar/data/{cik}/{adsh}/primary_doc.xml"
    out = {}
    for i in range(3):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            x = urllib.request.urlopen(req, timeout=60).read().decode("utf-8", "replace")
            g = lambda t: (re.search(f"<{t}>(.*?)</{t}>", x, re.S) or [None, ""])[1].strip()
            out = {"industry": g("industryGroupType"), "pooled": "isPooledInvestmentFund>true" in x,
                   "city": g("city"), "state": g("stateOrCountry"), "offering": g("totalOfferingAmount"),
                   "sold": g("totalAmountSold"), "year_inc": g("value") if "<yearOfInc>" in x else "",
                   "entity": g("entityType")}
            break
        except Exception as e:
            print("doc retry", url, e, file=sys.stderr); time.sleep(2 * (i + 1))
    time.sleep(0.12)
    _cache[key] = out
    return out

# The list is sold as US companies. SEC address codes outside this set (A1 = British Columbia, X0 = UK...) are foreign.
US = set("AL AK AZ AR CA CO CT DE DC FL GA HI ID IL IN IA KS KY LA ME MD MA MI MN MS MO MT NE NV NH NJ NM NY NC ND OH "
         "OK OR PA RI SC SD TN TX UT VT VA WA WV WI WY PR".split())

def operating(info):
    """An operating company (not a fund, bank or real estate vehicle) based in the US."""
    return bool(info) and info.get("state") in US and not info.get("pooled") and info.get("industry") not in NON_OP and info.get("industry") != ""

def main():
    rows = load()
    by = defaultdict(list); names = {}
    files = defaultdict(list)
    for cik, d, a, name, fn in rows:
        by[cik].append((d, a)); names[cik] = name
        if not a: files[cik].append((d, fn))
    for v in by.values(): v.sort()
    ops = {c for c, nm in names.items() if not FUNDY.search(nm.upper())}
    def dates(y0, y1):
        return [date(y, m, 1) for y in range(y0, y1 + 1) for m in (1, 4, 7, 10)]
    def sample(Ts):
        out = []
        for T in Ts:
            end = T + timedelta(days=90)
            for c in ops:
                h = [x for x in by[c] if x[0] < T]
                if not h: continue
                f = features(h, T)
                if f is None: continue
                y = int(any((not a) and T <= d < end for d, a in by[c]))
                out.append((T, c, f, y))
        return out
    train = sample(dates(2021, 2023)); test = sample([d for d in dates(2024, 2025) if d <= date(2025, 7, 1)])
    stat = defaultdict(lambda: [0, 0])
    for _, _, f, y in train: stat[f][0] += y; stat[f][1] += 1
    rate = {f: (s[0] + 1) / (s[1] + 20) for f, s in stat.items()}
    base_tr = sum(y for *_, y in train) / len(train)
    res = {"train_n": len(train), "test_n": len(test), "train_base": base_tr, "per_date": []}
    lifts = defaultdict(list)
    for T in sorted({t for t, *_ in test}):
        pop = [(rate.get(f, base_tr), y, c) for t, c, f, y in test if t == T]
        base = sum(y for _, y, _ in pop) / len(pop)
        pop.sort(key=lambda r: -r[0])
        row = {"T": T.isoformat(), "pop": len(pop), "base": round(base, 4)}
        for k in (20, 50, 200, 1000):
            p = sum(y for _, y, _ in pop[:k]) / k
            row[f"p@{k}"] = round(p, 3); lifts[k].append(p / base if base else 0)
        res["per_date"].append(row)
    res["mean_lift"] = {k: round(sum(v) / len(v), 2) for k, v in lifts.items()}
    def last_file(c, T):
        fs = [fn for d, fn in files[c] if d < T]
        return fs[-1] if fs else None
    # filtered evaluation: only operating companies (industry from latest Form D before T)
    flifts = defaultdict(list); res["filtered"] = []
    for T in sorted({t for t, *_ in test}):
        pop = [(rate.get(f, base_tr), y, c) for t, c, f, y in test if t == T]
        base = sum(y for _, y, _ in pop) / len(pop)
        pop.sort(key=lambda r: -r[0])
        kept = []
        for sc, y, c in pop[:1000]:
            fn = last_file(c, T)
            if fn and operating(doc(c, fn)): kept.append((sc, y, c))
            if len(kept) >= 200: break
        row = {"T": T.isoformat(), "kept": len(kept), "base": round(base, 4)}
        for k in (20, 50, 200):
            if len(kept) >= k:
                p = sum(y for _, y, _ in kept[:k]) / k
                row[f"p@{k}"] = round(p, 3); flifts[k].append(p / base if base else 0)
        res["filtered"].append(row)
    res["filtered_mean_lift"] = {k: round(sum(v) / len(v), 2) for k, v in flifts.items()}
    # live forecast as of today
    T = date.today()
    live = []
    for c in ops:
        h = [x for x in by[c] if x[0] < T]
        if not h: continue
        f = features(h, T)
        if f is None: continue
        live.append((rate.get(f, base_tr), c, f))
    live.sort(key=lambda r: -r[0])
    picks = []
    for sc, c, f in live[:2500]:
        fn = last_file(c, T)
        info = doc(c, fn) if fn else {}
        if not operating(info): continue
        origs = [d for d, a in by[c] if not a]
        gap = round((T - origs[-1]).days / 30.4, 1)
        avg = round((origs[-1] - origs[0]).days / 30.4 / (len(origs) - 1), 1) if len(origs) > 1 else None
        why = f"{len(origs)} prior SEC raises; last one {gap} months ago"
        if avg: why += f"; usually raises every {avg} months"
        if f[2]: why += "; offering amended in the last year (still active)"
        picks.append({"company": names[c], "cik": c, "raiseProbability90d": round(sc, 3),
                      "industry": info["industry"], "city": info["city"], "state": info["state"],
                      "priorRaises": len(origs), "lastRaiseFiled": origs[-1].isoformat(),
                      "monthsSinceLastRaise": gap, "typicalMonthsBetweenRaises": avg, "why": why,
                      "lastOfferingUsd": info["offering"], "lastSoldUsd": info["sold"],
                      "secFilings": f"https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK={c}&type=D"})
        if len(picks) >= 260: break
    # tie-break: same probability -> more recent last raise first; drop obvious holding/asset vehicles
    picks = [p for p in picks if not re.search(r"\b(ASSETS|HOLDINGS,? LLC|CONSOLIDATED)\b", p["company"].upper())]
    picks.sort(key=lambda p: (-p["raiseProbability90d"], p["monthsSinceLastRaise"]))
    picks = picks[:200]
    for i, p in enumerate(picks, 1): p["rank"] = i
    res["live_asof"] = T.isoformat(); res["live_count"] = len(picks)
    top = sorted(rate.items(), key=lambda kv: -kv[1])[:10]
    res["best_buckets"] = [{"gap_bucket": f[0], "n_prior": f[1], "recent_amend": f[2], "cadence": f[3], "rate": round(r, 3), "n": stat[f][1]} for f, r in top]
    fl = res["filtered_mean_lift"]
    passed = fl.get(50, 0) >= 2 and fl.get(200, 0) >= 2
    res["PASS"] = passed
    print(json.dumps(res, indent=1))
    os.makedirs("out", exist_ok=True); json.dump(res, open("out/backtest.json", "w"), indent=1)
    json.dump({"asOf": T.isoformat(), "picks": picks}, open("out/live_forecast.json", "w"), indent=1)
    print("LIVE_SAMPLE")
    for x in picks[:10]:
        print(f"{x['rank']}|{x['raiseProbability90d']}|{x['company']}|{x['industry']}|{x['state']}|{x['why']}")

if __name__ == "__main__":
    main()
