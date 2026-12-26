"""Research: do nonprofits that just grew past their state's audit line start getting audited?

Source: IRS annual extract of Form 990 data (public). Prints counts only, never names.
"""
import csv, io, sys, urllib.request, zipfile

BASE = "https://www.irs.gov/pub/irs-soi/{y}eofinextract990.zip"
UA = {"User-Agent": "Mozilla/5.0 (public data research)"}
csv.field_size_limit(10**8)


def open_extract(yy):
    data = urllib.request.urlopen(urllib.request.Request(BASE.format(y=yy), headers=UA), timeout=600).read()
    z = zipfile.ZipFile(io.BytesIO(data))
    name = max(z.namelist(), key=lambda n: z.getinfo(n).file_size)
    f = io.TextIOWrapper(z.open(name), encoding="latin-1")
    first = f.readline()
    f.seek(0)
    delim = "," if first.count(",") > 50 else "\t" if "\t" in first else " "
    return name, csv.DictReader(f, delimiter=delim)


def probe():
    for yy in ("26", "25", "24", "23", "22"):
        try:
            name, rows = open_extract(yy)
        except Exception as e:
            print(yy, "not available:", e)
            continue
        r = next(rows)
        print(yy, name, len(rows.fieldnames), "columns")
        print(" ".join(f"{k}={v}" for k, v in r.items() if k.lower() != "ein"))


if __name__ == "__main__":
    probe()
