"""New money this week: US companies that told the SEC in the last 7 days they got private funding, with phone numbers.

Free page site/recently-funded-startups.html reads the result, site/fresh-money.json. Same filters as the Money Map.
A filing often comes a week or two after the money, so the page gives both dates. Needs SEC_CONTACT_EMAIL.
"""
import json, re, sys, urllib.error, urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import date, timedelta
sys.path[:0] = ["xavier/ops", "xavier/forecasts"]
from money_map import FUNDY, LINE, NON_OP, OTHER, SKIP, UA, US, get, read_filing

# One-off deal vehicles set up by a sponsor, not companies anyone can sell to
VEHICLE = re.compile(r"\b(ASSETCO|TOPCO|BLOCKER|ACQUISITION|ESCROW)\b|\b\d+,? (?:LLC|INC|LP)\b")
OUT = "xavier/site/fresh-money.json"
DAYS, LEAST = 7, 250_000


def phone(v):
    d = re.sub(r"\D", "", v or "")
    d = d[1:] if len(d) == 11 and d[0] == "1" else d
    return f"({d[:3]}) {d[3:6]}-{d[6:]}" if len(d) == 10 and len(set(d)) > 2 else ""


def main():
    today = date.today()
    since = today - timedelta(days=DAYS)
    jobs = {}
    for d in sorted({(x.year, (x.month + 2) // 3) for x in (since, today)}):
        b = get(f"https://www.sec.gov/Archives/edgar/full-index/{d[0]}/QTR{d[1]}/form.idx", tries=2)
        for ln in (b or b"").decode("latin-1").splitlines():
            m = LINE.match(ln) if ln.startswith("D ") else None
            if m and date.fromisoformat(m[4]) >= since and not FUNDY.search(m[2].upper()):
                acc = m[5].rsplit("/", 1)[-1].replace(".txt", "")
                jobs.setdefault(acc, ((m[2], m[3], acc), m[4]))
    print(len(jobs), "filings since", since, flush=True)
    with ThreadPoolExecutor(4) as ex:
        got = list(ex.map(lambda j: (read_filing(j[0]), j[1]), jobs.values()))
    unread = sum(r is None for r, _ in got)
    if not jobs or unread > len(jobs) * 0.1:
        raise SystemExit(f"stopped: {unread} of {len(jobs)} filings could not be read; the old list stays up")
    rows, seen = [], set()
    for r, filed in sorted((x for x in got if x[0]), key=lambda x: -x[0]["sold"]):
        up = r["name"].upper()
        k = (re.split(r"\W+", up)[0], r["state"], r["sold"])  # sister companies filing the same deal
        if (r["state"] not in US or r["pooled"] or r["merger"] or r["swap"] or r["sold"] < LEAST or not r["industry"]
                or r["industry"] in NON_OP or "nsurance" in r["industry"] or r["cik"] in SKIP or FUNDY.search(up) or OTHER.search(up) or VEHICLE.search(up)
                or k in seen or (r["sale"] and r["sale"] < today - timedelta(days=120))):
            continue
        seen.add(k)
        rows.append(dict(company=r["name"].title() if r["name"].isupper() and len(r["name"]) > 6 else r["name"],
                         city=r["city"].title(), state=r["state"], industry=re.sub(r"^Other (?=\S)", "", r["industry"]),
                         got=r["sold"], older=r["older"], sale=str(r["sale"] or ""), filed=filed, phone=phone(r["phone"]),
                         sec=f"https://www.sec.gov/Archives/edgar/data/{r['cik']}/{r['acc'].replace('-', '')}/xslFormDX01/primary_doc.xml"))
    if not rows:
        raise SystemExit("no companies passed; the old list stays up")
    json.dump(dict(asOf=str(today), since=str(min(r["filed"] for r in rows)), newest=max(r["filed"] for r in rows), companies=len(rows),
                   withPhone=sum(bool(r["phone"]) for r in rows), total=sum(r["got"] for r in rows), rows=rows), open(OUT, "w"), indent=1)
    print(len(rows), "companies,", sum(bool(r["phone"]) for r in rows), "with phone")
    for r in rows[:40]:
        print(f"${r['got']/1e6:,.2f}M", r["company"], r["state"], r["industry"], r["sale"], r["filed"])


if __name__ == "__main__":
    main()
