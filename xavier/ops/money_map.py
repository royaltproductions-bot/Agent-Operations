"""Money Map 2026: the US companies that reported the most new money to the SEC this year, by state.

Source: Form D. Finished quarters come from the SEC's quarterly data sets; quarters without
one yet are read filing by filing. Counts money sold in new (original) filings only, because an
amendment restates an older offering. Funds, banks, real estate and mergers are left out.
Writes xavier/site/money-map-2026.json and xavier/site/report-2026.json. Needs SEC_CONTACT_EMAIL.
"""
import csv, html, io, json, os, re, sys, time, urllib.error, urllib.request, zipfile
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime
from statistics import median
sys.path.insert(0, "xavier/forecasts")
from backtest import FUNDY, LINE, NON_OP, US, UA, fetch

YEAR = 2026
OUT = f"xavier/site/money-map-{YEAR}.json"
csv.field_size_limit(10**8)
SINCE = date(YEAR - 1, 12, 1)  # first sale on or after this, so late paperwork for older rounds isn't counted
# Big filings checked by hand on 26 Dec 2026: not new cash, or not something we could confirm.
SKIP = {
    2098430,  # Madison Air: filed the same week as its public offering, far above any cash it reported
    2134523, 1909188,  # Multi-Color and Labels Buyer: shares handed out in the Chapter 11 restructuring
    1790169,  # ZeroStack: same month as a share swap, two buyers, cash not confirmed
    2011617,  # Sierra International Network: one or two buyers a filing, nothing independent found
    2114584,  # a bank's share sale filed under "Other"
}
# Filers' own words for paper swaps rather than cash
OLDER = re.compile(r"\bconver(?:sion|ted)\b", re.I)
SWAP = re.compile(r"no cash|in exchange for|share exchange|reorgani[sz]ation|chapter 11|contribution of|consideration (?:for|in) (?:the )?(?:merger|acquisition)|purchase of .{0,30}subsidiar", re.I)
OTHER = re.compile(r"\b(INSURANCE|EB-?5|AUTOMALL|SPONSOR|SURGERY CENTERS?|STREET|APARTMENTS?|TRANSCO)\b")


def get(url, tries=3):
    for i in range(tries):
        try:
            return urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=120).read()
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None
            time.sleep(3 * (i + 1))
        except OSError:
            time.sleep(3 * (i + 1))
    return None


def num(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return 0.0


def day(v):
    """The SEC data sets write 12-AUG-2026, the filings 2026-08-12."""
    for f in ("%Y-%m-%d", "%d-%b-%Y"):
        try:
            return datetime.strptime(str(v).strip()[:11], f).date()
        except ValueError:
            pass
    return None


def yes(v):
    return str(v).strip().lower() in ("true", "1", "y", "yes")


def from_dataset(q):
    b = None
    for folder in ("datastandardsinnovation", "structureddata"):  # the SEC moved the files in 2026
        b = b or get(f"https://www.sec.gov/files/{folder}/data/form-d-data-sets/{YEAR}q{q}_d.zip")
    if not b:
        return None
    z = zipfile.ZipFile(io.BytesIO(b))
    def table(name):
        n = next(x for x in z.namelist() if x.upper().endswith(name + ".TSV"))
        return csv.DictReader(io.TextIOWrapper(z.open(n), "utf-8", "replace"), delimiter="\t", quoting=csv.QUOTE_NONE)
    subs = {r["ACCESSIONNUMBER"]: r for r in table("FORMDSUBMISSION") if r["SUBMISSIONTYPE"] == "D"}
    off = {r["ACCESSIONNUMBER"]: r for r in table("OFFERING")}
    out = []
    for r in table("ISSUERS"):
        a = r["ACCESSIONNUMBER"]
        if a not in subs or a not in off or not yes(r["IS_PRIMARYISSUER_FLAG"]):
            continue
        o = off[a]
        out.append(dict(cik=int(r["CIK"]), name=r["ENTITYNAME"], city=r["CITY"], state=r["STATEORCOUNTRY"],
                        industry=o["INDUSTRYGROUPTYPE"], pooled=yes(o.get("ISPOOLEDINVESTMENTFUNDTYPE")),
                        merger=yes(o.get("ISBUSINESSCOMBINATIONTRANS")), sold=num(o["TOTALAMOUNTSOLD"]),
                        sale=day(o.get("SALE_DATE")), swap=bool(SWAP.search(" ".join(v for v in o.values() if isinstance(v, str)))), acc=a))
    return out


def read_filing(job):
    name, cik, acc = job
    start = time.time()
    b = get(f"https://www.sec.gov/Archives/edgar/data/{cik}/{acc.replace('-', '')}/primary_doc.xml")
    time.sleep(max(0, 0.6 - (time.time() - start)))  # 4 readers, so under 7 requests a second (SEC allows 10)
    if not b:
        return None
    x = b.decode("utf-8", "replace")
    g = lambda t, s=x: (re.search(f"<{t}>(.*?)</{t}>", s, re.S) or [None, ""])[1].strip()
    p = g("primaryIssuer")
    return dict(cik=int(g("cik", p) or cik), name=html.unescape(g("entityName", p)), city=html.unescape(g("city", p)),
                state=g("stateOrCountry", p), phone=html.unescape(g("issuerPhoneNumber", p)), industry=html.unescape(g("industryGroupType")),
                pooled="isPooledInvestmentFundType>true" in x, merger=g("isBusinessCombinationTransaction") == "true",
                sold=num(g("totalAmountSold")), sale=day(g("value", g("dateOfFirstSale"))), swap=bool(SWAP.search(html.unescape(x))), acc=acc,
                # the filing itself says some of the amount is earlier notes or SAFEs turned into shares, so not all of it is new cash
                older=bool(OLDER.search(html.unescape(" ".join(re.findall(r"<clarificationOfResponse>(.*?)</clarificationOfResponse>", x, re.S))))))


def from_filings(q):
    jobs = {}
    for ln in fetch(YEAR, q).splitlines():
        m = LINE.match(ln) if ln.startswith("D ") else None
        if m and not FUNDY.search(m[2].upper()):
            acc = m[5].rsplit("/", 1)[-1].replace(".txt", "")
            jobs.setdefault(acc, (m[2], m[3], acc))
    print(f"Q{q}: reading {len(jobs)} filings", flush=True)
    with ThreadPoolExecutor(4) as ex:
        got = list(ex.map(read_filing, jobs.values()))
    print(f"Q{q}: {got.count(None)} not read", flush=True)
    return [r for r in got if r]


def report(ranked, kept):
    """The year in numbers for site/2026-report.html: how the money split across all the companies, not just the giants."""
    tot = [c["total"] for c in ranked]
    n, money = len(tot), sum(tot)
    def cuts(v):  # the 0th to 100th percentile, for the "how do you compare" box
        v = sorted(v)
        return [round(v[min(len(v) - 1, i * len(v) // 100)]) for i in range(101)]
    def group(key, least):
        g = defaultdict(list)
        for c in ranked:
            g[key(c)].append(c["total"])
        return sorted(({"name": k, "companies": len(v), "total": sum(v), "median": median(v), "cuts": cuts(v)} for k, v in g.items() if len(v) >= least),
                      key=lambda x: -x["companies"])
    steps = [(0, 1e6), (1e6, 5e6), (5e6, 25e6), (25e6, 1e8), (1e8, 1e15)]
    months = defaultdict(lambda: [0, 0])
    for r in kept:
        if r["sale"] and r["sale"].year == YEAR:
            months[r["sale"].month][0] += 1; months[r["sale"].month][1] += r["sold"]
    json.dump(dict(asOf=str(date.today()), year=YEAR, companies=n, total=money, median=median(tot), mean=money / n, cuts=cuts(tot),
                   top10=sum(tot[:10]), top1pct=sum(tot[:n // 100]), top1pctCompanies=n // 100,
                   twice=sum(c["filings"] > 1 for c in ranked),
                   sizes=[dict(low=a, high=b, companies=sum(a <= t < b for t in tot), total=sum(t for t in tot if a <= t < b)) for a, b in steps],
                   industries=group(lambda c: c["industry"], 40), states=group(lambda c: c["state"], 40),
                   cities=group(lambda c: f"{c['city'].strip().title()}, {c['state']}", 25)[:25],
                   months=[dict(month=m, sales=v[0], total=v[1]) for m, v in sorted(months.items())]),
              open(f"xavier/site/report-{YEAR}.json", "w"))


def main():
    rows, basis = [], {}
    for q in range(1, (date.today().month + 2) // 3 + 1 if date.today().year == YEAR else 5):
        r = from_dataset(q)
        basis[f"Q{q}"] = "SEC data set" if r is not None else "single filings"
        r = r if r is not None else from_filings(q)
        print(f"Q{q}: {len(r)} filings, {basis[f'Q{q}']}", flush=True)
        rows += r
    co, dup, kept = {}, set(), []
    for r in rows:
        if (r["state"] not in US or r["pooled"] or r["merger"] or r["sold"] <= 0 or r["industry"] in NON_OP
                or not r["industry"] or r["cik"] in SKIP or r["swap"] or "nsurance" in r["industry"]
                or FUNDY.search(r["name"].upper()) or OTHER.search(r["name"].upper()) or (r["sale"] and r["sale"] < SINCE)):
            continue
        k = (r["cik"], r["sold"], r["sale"])
        if k in dup:  # the same sale filed twice
            continue
        dup.add(k)
        kept.append(r)
        c = co.setdefault(r["cik"], dict(company=r["name"], city=r["city"].title() if r["city"].isupper() else r["city"],
                                         state=r["state"], industry=re.sub(r"^Other (?=\S)", "", r["industry"]),
                                         total=0, filings=0, biggest=0, cik=r["cik"]))
        c["total"] += r["sold"]; c["filings"] += 1; c["biggest"] = max(c["biggest"], r["sold"])
    # Five or more LLCs in one town whose names start with the same word are one sponsor's deal vehicles, not companies
    fam = defaultdict(list)
    for c in co.values():
        w = re.split(r"\W+", c["company"].upper())[0]
        if "LLC" in c["company"].upper().replace(".", "") and len(w) > 2 and w != "THE":
            fam[w, c["city"].upper()].append(c["cik"])
    for k, v in fam.items():
        if len(v) >= 5:
            print("deal vehicles left out:", *k, len(v), [co[x]["company"] for x in v[:4]], flush=True)
            for x in v:
                del co[x]
    kept = [r for r in kept if r["cik"] in co]
    ranked, seen = [], set()
    for c in sorted(co.values(), key=lambda c: -c["total"]):
        k = (c["state"], c["total"], re.split(r"\W+", c["company"].upper())[0])
        if k not in seen:  # sister companies that each filed the same deal count once
            seen.add(k)
            ranked.append(c)
    by = defaultdict(list)
    for c in ranked:
        by[c["state"]].append(c)
    states = {s: dict(companies=len(v), total=sum(c["total"] for c in v), top=v[:5], more=v[5:10]) for s, v in by.items()}
    json.dump(dict(asOf=str(date.today()), year=YEAR, basis=basis, companies=len(ranked),
                   total=sum(c["total"] for c in ranked), top=ranked[:50], states=states), open(OUT, "w"), indent=1)
    report(ranked, kept)
    print(len(ranked), "companies;", sum(r["sale"] is None and r["sold"] > 0 for r in rows), "of", len(rows), "filings with money but no sale date")
    for i, c in enumerate(ranked[:60], 1):
        print(i, c["company"], c["state"], f"${c['total']/1e6:,.0f}M", c["filings"], c["industry"])


if __name__ == "__main__":
    main()
