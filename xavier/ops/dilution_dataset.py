"""Writes the free stock dilution dataset (xavier/site/dataset-dilution/) from numbers already public on our pages.
Run from the repo root after a share count rerun or a Monday dilution rebuild, fix the counts in the README,
then upload the three files on the dataset's Hugging Face upload page."""
import csv, json, os, re
D = "xavier/site/dataset-dilution/"
S = json.load(open("xavier/site/share-counts-2026.json"))
F = json.load(open("xavier/site/dilution.json"))
TOP = {t["ticker"]: t for t in S["top"]}
FUND = re.compile(r"\b(ETF|ETFs|CurrencyShares|Grayscale|GraniteShares|iShares|Bitwise|ProShares|SPDR|Trust ETF|Bitcoin Trust|Gold Trust|Silver Trust|Fund)\b", re.I)


def write(name, fields, rows):
    with open(D + name, "w", newline="") as h:
        w = csv.writer(h, lineterminator="\n"); w.writerow(fields); w.writerows(rows)
    print(name, len(rows), "rows")


companies = {}
for t, v in S["stocks"].items():
    companies.setdefault((v[0], v[1], v[2], len(v) == 4), []).append(t)
rows, out = [], 0
for (name, a, b, avg), ts in companies.items():
    top = next((t for t in ts if t in TOP), None)
    # Jumps past 5x were only checked by hand for the top 50; big drops can be typing slips. Both stay out.
    if FUND.search(name) or not top and not 0.3 <= b / a <= 5:
        out += 1; continue
    t = top or ts[0]
    rows.append([t, name, " ".join(x for x in ts if x != t), a, b, round(100 * (b / a - 1), 2), round(a / b, 5),
                 "average share count, Q3 2025 to Q3 2026" if avg else "Dec 31 2025 to Sep 30 2026", "yes" if top else "no"])
rows.sort(key=lambda r: -r[5])
write("share_count_changes_2026.csv", ["ticker", "company", "other_tickers", "shares_before", "shares_after", "change_pct",
      "one_percent_stake_became_pct", "comparison", "checked_against_filing"], rows)
write("most_diluted_top_50.csv", ["rank", "ticker", "company", "shares_dec_31_2025", "shares_sep_30_2026", "times_as_many", "sec_filing"],
      [[i, t["ticker"], t["company"], t["before"], t["after"], round(t["after"] / t["before"], 1), t["filing"]] for i, t in enumerate(S["top"], 1)])
old = []
P = D + "dilution_forecast_top_10.csv"
if os.path.exists(P):
    old = [r for r in list(csv.reader(open(P, newline="")))[1:] if r[0] != F["asOf"]]
write("dilution_forecast_top_10.csv", ["forecast_date", "rank", "ticker", "company", "industry", "chance_90_days", "why", "sec_filings"],
      old + [[F["asOf"], c["rank"], c["ticker"], c["company"], c["industry"], c["dilutionProbability90d"], c["why"], c["secFilings"]] for c in F["free"]])
g = [r for r in rows if r[7].startswith("Dec")]
print("left out", out, "| Dec-Sep", len(g), "| grew", sum(r[5] > 0 for r in rows), "| shrank", sum(r[5] < 0 for r in rows), "| doubled", sum(r[5] >= 100 for r in rows))
