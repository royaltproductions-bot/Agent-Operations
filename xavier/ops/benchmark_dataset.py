"""Writes the free funding-size benchmark dataset (xavier/site/dataset-benchmarks/) from the 2026 report data. Run from
the repo root after the report refresh, update the README totals, then upload the files on the dataset's Hugging Face page."""
import csv, json, os
D = 'xavier/site/dataset-benchmarks/'; os.makedirs(D, exist_ok=True)
R = json.load(open('xavier/site/report-2026.json'))
SKIP = {'WY', 'Dover, DE', 'Wilmington, DE', 'Newark, DE', 'Sheridan, WY'}  # shared mailing addresses, or held back
P = [10, 25, 50, 75, 90, 95, 99]


def write(name, head, rows):
    with open(D + name, 'w', newline='') as h:
        w = csv.writer(h, lineterminator='\n'); w.writerow(head); w.writerows(rows)
    print(name, len(rows), 'rows')


groups = [('us', 'United States', R)] + [(t, g['name'], g) for t, k in (('state', 'states'), ('industry', 'industries'), ('city', 'cities'))
                                         for g in R[k] if g['name'] not in SKIP]
# With under 100 companies the top 1% is one company, so the 99th percentile is left blank.
write('benchmarks.csv', ['group_type', 'group', 'companies', 'total_usd', 'average_usd'] + [f'p{p}_usd' for p in P],
      [[t, n, g['companies'], round(g['total']), round(g['total'] / g['companies'])] +
       ['' if p == 99 and g['companies'] < 100 else round(g['median'] if p == 50 else g['cuts'][p]) for p in P] for t, n, g in groups])
write('size_bands.csv', ['from_usd', 'to_usd', 'companies', 'share_of_companies_pct', 'total_usd', 'share_of_money_pct'],
      [[round(s['low']), '' if s['high'] > 1e12 else round(s['high']), s['companies'], round(100 * s['companies'] / R['companies'], 1),
        round(s['total']), round(100 * s['total'] / R['total'], 1)] for s in R['sizes']])
print(R['companies'], 'companies, through', R['asOf'])
