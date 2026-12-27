"""Build the free Hugging Face dataset for the funding forecast from numbers that are already public
on our own pages. Run from the repo root, then upload the folder on the dataset's upload page."""
import csv, json, os
from collections import Counter

OUT = "xavier/site/dataset-funding"
F = json.load(open("xavier/site/data.json"))
M = json.load(open("xavier/site/money-map-2026.json"))
HOLD = {"WY"}  # held back on the public state pages too, see money_map_pages.py


def write(name, fields, rows):
    with open(f"{OUT}/{name}", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(fields)
        w.writerows(rows)
    print(name, len(rows), "rows")


os.makedirs(OUT, exist_ok=True)
fields = ["rank", "company", "industry", "city", "state", "chance_90_days", "why", "company_phone", "sec_filings"]
# Keep the picks from earlier weeks so every dated forecast can be checked later.
old = []
if os.path.exists(f"{OUT}/forecast_top_10.csv"):
    with open(f"{OUT}/forecast_top_10.csv", newline="") as f:
        old = [r for r in list(csv.reader(f))[1:] if r[0] != F["asOf"]]
write("forecast_top_10.csv", ["forecast_date"] + fields,
      old + [[F["asOf"], c["rank"], c["company"], c["industry"], c["city"], c["state"], c["raiseProbability90d"], c["why"], c["phone"], c["secFilings"]] for c in F["free"]])
counts = Counter((r[1], r[0]) for r in F["all"])
write("forecast_counts.csv", ["forecast_date", "state", "industry", "companies"], [[F["asOf"], s, i, n] for (s, i), n in sorted(counts.items())])
rows = []
for state, s in sorted(M["states"].items()):
    if state in HOLD:
        continue
    for n, c in enumerate(s["top"] + s.get("more", []), 1):
        rows.append([state, n, c["company"], c["city"], c["industry"], round(c["total"]), c["filings"],
                     f"https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK={c['cik']}&type=D"])
write("biggest_2026_by_state.csv", ["state", "rank_in_state", "company", "city", "industry", "new_money_usd", "filings", "sec_filings"], rows)
print("forecast date", F["asOf"], "| funding through", M["asOf"])
