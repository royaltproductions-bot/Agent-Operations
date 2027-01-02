"""Free page data: what companies pay for a 401(k) audit, by plan size, state and audit firm.

Source: Form 5500 Schedule H, line for independent accountant audit fees (public Labor Department filings).
The line only holds fees paid out of the plan's own money; a company that pays the auditor itself leaves it empty.
Writes xavier/site/audit-fees.json for 401k-audit-cost.html. Never stores plan or company names.
"""
import json, re, sys
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from statistics import median, quantiles

sys.path[:0] = ["xavier/ops", "xavier/forecasts"]
from audit_backtest import rows, num
from auditor_rankings import firm_ids, PLACE

YEAR, FIRM_MIN, STATE_MIN = 2025, 10, 40
OUT = "xavier/site/audit-fees.json"
BANDS = [(1, 99), (100, 149), (150, 249), (250, 499), (500, 999), (1000, 4999), (5000, 10**9)]
LOW = 1000  # below this the entry is more likely a part payment or a typing slip than a year's audit


def plans(year):
    h = {}
    for r in rows("F_SCH_H", year):
        h[r["ACK_ID"]] = (re.sub(r"\D", "", r["ACCOUNTANT_FIRM_EIN"] or ""), (r["ACCOUNTANT_FIRM_NAME"] or "").strip(), num(r["IQPA_AUDIT_FEES_AMT"]))
    best = {}
    for r in rows("F_5500", year):
        k = (r["SPONS_DFE_EIN"], r["SPONS_DFE_PN"])
        # single-employer 401(k) plans only, latest filing for the year
        if "2J" in (r["TYPE_PENSION_BNFT_CODE"] or "") and r["TYPE_PLAN_ENTITY_CD"] == "2" and (k not in best or best[k][0] <= r["DATE_RECEIVED"]):
            best[k] = (r["DATE_RECEIVED"], r["ACK_ID"], r["SPONS_DFE_MAIL_US_STATE"], num(r["PARTCP_ACCOUNT_BAL_CNT"]))
    out = {k: (*h[a], st, n) for k, (_, a, st, n) in best.items() if h.get(a, ("", "", 0))[1]}
    fees = [v[2] for v in out.values()]
    print(year, "audited", len(out), "with a fee", sum(f > 0 for f in fees), "under", LOW, sum(0 < f < LOW for f in fees), "over 100k", sum(f > 10**5 for f in fees))
    return out


def spread(v):
    q = quantiles(v, n=4)
    return [len(v), round(q[0]), round(median(v)), round(q[2])]


def band(n):
    return next((i for i, (lo, hi) in enumerate(BANDS) if lo <= n <= hi), None)


def main():
    with ThreadPoolExecutor(3) as ex:
        now, before, older = ex.map(plans, (YEAR, YEAR - 1, YEAR - 2))
    paid = {k: v for k, v in now.items() if v[2] >= LOW}
    print("all", spread([v[2] for v in paid.values()]))
    by, st, stb = defaultdict(list), defaultdict(list), defaultdict(list)
    for v in paid.values():
        b = band(v[4])
        if b is not None:
            by[b].append(v[2]); stb[v[3], b].append(v[2])
        st[v[3]].append(v[2])
    sizes = [[*BANDS[b], *spread(by[b])] for b in sorted(by)]
    for s in sizes: print("size", s)
    trend = {}
    for name, old in (("one", before), ("two", older)):
        both = [(old[k][2], paid[k][2]) for k in paid if k in old and old[k][2] >= LOW]
        trend[name] = {"plans": len(both), "then": round(median(a for a, _ in both)), "now": round(median(b for _, b in both)),
                       "typicalChange": round(median(b / a - 1 for a, b in both), 4), "up": round(sum(b > a for a, b in both) / len(both), 4)}
    print("trend", trend)
    firm, label, _ = firm_ids({k: v[:3] for k, v in now.items()}, {k: v[:3] for k, v in before.items()})
    # a fee paid in the year belongs to a firm only if that firm was on the plan's report both years
    mine, size = defaultdict(list), defaultdict(list)
    for k, v in paid.items():
        b = band(v[4])
        if b is not None and k in before and firm(*v[:2]) == firm(*before[k][:2]):
            f = firm(*v[:2]); mine[f].append(v[2]); size[f].append(v[2] / median(by[b]) - 1)
    firms = sorted(([label[f], *spread(v), round(median(size[f]), 3)] for f, v in mine.items() if len(v) >= FIRM_MIN), key=lambda x: (-x[1], x[0]))
    print("firms", len(firms)); [print(f) for f in firms[:30]]
    print("cheapest", sorted(firms, key=lambda f: f[5])[:8]); print("dearest", sorted(firms, key=lambda f: -f[5])[:8])
    states = {s: {"all": spread(v), "sizes": [[b, *spread(stb[s, b])] for b in range(len(BANDS)) if len(stb[s, b]) >= 15]} for s, v in sorted(st.items()) if s in PLACE and len(v) >= STATE_MIN}
    print("states", {s: v["all"] for s, v in states.items()})
    json.dump({"year": YEAR, "audited": len(now), "paid": len(paid), "all": spread([v[2] for v in paid.values()]), "bands": BANDS, "sizes": sizes,
               "trend": trend, "firms": firms, "states": states, "places": {s: PLACE[s] for s in states}}, open(OUT, "w"), separators=(",", ":"))


if __name__ == "__main__":
    main()
