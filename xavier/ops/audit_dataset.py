"""Build the free Hugging Face dataset for the 401(k) audit list from files that are already public:
the free companies on the state pages, the ten on the landing page, and the counts by state and industry."""
import csv, glob, json, os, re

OUT = "xavier/site/dataset-401k"
FIELDS = ["company", "city", "state", "industry", "phone", "savers_start_2025", "savers_end_2025"]
CARD_LINE = re.compile(r"\| (.+?) \| (.+?) \| (.+?) \| (\d+) to (\d+) \| (\(\d{3}\) \d{3}-\d{4}) \|")


def codes():
    """State names to codes, read from audit_list.py without importing its Labor Department dependencies."""
    src = open("xavier/ops/audit_list.py").read()
    return {name.lower().replace(" ", "-"): code for code, name in re.findall(r'"([A-Z]{2})": "([A-Z][A-Za-z ]+)"', src)}


def free_companies(sample, folder="xavier/401k-audit-leads"):
    by_name = codes()
    out = {(c["company"], c["state"]): {k: c[k] for k in FIELDS} for c in sample["free"]}
    for path in sorted(glob.glob(f"{folder}/*.md")):
        state = by_name[os.path.basename(path)[:-3]]
        for company, city, industry, start, end, phone in CARD_LINE.findall(open(path).read()):
            out.setdefault((company, state), dict(zip(FIELDS, (company, city, state, industry, phone, int(start), int(end)))))
    return sorted(out.values(), key=lambda c: (c["state"], c["company"]))


def write(name, fields, rows):
    with open(f"{OUT}/{name}", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(fields)
        w.writerows(rows)


if __name__ == "__main__":
    sample = json.load(open("xavier/site/audit.json"))
    os.makedirs(OUT, exist_ok=True)
    free = free_companies(sample)
    write("companies_sample.csv", FIELDS, [[c[k] for k in FIELDS] for c in free])
    write("counts_by_state_and_industry.csv", ["state", "industry", "companies"], [[s, i, n] for i, s, n in sorted(sample["counts"], key=lambda r: (r[1], r[0]))])
    total = sum(n for *_, n in sample["counts"])
    if total != sample["total"]:
        raise SystemExit(f"counts add up to {total}, not {sample['total']}")
    print(len(free), "free companies in", len({c["state"] for c in free}), "states;", total, "companies counted")
