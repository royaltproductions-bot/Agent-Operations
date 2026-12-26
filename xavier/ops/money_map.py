"""Money Map 2026: the US companies that reported the most new money to the SEC this year, by state.

Source: Form D. Finished quarters come from the SEC's quarterly data sets; quarters without
one yet are read filing by filing. Counts money sold in new (original) filings only, because an
amendment restates an older offering. Funds, banks, real estate and mergers are left out.
Writes xavier/site/money-map-2026.json. Needs SEC_CONTACT_EMAIL.
"""
import csv, io, json, os, re, sys, time, urllib.error, urllib.request, zipfile
from collections import defaultdict
from datetime import date
sys.path.insert(0, "xavier/forecasts")
from backtest import FUNDY, LINE, NON_OP, US, UA, fetch

YEAR = 2026
OUT = f"xavier/site/money-map-{YEAR}.json"
csv.field_size_limit(10**8)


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


def yes(v):
    return str(v).strip().lower() in ("true", "1", "y", "yes")


def from_dataset(q):
    b = get(f"https://www.sec.gov/files/structureddata/data/form-d-data-sets/{YEAR}q{q}_d.zip")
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
                        sale=o.get("SALE_DATE") or "", acc=a))
    return out


def from_filings(q):
    out, seen = [], set()
    for ln in fetch(YEAR, q).splitlines():
        m = LINE.match(ln) if ln.startswith("D ") else None
        if not m:
            continue
        _, name, cik, _, fn = m.groups()
        acc = fn.rsplit("/", 1)[-1].replace(".txt", "")
        if acc in seen or FUNDY.search(name.upper()):
            continue
        seen.add(acc)
        b = get(f"https://www.sec.gov/Archives/edgar/data/{cik}/{acc.replace('-', '')}/primary_doc.xml")
        time.sleep(0.11)
        if not b:
            print("not read:", acc, file=sys.stderr)
            continue
        x = b.decode("utf-8", "replace")
        g = lambda t, s=x: (re.search(f"<{t}>(.*?)</{t}>", s, re.S) or [None, ""])[1].strip()
        p = g("primaryIssuer")
        out.append(dict(cik=int(g("cik", p) or cik), name=g("entityName", p).replace("&amp;", "&"), city=g("city", p),
                        state=g("stateOrCountry", p), industry=g("industryGroupType"),
                        pooled="isPooledInvestmentFundType>true" in x, merger=g("isBusinessCombinationTransaction") == "true",
                        sold=num(g("totalAmountSold")), sale=g("value", g("dateOfFirstSale")), acc=acc))
    return out


def main():
    rows, basis = [], {}
    for q in range(1, (date.today().month + 2) // 3 + 1 if date.today().year == YEAR else 5):
        r = from_dataset(q)
        basis[f"Q{q}"] = "SEC data set" if r is not None else "single filings"
        r = r if r is not None else from_filings(q)
        print(f"Q{q}: {len(r)} filings, {basis[f'Q{q}']}")
        rows += r
    co, dup = {}, set()
    for r in rows:
        if (r["state"] not in US or r["pooled"] or r["merger"] or r["sold"] <= 0 or r["industry"] in NON_OP
                or not r["industry"] or FUNDY.search(r["name"].upper())):
            continue
        k = (r["cik"], r["sold"], r["sale"])
        if k in dup:  # the same sale filed twice
            continue
        dup.add(k)
        c = co.setdefault(r["cik"], dict(company=r["name"], city=r["city"].title() if r["city"].isupper() else r["city"],
                                         state=r["state"], industry=re.sub(r"^Other (?=\S)", "", r["industry"]),
                                         total=0, filings=0, biggest=0, cik=r["cik"]))
        c["total"] += r["sold"]; c["filings"] += 1; c["biggest"] = max(c["biggest"], r["sold"])
    ranked = sorted(co.values(), key=lambda c: -c["total"])
    by = defaultdict(list)
    for c in ranked:
        by[c["state"]].append(c)
    states = {s: dict(companies=len(v), total=sum(c["total"] for c in v), top=v[:5]) for s, v in by.items()}
    json.dump(dict(asOf=str(date.today()), year=YEAR, basis=basis, companies=len(ranked),
                   total=sum(c["total"] for c in ranked), top=ranked[:50], states=states), open(OUT, "w"), indent=1)
    print(len(ranked), "companies")
    for i, c in enumerate(ranked[:60], 1):
        print(i, c["company"], c["state"], f"${c['total']/1e6:,.0f}M", c["filings"], c["industry"])


main()
