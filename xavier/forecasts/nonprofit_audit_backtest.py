"""Research: do nonprofits that just grew past their state's audit line start getting audited?

Source: IRS annual extract of Form 990 data (public). Prints counts only, never names.
"""
import csv, io, sys, urllib.request, zipfile

BASE = "https://www.irs.gov/pub/irs-soi/{y}eoextract990.zip"
UA = {"User-Agent": "Mozilla/5.0 (public data research)"}
csv.field_size_limit(10**8)


def open_extract(yy):
    data = urllib.request.urlopen(urllib.request.Request(BASE.format(y=yy), headers=UA), timeout=600).read()
    z = zipfile.ZipFile(io.BytesIO(data))
    name = max(z.namelist(), key=lambda n: z.getinfo(n).file_size)
    f = io.TextIOWrapper(z.open(name), encoding="latin-1")
    first = f.readline()
    f.seek(0)
    delim = "," if first.count(",") > 50 else "\t" if "\t" in first else " "
    return name, csv.DictReader(f, delimiter=delim)


# State audit lines for registered charities: (dollars, basis). Checked 2026-12-26 at
# https://www.harborcompliance.com/charitable-registration-audit-requirements
C, R, CP, X = "contributions", "revenue", "contributions+program", "expenses"
LINES = {"AR": (1_000_000, C), "CA": (2_000_000, R), "CT": (1_000_000, R), "FL": (1_000_000, C), "GA": (1_000_000, C), "IL": (500_000, CP),
         "KS": (500_000, C), "MD": (750_000, C), "MA": (1_000_000, R), "MI": (575_000, C), "MN": (750_000, R), "MS": (750_000, C),
         "NH": (2_000_000, R), "NJ": (1_000_000, C), "NM": (750_000, X), "NY": (1_000_000, R), "PA": (750_000, C), "RI": (1_000_000, R),
         "TN": (1_000_000, R), "WV": (500_000, R), "WI": (1_000_000, C)}


def num(v):
    try:
        return int(float(v or 0))
    except ValueError:
        return 0


def states():
    out = {}
    for i in (1, 2, 3, 4):
        data = urllib.request.urlopen(urllib.request.Request(f"https://www.irs.gov/pub/irs-soi/eo{i}.csv", headers=UA), timeout=600).read()
        for r in csv.DictReader(io.StringIO(data.decode("latin-1"))):
            out[r["EIN"].zfill(9)] = r["STATE"]
    return out


def filings(yy):
    """{EIN: {tax period: facts}} for 501(c)(3) full Form 990 filers."""
    out = {}
    for r in open_extract(yy)[1]:
        r = {k.lower(): v for k, v in r.items() if k}
        if r["subseccd"].strip().lstrip("0") != "3":
            continue
        c, p = num(r["totcntrbgfts"]), num(r["totprgmrevnue"])
        out.setdefault(r["ein"].zfill(9), {})[r["tax_pd"]] = {
            C: c, R: num(r["totrevenue"]), CP: c + p, X: num(r["totfuncexpns"]),
            "audited": "Y" in (r["sepindaudfinstmtcd"] + r["inclinfinstmtcd"]).upper()}
    return out


def backtest():
    """Crossed the state's line in year N with no audit reported. Audited in year N+1?"""
    from collections import Counter
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(5) as ex:
        st, *years = [f.result() for f in [ex.submit(states)] + [ex.submit(filings, y) for y in ("22", "23", "24", "25")]]
    hist = {}
    for y in years:
        for e, d in y.items():
            hist.setdefault(e, {}).update(d)
    print("charities", len(hist), "with state", sum(e in st for e in hist))
    prev = lambda pd: str(int(pd) - 100)
    nxt = lambda pd: str(int(pd) + 100)
    groups, by_state, live = {}, {}, Counter()
    for e, d in hist.items():
        s = st.get(e)
        if s not in LINES:
            continue
        line, basis = LINES[s]
        for pd, f in d.items():
            b = d.get(prev(pd))
            if f["audited"] or not b or b["audited"]:
                continue
            now, was = f[basis] / line, b[basis] / line
            g = ("crossed 1.0-1.25x" if now < 1.25 else "crossed 1.25-2x" if now < 2 else "crossed 2x+") if was < 1 <= now else \
                "over both years" if was >= 1 and now >= 1 else "under, 0.75-1x" if .75 <= now < 1 and was < 1 else \
                "under, below 0.5x" if now < .5 and was < 1 else None
            if not g:
                continue
            a = d.get(nxt(pd))
            if a is None:
                if pd >= "202406" and "crossed" in g:
                    live[s] += 1
                continue
            t = groups.setdefault(g, Counter()); t["n"] += 1; t["a"] += a["audited"]
            if "crossed" in g:
                again = a[basis] >= line
                t = by_state.setdefault(s, Counter()); t["n"] += 1; t["a"] += a["audited"]; t["again"] += again; t["again_a"] += again and a["audited"]
    print("no audit reported two years running, then audited the next year:")
    for g, t in sorted(groups.items()):
        print(f"  {g}: {t['a']}/{t['n']} = {t['a']/t['n']:.1%}")
    print("crossers by state (audited next year | of those still over the line):")
    for s, t in sorted(by_state.items(), key=lambda x: -x[1]["n"]):
        print(f"  {s}: {t['a']}/{t['n']} = {t['a']/t['n']:.1%} | {t['again_a']}/{t['again']} = {t['again_a']/(t['again'] or 1):.1%} | live {live[s]}")
    print("live list size (latest filing crossed, next year not filed):", sum(live.values()))


if __name__ == "__main__":
    backtest()
