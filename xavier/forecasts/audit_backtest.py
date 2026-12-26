"""Research: do small 401(k) plans that end a year over the audit line really file as audited plans next year?

Source: DOL Form 5500 FOIA datasets (public). Prints counts only, never plan names.
"""
import csv, io, sys, urllib.request, zipfile

BASE = "https://www.askebsa.dol.gov/FOIA%20Files/{y}/Latest/{f}_{y}_Latest.zip"
csv.field_size_limit(10**8)


def rows(form, year):
    r = urllib.request.Request(BASE.format(y=year, f=form), headers={"User-Agent": "Mozilla/5.0 (public data research)"})
    with urllib.request.urlopen(r, timeout=600) as resp:
        z = zipfile.ZipFile(io.BytesIO(resp.read()))
    name = next(n for n in z.namelist() if n.lower().endswith(".csv"))
    yield from csv.DictReader(io.TextIOWrapper(z.open(name), encoding="latin-1"))


def probe():
    for form, year in [("F_5500_SF", 2025), ("F_5500_SF", 2024), ("F_5500", 2025), ("F_SCH_H", 2025)]:
        try:
            n = 0
            for r in rows(form, year):
                if not n:
                    print(form, year, list(r))
                n += 1
            print("rows", n, flush=True)
        except Exception as e:
            print(form, year, "FAILED", repr(e)[:200], flush=True)


if __name__ == "__main__":
    probe()
