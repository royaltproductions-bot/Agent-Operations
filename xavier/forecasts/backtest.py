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

def load(y0=2016, y1=2025):
    rows = []  # (cik, date, is_amend, name)
    for y in range(y0, y1 + 1):
        for q in range(1, 5):
            txt = fetch(y, q); n = 0
            for ln in txt.splitlines():
                if not (ln.startswith("D ") or ln.startswith("D/A ")): continue
                m = LINE.match(ln)
                if not m: continue
                f, name, cik, d, _ = m.groups()
                rows.append((int(cik), date.fromisoformat(d), f == "D/A", name.strip())); n += 1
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

def main():
    rows = load()
    by = defaultdict(list); names = {}
    for cik, d, a, name in rows:
        by[cik].append((d, a)); names[cik] = name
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
    top = sorted(rate.items(), key=lambda kv: -kv[1])[:10]
    res["best_buckets"] = [{"gap_bucket": f[0], "n_prior": f[1], "recent_amend": f[2], "cadence": f[3], "rate": round(r, 3), "n": stat[f][1]} for f, r in top]
    passed = res["mean_lift"][50] >= 2 and res["mean_lift"][200] >= 2
    res["PASS"] = passed
    print(json.dumps(res, indent=1))
    os.makedirs("out", exist_ok=True); json.dump(res, open("out/backtest.json", "w"), indent=1)

if __name__ == "__main__":
    main()
