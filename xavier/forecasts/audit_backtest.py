"""Research: do small 401(k) plans that end a year over the audit line really file as audited plans next year?

Source: DOL Form 5500 FOIA datasets (public). Prints counts only, never plan names.
"""
import csv, io, urllib.request, zipfile
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from statistics import quantiles

BASE = "https://www.askebsa.dol.gov/FOIA%20Files/{y}/Latest/{f}_{y}_Latest.zip"
csv.field_size_limit(10**8)


def rows(form, year):
    r = urllib.request.Request(BASE.format(y=year, f=form), headers={"User-Agent": "Mozilla/5.0 (public data research)"})
    with urllib.request.urlopen(r, timeout=600) as resp:
        z = zipfile.ZipFile(io.BytesIO(resp.read()))
    name = next(n for n in z.namelist() if n.lower().endswith(".csv"))
    yield from csv.DictReader(io.TextIOWrapper(z.open(name), encoding="latin-1"))


def num(v):
    try:
        return int(float(v or 0))
    except ValueError:
        return 0


def small_plans(year):
    """Latest small-plan (5500-SF) filing per plan: {(EIN, plan no.): facts}. Pension plans only."""
    out = {}
    for r in rows("F_5500_SF", year):
        if not (r["SF_TYPE_PENSION_BNFT_CODE"] or "").strip():
            continue
        k = (r["SF_SPONS_EIN"], r["SF_PLAN_NUM"])
        if k in out and out[k]["received"] > r["DATE_RECEIVED"]:
            continue
        out[k] = {"received": r["DATE_RECEIVED"], "eoy": num(r["SF_PARTCP_ACCOUNT_BAL_CNT"]),
                  "boy": num(r["SF_PARTCP_ACCOUNT_BAL_CNT_BOY"]), "assets": num(r["SF_NET_ASSETS_EOY_AMT"]),
                  "ending": r["SF_FINAL_FILING_IND"] == "1" or r["SF_RES_TERM_PLAN_ADPT_IND"] == "1",
                  "k401": "2J" in r["SF_TYPE_PENSION_BNFT_CODE"], "phone": bool(r["SF_SPONS_PHONE_NUM"]),
                  "entity": r["SF_PLAN_ENTITY_CD"], "taxprd": r["SF_TAX_PRD"]}
    return out


def audited_plans(year):
    """Plans that filed the full form, and the audit firm and audit fee on their Schedule H."""
    h = {r["ACK_ID"]: (bool((r["ACCOUNTANT_FIRM_NAME"] or "").strip()), num(r["IQPA_AUDIT_FEES_AMT"])) for r in rows("F_SCH_H", year)}
    return {(r["SPONS_DFE_EIN"], r["SPONS_DFE_PN"]): h.get(r["ACK_ID"], (False, 0)) for r in rows("F_5500", year)}


def backtest():
    with ThreadPoolExecutor(3) as ex:
        a, b, c = ex.submit(small_plans, 2024), ex.submit(small_plans, 2025), ex.submit(audited_plans, 2025)
        before, after, full = a.result(), b.result(), c.result()
    print("small plans 2024:", len(before), " 2025:", len(after), " full-form 2025:", len(full))
    fees = []
    print("year-end 2024 savers | plans | audited 2025 | full form, no auditor | small form again | not on file")
    for lo, hi in [(1, 79), (80, 99), (100, 109), (110, 119), (120, 129), (130, 149), (150, 199), (200, 10**7)]:
        t = Counter()
        for k, p in before.items():
            if p["ending"] or not p["k401"] or not lo <= p["eoy"] <= hi:
                continue
            f = full.get(k)
            t["n"] += 1
            t["audited" if f and f[0] else "full" if f else "small" if k in after else "none"] += 1
            if f and f[0] and lo >= 120 and f[1] > 0:
                fees.append(f[1])
        n = t["n"] or 1
        print(f"{lo}-{hi} | {t['n']} | {t['audited']/n:.1%} | {t['full']/n:.1%} | {t['small']/n:.1%} | {t['none']/n:.1%}")
    # the exact rule the paid list uses: single employer, calendar year, crossed from at most 120 to more than 120
    t = Counter()
    for k, p in before.items():
        if p["k401"] and not p["ending"] and p["entity"] == "1" and p["taxprd"][:7] == "2024-12" and p["boy"] <= 120 < p["eoy"]:
            f = full.get(k)
            t["audited" if f and f[0] else "full" if f else "small" if k in after else "none"] += 1
    print("PAID LIST RULE one year earlier:", sum(t.values()), dict(t), f"audited {t['audited'] / (sum(t.values()) or 1):.1%}")
    if fees:
        q = quantiles(fees, n=4)
        print("audit fee on first audited filing (when paid by the plan): n", len(fees), "quartiles", q)
    live = [p for p in after.values() if p["k401"] and not p["ending"] and p["eoy"] >= 120]
    print("live list, year-end 2025 savers >= 120:", len(live), "with phone", sum(p["phone"] for p in live),
          "| start-of-2025 already >= 120:", sum(p["boy"] >= 120 for p in live), "| entity", Counter(p["entity"] for p in live),
          "| year ends", Counter(p["taxprd"][:7] for p in live).most_common(4))
    print("latest filing received", max(p["received"] for p in after.values()))


if __name__ == "__main__":
    backtest()
