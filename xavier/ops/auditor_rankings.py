"""Free page data: which accounting firms audit the most 401(k) plans, by state.

Source: Labor Department Form 5500 filings (public). Counts each plan once, using its latest
filing for the year. Writes xavier/site/auditors-2025.json for auditors.html.
"""
import json, os, re, sys
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor

sys.path[:0] = ["xavier/ops", "xavier/forecasts"]
from audit_backtest import rows

YEAR, TOP, FIRM_MIN, STATE_MIN = 2025, 25, 5, 100
OUT = "xavier/site/auditors-2025.json"
SUFFIX = r"\b(LLP|LLC|PLLC|PLLP|LLLP|PC|PA|PSC|PLC|LTD|INC|CO|COMPANY|CORP|CORPORATION|CPAS?|APC|SC|LP|APAC|AC|CHARTERED|THE|AND|CERTIFIED|PUBLIC|ACCOUNTANTS?|ACCOUNTANCY|PROFESSIONAL|US|USA)\b"
KEEP = {"LLP", "LLC", "PLLC", "PLLP", "LLLP", "PC", "PA", "PSC", "PLC", "CPA", "SC", "LP", "APC", "II", "III", "US", "USA", "BDO", "UHY", "CBIZ", "KMCO", "LTD"}
ALIAS = {"BONADIOGROUP": "BONADIO"}  # same firm, two names
STYLED = {"Cpas": "CPAs", "Cpa's": "CPAs", "Cliftonlarsonallen": "CliftonLarsonAllen", "Withumsmith+brown": "WithumSmith+Brown", "Cohnreznick": "CohnReznick", "Eisneramper": "EisnerAmper",
          "Pricekubecka": "PriceKubecka", "Pricewaterhousecoopers": "PricewaterhouseCoopers", "Rubinbrown": "RubinBrown", "Hogantaylor": "HoganTaylor", "Greerwalker": "GreerWalker", "Ltd": "Ltd.", "LTD": "Ltd."}
PLACE = {"AL": "Alabama", "AK": "Alaska", "AZ": "Arizona", "AR": "Arkansas", "CA": "California", "CO": "Colorado", "CT": "Connecticut", "DE": "Delaware",
         "DC": "Washington, DC", "FL": "Florida", "GA": "Georgia", "HI": "Hawaii", "ID": "Idaho", "IL": "Illinois", "IN": "Indiana", "IA": "Iowa",
         "KS": "Kansas", "KY": "Kentucky", "LA": "Louisiana", "ME": "Maine", "MD": "Maryland", "MA": "Massachusetts", "MI": "Michigan", "MN": "Minnesota",
         "MS": "Mississippi", "MO": "Missouri", "MT": "Montana", "NE": "Nebraska", "NV": "Nevada", "NH": "New Hampshire", "NJ": "New Jersey", "NM": "New Mexico",
         "NY": "New York", "NC": "North Carolina", "ND": "North Dakota", "OH": "Ohio", "OK": "Oklahoma", "OR": "Oregon", "PA": "Pennsylvania", "RI": "Rhode Island",
         "SC": "South Carolina", "SD": "South Dakota", "TN": "Tennessee", "TX": "Texas", "UT": "Utah", "VT": "Vermont", "VA": "Virginia", "WA": "Washington",
         "WV": "West Virginia", "WI": "Wisconsin", "WY": "Wyoming", "PR": "Puerto Rico"}
SITE = "https://ari-operations-xavier-who-gets-funded-next.static.hf.space/"


def key(name):
    """One spelling per firm: no punctuation, no legal endings."""
    s = re.sub(r"\b(\w)\.(?=\w\b)", r"\1", name.upper().replace("&", " AND "))
    s = re.sub(r"[^A-Z0-9 ]", " ", re.sub(r"(?<=\w)\.(?=\w)|['’]", "", s))
    short = re.sub(SUFFIX, " ", s).split()
    k = "".join(short or s.split())
    return ALIAS.get(k, k)


def show(name):
    """Filings are typed in capitals; make firm names readable."""
    s = re.sub(r",(?=\S)", ", ", " ".join(name.split())).rstrip(" ,")
    if s.isupper() or s.islower():
        words = []
        for w in s.upper().split():
            bare = re.sub(r"\W", "", w)
            words.append(w if bare in KEEP or not re.search("[AEIOUY]", w) or re.fullmatch(r"(\w\.)+\w?\W*", w)
                         else "and" if w == "AND" else re.sub(r"[A-Z]+", lambda m: m[0].capitalize(), w).replace("'S", "'s"))
            words[-1] = re.sub(r"^Mc([a-z])", lambda m: "Mc" + m[1].upper(), words[-1])
        s = " ".join(words)
    s = re.sub(r"[\w+']+", lambda m: STYLED.get(m[0], STYLED.get(m[0].capitalize(), m[0]) if "+" in m[0] else m[0]), s)
    return re.sub(r"\b(\w\.\w)$", r"\1.", re.sub(r"(?<!\.\w)(?<!Ltd)\.$", "", s)).replace("..", ".")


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
    had = Counter(P[k] for k in both)
    flow = Counter((P[k], F[k]) for k in both if P[k] != F[k])
    # a firm whose clients mostly turn up together at one other firm merged or changed its name; those clients did not switch
    merged = {(a, b) for (a, b), n in flow.items() if n >= 3 and n >= had[a] * .3}
    moved = [k for k in both if P[k] != F[k] and (P[k], F[k]) not in merged]
    won = Counter(F[k] for k in moved)
    print("audited plans", len(F), "firms", len(total), "| on file both years", len(both), "| merged or renamed", len(merged), "| switched firm", len(moved), f"{len(moved)/len(both):.1%}")
    print("size bands", {b: sum(n >= b for n in total.values()) for b in (1, 3, 5, 25, 100)})
    for f, n in total.most_common(40):
        print(n, "won", won[f], label[f])
    print("most new clients", [(label[f], n, total[f]) for f, n in won.most_common(15)])
    print("top moves", Counter((label[P[k]], label[F[k]]) for k in moved).most_common(15))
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
               "list": [[label[f], total[f], ranks[total[f]], won[f], [[s, by[s][f], 1 + sum(n > by[s][f] for n in by[s].values())] for s in sorted((s for s in by if s and by[s][f]), key=lambda s: -by[s][f])[:3]]] for f in order],
               "states": dict(sorted(states.items()))}, open(OUT, "w"), separators=(",", ":"))
    pages(json.load(open(OUT)))


def pages(d, folder="xavier/401k-auditors"):
    """Search-friendly page per state, plus an index with the national top 50."""
    os.makedirs(folder, exist_ok=True)
    cell = lambda v: str(v).replace("|", "/")
    nm = lambda i: cell(d["list"][i][0])
    foot = f"""## How we count

Each 401(k) plan counts once, by the audit firm named on its latest {d["year"]} report to the Labor Department and the state of the company that runs it. Different spellings of a firm's name are joined, and firms that merged may still show under the name on the filing. A bigger count means more plans, not better work.

Built from public Labor Department filings by XAVIER · ARI Operations, an AI data lab. Not affiliated with the Labor Department, and not accounting advice.
"""
    made = {}
    for s, v in d["states"].items():
        if s not in PLACE:
            continue
        made[s] = PLACE[s].lower().replace(",", "").replace(" ", "-") + ".md"
        table = "".join(f"| {1 + sum(m > n for _, m in v['top'])} | {nm(i)} | {n} | {n / v['plans']:.1%} |\n" for i, n in v["top"])
        open(f"{folder}/{made[s]}", "w").write(f"""# Top 401(k) auditors in {PLACE[s]} ({d["year"]} plan year)

{v["firms"]} accounting firms audited {v["plans"]:,} 401(k) plans for {PLACE[s]} companies. These are the {len(v["top"])} with the most.

**[Look up any firm's rank free]({SITE}auditors.html?state={s})** · **[See which {PLACE[s]} companies need their first 401(k) audit next]({SITE}audit.html?state={s})**

| Rank | Accounting firm | {PLACE[s]} 401(k) plans audited | Share |
| --- | --- | --- | --- |
{table}
{foot}
[All states](README.md)
""")
    top = "".join(f"| {f[2]} | {cell(f[0])} | {f[1]:,} |\n" for f in d["list"][:50])
    states = "".join(f"| [{PLACE[s]}]({made[s]}) | {d['states'][s]['plans']:,} | {nm(d['states'][s]['top'][0][0])} |\n" for s in sorted(made, key=lambda s: PLACE[s]))
    open(f"{folder}/README.md", "w").write(f"""# Who audits the most 401(k) plans? {d["year"]} rankings by state

{d["firms"]:,} accounting firms audited {d["plans"]:,} US 401(k) plans. Find the biggest in each state, or [look up any firm free]({SITE}auditors.html).

## By state

| State | Plans audited | Firm with the most |
| --- | --- | --- |
{states}
## Top 50 in the US

| Rank | Accounting firm | 401(k) plans audited |
| --- | --- | --- |
{top}
{foot}
Accounting firm looking for new audit clients? [See the companies that need their first 401(k) audit]({SITE}audit.html).
""")
    print("state pages:", len(made))


if __name__ == "__main__":
    main()
