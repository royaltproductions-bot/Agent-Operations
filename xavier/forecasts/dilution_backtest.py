"""Dilution Risk Forecast backtest: can filing history predict a new share sale (424B5 prospectus
supplement, i.e. a shelf takedown / ATM / registered direct) within 90 days?

Data: SEC EDGAR quarterly full-index, forms 424B5, S-3, S-3/A, S-1, 10-Q, 10-K.
Train on forecast dates 2021-2023, test out-of-sample 2024-2025. Gate: top picks >= 2x base rate.
Population: companies that filed a 10-Q or 10-K in the prior 12 months (i.e. reporting issuers).
"""
import os, re, sys, time, json, urllib.request
from datetime import date, timedelta
from collections import defaultdict

UA = f"XavierDataLabs research {os.environ['SEC_CONTACT_EMAIL']}"
FORMS = {"424B5", "S-3", "S-3/A", "S-1", "10-Q", "10-K", "S-3ASR"}
LINE = re.compile(r"^(\S+)\s+(.+?)\s{2,}(\d+)\s+(\d{4}-\d{2}-\d{2})\s+(\S+)\s*$")

def fetch(y, q):
    url = f"https://www.sec.gov/Archives/edgar/full-index/{y}/QTR{q}/form.idx"
    for i in range(4):
        try:
            return urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=180).read().decode("latin-1")
        except Exception as e:
            print("retry", url, e, file=sys.stderr); time.sleep(5 * (i + 1))
    return ""

def load(y0=2018, y1=2026):
    ev = defaultdict(list); names = {}
    for y in range(y0, y1 + 1):
        for q in range(1, 5):
            if date(y, 3 * q - 2, 1) > date.today(): continue
            n = 0
            for ln in fetch(y, q).splitlines():
                f = ln.split(" ", 1)[0]
                if f not in FORMS: continue
                m = LINE.match(ln)
                if not m: continue
                f, name, cik, d, _ = m.groups()
                ev[int(cik)].append((date.fromisoformat(d), f)); names[int(cik)] = name.strip(); n += 1
            print(y, q, n, file=sys.stderr); time.sleep(0.3)
    for v in ev.values(): v.sort()
    return ev, names

def feats(h, T):
    if not any(f in ("10-Q", "10-K") and (T - d).days <= 365 for d, f in h): return None
    if any(f == "S-3ASR" and (T - d).days <= 3 * 365 for d, f in h): return None  # large seasoned issuers out
    o = [d for d, f in h if f == "424B5"]
    n2y = min(sum(1 for d in o if (T - d).days <= 730), 6)
    last = (T - o[-1]).days / 30.4 if o else 99
    lb = next(i for i, b in enumerate([3, 6, 12, 24, 999]) if last < b)
    shelf = int(any(f in ("S-3", "S-3/A", "S-3ASR") and (T - d).days <= 3 * 365 for d, f in h))
    recent_shelf = int(any(f in ("S-3", "S-3/A", "S-1") and (T - d).days <= 120 for d, f in h))
    return (n2y, lb, shelf, recent_shelf)

_sic = {}
def sic(c):
    if c in _sic: return _sic[c]
    url = f"https://data.sec.gov/submissions/CIK{c:010d}.json"
    out = (0, "", "", "")
    for i in range(3):
        try:
            j = json.loads(urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=60).read())
            a = (j.get("addresses") or {}).get("business") or {}
            out = (int(j.get("sic") or 0), j.get("sicDescription") or "", a.get("stateOrCountry") or "", ",".join(j.get("tickers") or []))
            break
        except Exception as e:
            print("sic retry", c, e, file=sys.stderr); time.sleep(2 * (i + 1))
    time.sleep(0.12); _sic[c] = out
    return out

def smallcap_ok(c):
    s = sic(c)[0]
    return s and not (6000 <= s <= 6799) and not (4900 <= s <= 4999)  # drop finance, REITs, funds, utilities

def main():
    ev, names = load()
    dates = lambda a, b: [date(y, m, 1) for y in range(a, b + 1) for m in (1, 4, 7, 10)]
    def sample(Ts):
        out = []
        for T in Ts:
            end = T + timedelta(days=90)
            for c, h in ev.items():
                hb = [x for x in h if x[0] < T]
                f = feats(hb, T) if hb else None
                if f is None: continue
                y = int(any(fm == "424B5" and T <= d < end for d, fm in h))
                out.append((T, c, f, y))
        return out
    train = sample(dates(2021, 2023)); test = sample([d for d in dates(2024, 2025) if d <= date(2025, 7, 1)])
    st = defaultdict(lambda: [0, 0])
    for _, _, f, y in train: st[f][0] += y; st[f][1] += 1
    base_tr = sum(y for *_, y in train) / len(train)
    rate = {f: (s[0] + 1) / (s[1] + 20) for f, s in st.items()}
    res = {"train_n": len(train), "test_n": len(test), "train_base": round(base_tr, 4), "per_date": []}
    lifts = defaultdict(list)
    for T in sorted({t for t, *_ in test}):
        pop = sorted([(rate.get(f, base_tr), y) for t, c, f, y in test if t == T], key=lambda r: -r[0])
        base = sum(y for _, y in pop) / len(pop)
        row = {"T": T.isoformat(), "pop": len(pop), "base": round(base, 4)}
        for k in (20, 50, 200):
            p = sum(y for _, y in pop[:k]) / k; row[f"p@{k}"] = round(p, 3); lifts[k].append(p / base)
        res["per_date"].append(row)
    res["mean_lift"] = {k: round(sum(v) / len(v), 2) for k, v in lifts.items()}
    res["best"] = [{"f": list(f), "rate": round(r, 3), "n": st[f][1]} for f, r in sorted(rate.items(), key=lambda kv: -kv[1])[:8]]
    flifts = defaultdict(list); res["filtered"] = []
    for T in sorted({t for t, *_ in test}):
        pop = sorted([(rate.get(f, base_tr), y, c) for t, c, f, y in test if t == T], key=lambda r: -r[0])
        base = sum(y for _, y, _ in pop) / len(pop)
        kept = [r for r in pop[:500] if smallcap_ok(r[2])][:200]
        row = {"T": T.isoformat(), "kept": len(kept), "base": round(base, 4)}
        for k in (50, 200):
            if len(kept) >= k:
                p = sum(y for _, y, _ in kept[:k]) / k; row[f"p@{k}"] = round(p, 3); flifts[k].append(p / base)
        res["filtered"].append(row)
    res["filtered_mean_lift"] = {k: round(sum(v) / len(v), 2) for k, v in flifts.items()}
    res["PASS"] = res["filtered_mean_lift"].get(50, 0) >= 2 and res["filtered_mean_lift"].get(200, 0) >= 2
    T = date.today(); live = []
    for c, h in ev.items():
        hb = [x for x in h if x[0] < T]
        f = feats(hb, T) if hb else None
        if f: live.append((rate.get(f, base_tr), c, hb))
    live.sort(key=lambda r: -r[0])
    picks = []
    for sc, c, hb in live[:600]:
        if not smallcap_ok(c): continue
        s_, d_, st_, tk = sic(c)
        o = [d for d, f in hb if f == "424B5"]
        n2 = sum(1 for d in o if (T - d).days <= 730)
        last = round((T - o[-1]).days / 30.4, 1) if o else None
        shelf = any(f in ("S-3", "S-3/A") and (T - d).days <= 3 * 365 for d, f in hb)
        why = f"{n2} share-sale prospectuses (424B5) in the last 2 years"
        if last is not None: why += f"; last one {last} months ago"
        if shelf: why += "; active S-3 shelf registration"
        picks.append({"company": names[c], "tickers": tk, "dilutionProbability90d": round(sc, 3), "industry": d_,
                      "state": st_, "offeringsLast2Years": n2, "monthsSinceLastOffering": last, "activeShelf": shelf,
                      "why": why, "cik": c, "secFilings": f"https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK={c}&type=424B5"})
        if len(picks) >= 200: break
    picks.sort(key=lambda p: (-p["dilutionProbability90d"], p["monthsSinceLastOffering"] if p["monthsSinceLastOffering"] is not None else 99))
    for k, p in enumerate(picks, 1): p["rank"] = k
    print("LIVE_SAMPLE")
    for p in picks[:10]: print(f"{p['rank']}|{p['dilutionProbability90d']}|{p['company']}|{p['tickers']}|{p['why']}")
    print(json.dumps(res, indent=1))
    os.makedirs("out", exist_ok=True)
    json.dump({"asOf": T.isoformat(), "picks": picks}, open("out/live_dilution.json", "w"), indent=1)
    json.dump(res, open("out/dilution_backtest.json", "w"), indent=1)

if __name__ == "__main__":
    main()
