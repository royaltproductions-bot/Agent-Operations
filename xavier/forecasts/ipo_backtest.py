"""IPO filing forecast backtest: which private companies file their first S-1/F-1 within 180 days?

Population: operating companies with a Form D in the last 36 months and no public-company filings yet.
Data: SEC EDGAR quarterly full-index plus the SEC's bulk Form D data sets (amounts, industry, age).
Every feature uses only filings dated before the forecast date. Training labels close before the first test date.
Gate: top 50 must beat a random pick by >= 3x AND beat the naive "largest total raised" ranking.
Launch gate (fixed before this run): on 2025-2026 dates, of the distinct companies that made a top 50,
at least 5% filed within 180 days of being listed. Each company counts once however often it was listed.
Walk-forward: the model is refitted for every test date on labels that had already closed.
Contact email comes from env SEC_CONTACT_EMAIL (never hard-coded). Prints metrics only, never the live picks.
"""
import csv, io, json, os, re, statistics, sys, time, urllib.request, zipfile
from bisect import bisect_left
from collections import defaultdict
from datetime import date, timedelta
import numpy as np
from sklearn.ensemble import HistGradientBoostingClassifier

UA = f"XavierDataLabs research {os.environ['SEC_CONTACT_EMAIL']}"
IPO = {"S-1", "F-1"}
PUBLIC = IPO | {"S-11", "10-K", "10-Q", "8-K", "20-F", "40-F", "6-K", "10-12G", "10-12B", "8-A12B", "8-A12G", "424B4"}
LINE = re.compile(r"^(\S+(?: \S+)*)\s{2,}(.+?)\s{2,}(\d+)\s+(\d{4}-\d{2}-\d{2})\s+(\S+)\s*$")
FUNDY = re.compile(r"\b(FUND|FUNDS|L\.?P\.?|SPV|TRUST|REIT|FEEDER|ACQUISITION|SERIES)\b")
NON_OP = {"Pooled Investment Fund", "REITS and Finance", "Other Real Estate", "Residential", "Commercial",
          "Investing", "Commercial Banking", "Insurance", "Investment Banking",
          "Other Banking and Financial Services", "Lodging and Conventions", "Construction"}
HORIZON = 180
FIRST_YEAR = 2014

def get(url):
    for i in range(4):
        try:
            data = urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=180).read()
            time.sleep(0.2)
            return data
        except Exception as e:
            print("retry", url, e, file=sys.stderr); time.sleep(5 * (i + 1))
    raise SystemExit(f"failed {url}")

def load():
    formd, first_public, first_ipo = [], {}, {}
    today = date.today()
    for y in range(FIRST_YEAR, today.year + 1):
        for q in range(1, 5):
            if date(y, 3 * q - 2, 1) > today: continue
            for ln in get(f"https://www.sec.gov/Archives/edgar/full-index/{y}/QTR{q}/form.idx").decode("latin-1").splitlines():
                m = LINE.match(ln)
                if not m: continue
                f, name, cik, d, path = m.groups()
                if f in ("D", "D/A"):
                    formd.append((path.rsplit("/", 1)[-1][:-4], int(cik), date.fromisoformat(d), f == "D/A", name))
                elif f in PUBLIC:
                    c, d = int(cik), date.fromisoformat(d)
                    if d < first_public.get(c, date.max): first_public[c] = d
                    if f in IPO and d < first_ipo.get(c, date.max): first_ipo[c] = d
    return formd, first_public, first_ipo

def load_details():
    page = get("https://www.sec.gov/data-research/sec-markets-data/form-d-data-sets").decode("utf-8", "replace")
    links = sorted(set(re.findall(r'href="([^"]*/form-d-data-sets/[^"]+\.zip)"', page)))
    out, latest = {}, None
    for link in links:
        yr = re.search(r"/(\d{4})q(\d)", link.lower())
        if not yr or int(yr[1]) < FIRST_YEAR: continue
        latest = max(latest or "", yr[1] + "Q" + yr[2])
        z = zipfile.ZipFile(io.BytesIO(get(link if link.startswith("http") else "https://www.sec.gov" + link)))
        def table(name):
            n = next(x for x in z.namelist() if x.upper().endswith(name))
            return csv.DictReader(io.TextIOWrapper(z.open(n), "utf-8", "replace"), delimiter="\t", quoting=csv.QUOTE_NONE)
        people = defaultdict(int)
        for r in table("RELATEDPERSONS.TSV"): people[r["ACCESSIONNUMBER"]] += 1
        for r in table("OFFERING.TSV"):
            def num(k):
                try: return float(r.get(k) or 0)
                except ValueError: return 0.0
            out[r["ACCESSIONNUMBER"]] = (r.get("INDUSTRYGROUPTYPE", ""), num("TOTALAMOUNTSOLD"), num("TOTALNUMBERALREADYINVESTED"),
                                         people[r["ACCESSIONNUMBER"]])
    print("form D data sets", len(links), "latest", latest, "offerings", len(out), file=sys.stderr)
    if len(out) < 100000: raise SystemExit("Form D data sets did not load")
    return out

def main():
    formd, first_public, first_ipo = load()
    det = load_details()
    hist = defaultdict(list)
    for acc, cik, d, amend, name in formd:
        if FUNDY.search(name.upper()) or acc not in det: continue
        hist[cik].append((d, amend) + det[acc])
    hist = {c: sorted(h) for c, h in hist.items() if h}
    hist = {c: h for c, h in hist.items() if sorted(h)[-1][2] not in NON_OP | {""}}
    inds = {n: i for i, n in enumerate(sorted({x[2] for h in hist.values() for x in h}))}

    def row(h, T):
        origs = [x for x in h if not x[1]]
        if not origs or (T - h[-1][0]).days > 1096: return None
        sold = [x[3] for x in origs]
        return [len(origs), len(h) - len(origs), (T - h[-1][0]).days, (T - origs[-1][0]).days, (T - h[0][0]).days,
                np.log1p(sum(sold)), np.log1p(max(sold)), np.log1p(sold[-1]), np.log1p(max(x[4] for x in h)),
                np.log1p(sum(x[3] for x in origs if (T - x[0]).days <= 730)), inds[h[-1][2]],
                np.log1p(h[-1][4]) - np.log1p(h[0][4]), h[-1][5], h[-1][5] - h[0][5],
                np.log1p(sold[-1]) - np.log1p(sold[-2]) if len(sold) > 1 else np.nan]

    def sample(T):
        X, y, ids = [], [], []
        for c, h in hist.items():
            if first_public.get(c, date.max) < T: continue
            r = row(h[:bisect_left(h, (T,))], T)
            if r is None: continue
            X.append(r); ids.append(c); y.append(int(T <= first_ipo.get(c, date.max) < T + timedelta(days=HORIZON)))
        return np.array(X), np.array(y), ids

    quarters = [date(y, m, 1) for y in range(2017, 2027) for m in (1, 4, 7, 10)]
    split = date(2023, 7, 1)
    samples = {T: sample(T) for T in quarters if T + timedelta(days=HORIZON) <= date.today()}
    tests = [T for T in samples if T >= split]
    base, hits = {}, {}
    listed = defaultdict(lambda: defaultdict(set))  # slice -> "picks"/"hits" -> distinct companies
    per_date = []
    for T in tests:
        tr = [s for t, s in samples.items() if t + timedelta(days=HORIZON) <= T]
        model = HistGradientBoostingClassifier(max_iter=150, learning_rate=0.05, max_leaf_nodes=15, min_samples_leaf=100,
                                               l2_regularization=5, categorical_features=[10], random_state=0)
        model.fit(np.concatenate([t[0] for t in tr]), np.concatenate([t[1] for t in tr]))
        Xt, yt, ids = samples[T]
        bio = Xt[:, 10] == inds["Biotechnology"]
        p = model.predict_proba(Xt)[:, 1]
        r = {"T": T.isoformat(), "pop": len(yt), "ipos": int(yt.sum()), "bio_ipos": int(yt[bio].sum())}
        for tag, score, keep in (("model", p, None), ("naive", Xt[:, 5], None), ("bio", p, bio), ("nonbio", p, ~bio)):
            idx = np.arange(len(yt)) if keep is None else np.flatnonzero(keep)
            o = idx[np.argsort(-score[idx], kind="stable")]
            base[tag] = base.get(tag, []) + [float(yt[idx].mean())]
            for k in (20, 50, 200): hits.setdefault((tag, k), []).append(int(yt[o[:k]].sum()))
            r[f"{tag}_hits@50"] = hits[tag, 50][-1]
            for era in ["all"] + (["2025+"] if T.year >= 2025 else []):
                for i in o[:50]:
                    listed[f"{tag} {era}"]["picks"].add(ids[i])
                    if yt[i]: listed[f"{tag} {era}"]["hits"].add(ids[i])
        per_date.append(r)
    res = {"tests": per_date}
    for tag in base:
        res[tag] = {k: {"hit_rate": round(sum(hits[tag, k]) / (k * len(tests)), 4),
                        "lift": round(sum(hits[tag, k]) / max(k * sum(base[tag]), 1e-9), 1)} for k in (20, 50, 200)}
    res["distinct_top50"] = {n: {"picks": len(v["picks"]), "hits": len(v["hits"]),
                                 "rate": round(len(v["hits"]) / len(v["picks"]), 4)} for n, v in listed.items()}
    res["PASS_random_and_naive"] = res["model"][50]["lift"] >= 3 and res["model"][50]["lift"] > res["naive"][50]["lift"]
    res["PASS_launch"] = res["distinct_top50"]["model 2025+"]["rate"] >= 0.05

    # Public insight: after a first Form D, how many operating companies file for new money again?
    firsts, gaps, back = 0, [], {12: 0, 24: 0, 36: 0}
    sizes = defaultdict(list)  # money sold in the first filing -> months to next one (None if never)
    for h in hist.values():
        o = [x[0] for x in h if not x[1]]
        if not o or not date(2018, 1, 1) <= o[0] < date(2023, 1, 1): continue  # 4+ years of prior history checked, 3+ after
        firsts += 1
        nxt = next((d for d in o[1:] if (d - o[0]).days > 30), None)
        first_sold = next(x[3] for x in h if not x[1])
        size = ("a: none yet" if first_sold <= 0 else "b: under $1M" if first_sold < 1e6 else "c: $1M-5M" if first_sold < 5e6
                else "d: $5M-20M" if first_sold < 2e7 else "e: $20M+")
        sizes[size].append((nxt - o[0]).days / 30.4 if nxt else None)
        if nxt:
            gaps.append((nxt - o[0]).days / 30.4)
            for m in back: back[m] += gaps[-1] <= m
    res["insight"] = {"first_time_filers_2018_2022": firsts, "back_within_months_pct": {m: round(100 * v / firsts, 1) for m, v in back.items()},
                      "median_gap_months_if_within_36": round(statistics.median(g for g in gaps if g <= 36), 1)}
    res["insight_by_first_size"] = {k: {"companies": len(v), "back_24m_pct": round(100 * sum(g is not None and g <= 24 for g in v) / len(v), 1),
                                        "median_gap_months_if_within_36": round(statistics.median(g for g in v if g is not None and g <= 36), 1)}
                                    for k, v in sorted(sizes.items())}
    print(json.dumps(res, indent=1))

if __name__ == "__main__":
    main()
