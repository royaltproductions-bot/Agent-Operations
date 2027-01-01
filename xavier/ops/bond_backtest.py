"""Research: how many small 401(k) plans say on their own filing that no fidelity bond covers the plan, and do they buy one later?

Source: DOL Form 5500-SF FOIA datasets (public). Prints counts only, never company names.
"""
import os, sys
from collections import Counter
from concurrent.futures import ThreadPoolExecutor

sys.path[:0] = ["xavier/ops", "xavier/forecasts"]
from audit_backtest import num, rows


def plans(year):
    out, cols = {}, None
    for r in rows("F_5500_SF", year):
        if cols is None:
            cols = [c for c in r if "BOND" in c or "PARTCP" in c or "FDLTY" in c]
            print(year, "columns:", cols)
        k = (r["SF_SPONS_EIN"], r["SF_PLAN_NUM"])
        if "2J" not in (r["SF_TYPE_PENSION_BNFT_CODE"] or "") or (k in out and out[k]["rec"] > r["DATE_RECEIVED"]):
            continue
        ind = next((c for c in r if "BOND" in c and c.endswith("IND")), None)
        amt = next((c for c in r if "BOND" in c and c.endswith("AMT")), None)
        out[k] = {"rec": r["DATE_RECEIVED"], "bond": (r[ind] or "").strip() if ind else "?", "amt": num(r[amt]) if amt else 0,
                  "people": num(r["SF_PARTCP_ACCOUNT_BAL_CNT"]), "assets": num(r["SF_NET_ASSETS_EOY_AMT"]),
                  "ok": r["SF_FINAL_FILING_IND"] != "1" and r["SF_RES_TERM_PLAN_ADPT_IND"] != "1" and r["SF_PLAN_ENTITY_CD"] == "1",
                  "phone": bool(r["SF_SPONS_PHONE_NUM"]), "state": r["SF_SPONS_US_STATE"]}
    return out


if __name__ == "__main__":
    with ThreadPoolExecutor(2) as ex:
        a, b = ex.map(plans, (2024, 2025))
    for y, d in ((2024, a), (2025, b)):
        print(y, "plans", len(d), "bond answer", Counter(p["bond"] for p in d.values()).most_common(5))
    print("people | 2025 plans | no bond | share | with phone | assets over $250k")
    for lo, hi in [(1, 4), (5, 9), (10, 24), (25, 49), (50, 99), (100, 10**7)]:
        g = [p for p in b.values() if p["ok"] and lo <= p["people"] <= hi]
        n = [p for p in g if p["bond"] == "2"]
        print(f"{lo}-{hi} | {len(g)} | {len(n)} | {len(n)/(len(g) or 1):.1%} | {sum(p['phone'] for p in n)} | {sum(p['assets'] > 250000 for p in n)}")
    print("people | no bond in 2024 | on file 2025 | bond now | still none")
    for lo, hi in [(5, 9), (10, 24), (25, 49), (50, 99), (100, 10**7)]:
        g = [b.get(k) for k, p in a.items() if p["ok"] and p["bond"] == "2" and lo <= p["people"] <= hi]
        f = [p for p in g if p]
        t = Counter(p["bond"] for p in f)
        print(f"{lo}-{hi} | {len(g)} | {len(f)} | {t['1']/(len(f) or 1):.1%} | {t['2']/(len(f) or 1):.1%}")
    g = [p for p in b.values() if p["ok"] and p["bond"] == "2" and p["people"] >= 10]
    print("no bond, 10+ people:", len(g), Counter(p["state"] for p in g).most_common(12))
