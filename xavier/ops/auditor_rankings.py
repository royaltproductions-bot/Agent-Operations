"""Free page data: which accounting firms audit the most 401(k) plans, by state.

Source: Labor Department Form 5500 filings (public). Counts each plan once, using its latest
filing for the year. Writes xavier/site/auditors-2025.json for auditors.html.
"""
import json, re, sys
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor

sys.path[:0] = ["xavier/ops", "xavier/forecasts"]
from audit_backtest import num, rows

YEAR, TOP, FIRM_MIN, STATE_MIN = 2025, 25, 5, 100
OUT = "xavier/site/auditors-2025.json"
SUFFIX = r"\b(LLP|LLC|PLLC|PLLP|LLLP|PC|PA|PSC|PLC|LTD|INC|CO|COMPANY|CORP|CORPORATION|CPAS?|APC|SC|LP|APAC|AC|CHARTERED|THE|AND|CERTIFIED|PUBLIC|ACCOUNTANTS?|ACCOUNTANCY|PROFESSIONAL)\b"
KEEP = {"LLP", "LLC", "PLLC", "PLLP", "LLLP", "PC", "PA", "PSC", "PLC", "CPA", "SC", "LP", "APC", "II", "III"}


def key(name):
    """One spelling per firm: no punctuation, no legal endings."""
    s = re.sub(r"\b(\w)\.(?=\w\b)", r"\1", name.upper().replace("&", " AND "))
    s = re.sub(r"[^A-Z0-9 ]", " ", re.sub(r"(?<=\w)\.(?=\w)|['’]", "", s))
    short = re.sub(SUFFIX, " ", s).split()
    return "".join(short or s.split())


def show(name):
    s = " ".join(name.split()).rstrip(" ,.")
    if not (s.isupper() or s.islower()):
        return s
    return " ".join(w if re.sub(r"\W", "", w) in KEEP or not re.search("[AEIOUY]", w) or re.fullmatch(r"(\w\.)+\w?\W*", w)
                    else "and" if w == "AND" else re.sub(r"[A-Z]+", lambda m: m[0].capitalize(), w) for w in s.upper().split())


def audits(year):
    """{plan: (firm EIN, firm name as filed, state)} for 401(k) plans whose latest filing names an auditor."""
    h = {r["ACK_ID"]: (re.sub(r"\D", "", r["ACCOUNTANT_FIRM_EIN"] or ""), (r["ACCOUNTANT_FIRM_NAME"] or "").strip()) for r in rows("F_SCH_H", year)}
    best = {}
    for r in rows("F_5500", year):
        k = (r["SPONS_DFE_EIN"], r["SPONS_DFE_PN"])
        if "2J" in (r["TYPE_PENSION_BNFT_CODE"] or "") and (k not in best or best[k][0] <= r["DATE_RECEIVED"]):
            best[k] = (r["DATE_RECEIVED"], r["ACK_ID"], r["SPONS_DFE_MAIL_US_STATE"])
    print(year, "401(k) plans on the full form:", len(best), "latest received", max(b[0] for b in best.values()))
    return {k: (*h[a], st) for k, (_, a, st) in best.items() if h.get(a, ("", ""))[1]}


def firm_ids(*years):
    """Join spellings: same tax number or same cleaned-up name means same firm. Returns a function and display names."""
    parent = {}
    def find(x):
        parent.setdefault(x, x)
        while parent[x] != x:
            parent[x] = parent[parent[x]]; x = parent[x]
        return x
    pairs = Counter((e, key(n)) for y in years for e, n, _ in y.values())
    main = {}
    for (e, k), n in pairs.most_common():
        if len(e) == 9 and len(set(e)) > 2:
            main.setdefault(e, k)   # the usual name filed with this tax number
    # a mistyped tax number must not glue two firms together: link only a number to its usual name
    for e, k in main.items():
        find("n" + k); parent[find("e" + e)] = find("n" + k)
    def firm(e, n):
        k = "n" + key(n)
        # a name seen as some number's usual name wins; odd spellings follow the number
        return find(k) if k in parent else find("e" + e) if "e" + e in parent else find(k)
    names = defaultdict(Counter)
    for y in years:
        for e, n, _ in y.values():
            names[firm(e, n)][show(n)] += 1
    return firm, {f: c.most_common(1)[0][0] for f, c in names.items()}, names


def main():
    with ThreadPoolExecutor(2) as ex:
        now, before = ex.map(audits, (YEAR, YEAR - 1))
    firm, label, names = firm_ids(now, before)
    F = {k: firm(e, n) for k, (e, n, _) in now.items()}
    P = {k: firm(e, n) for k, (e, n, _) in before.items()}
    total = Counter(F.values())
    both = [k for k in F if k in P]
    moved = [k for k in both if F[k] != P[k]]
    won = Counter(F[k] for k in moved)
    print("audited plans", len(F), "firms", len(total), "| on file both years", len(both), "changed firm", len(moved), f"{len(moved)/len(both):.1%}")
    print("size bands", {b: sum(n >= b for n in total.values()) for b in (1, 3, 5, 25, 100)})
    for f, n in total.most_common(60):
        print(n, "won", won[f], label[f], "|", names[f].most_common(5))
    print("top moves", Counter((label[P[k]], label[F[k]]) for k in moved).most_common(40))
    by = defaultdict(Counter)
    for k, f in F.items():
        by[now[k][2]][f] += 1
    keep = {f for f, n in total.items() if n >= FIRM_MIN}
    for s in by:
        keep |= {f for f, _ in by[s].most_common(TOP)} if sum(by[s].values()) >= STATE_MIN else set()
    order = sorted(keep, key=lambda f: (-total[f], label[f]))
    idx = {f: i for i, f in enumerate(order)}
    states = {s: {"plans": sum(c.values()), "firms": len(c), "top": [[idx[f], n] for f, n in sorted(c.items(), key=lambda x: (-x[1], -total[x[0]]))[:TOP]]}
              for s, c in by.items() if s and sum(c.values()) >= STATE_MIN}
    ranks = {n: 1 + sum(m > n for m in total.values()) for n in set(total.values())}
    json.dump({"year": YEAR, "plans": len(F), "firms": len(total), "changed": round(len(moved) / len(both), 4), "changedOf": len(both),
               "list": [[label[f], total[f], ranks[total[f]], won[f], [[s, by[s][f]] for s in sorted((s for s in by if s and by[s][f]), key=lambda s: -by[s][f])[:3]]] for f in order],
               "states": dict(sorted(states.items()))}, open(OUT, "w"), separators=(",", ":"))
    for s in ("TX", "CA", "NY"):
        print(s, states[s]["plans"], [(label[order[i]], n) for i, n in states[s]["top"][:10]])


if __name__ == "__main__":
    main()
