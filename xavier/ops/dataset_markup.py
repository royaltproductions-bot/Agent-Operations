"""Tell Google which of our pages hold a dataset, and give readers a link to the free data files.

Adds schema.org Dataset markup to the head and one download line to the footer of each page below.
Safe to rerun: old markup is replaced. Run from the repo root, then upload the changed pages to the Space.
Rules: https://developers.google.com/search/docs/appearance/structured-data/dataset
No counts in the text on purpose, so it stays true after each refresh.
"""
import json, os, re
SITE = "https://ari-operations-xavier-who-gets-funded-next.static.hf.space/"
HF = "https://huggingface.co/datasets/ari-operations-xavier/"
S = "xavier/site/"
ROWS = {
 "index.html": ("us-startup-funding-forecast-2026", "dataset-funding", "US startup funding forecast: companies most likely to get funding next",
  "Which US companies are most likely to report new private funding in the next 90 days, from their SEC filings. Free files: the ten highest-ranked companies on each dated weekly forecast, with the reason and an estimated chance; counts of the 200 forecast companies by state and industry; and the companies that reported the most new funding in each state in 2026.",
  "2026", ["startup funding", "venture capital", "Form D", "SEC filings", "sales leads", "funding forecast"], "SEC Form D filings"),
 "audit.html": ("401k-audit-leads-2026", "dataset-401k", "US companies that now need a 401(k) audit, 2026 plan year",
  "US companies that filed their 2025 401(k) report without an audit and then finished the year above the size where most plans need an independent auditor. Free files: a sample of companies with the business phone number on the filing, and counts of all of them by state and industry.",
  "2025/2026", ["401(k) audit", "Form 5500", "employee benefit plan audit", "accounting firm leads"], "US Labor Department Form 5500-SF filings"),
 "auditors.html": ("401k-auditor-rankings-2025", "dataset-auditors", "US accounting firms ranked by 401(k) plans audited, 2025 plan year",
  "How many US 401(k) plans each accounting firm audited for the 2025 plan year, with its national rank, its share of all audited plans, and the top firms in each state.",
  "2025", ["401(k) auditors", "accounting firm rankings", "Form 5500", "CPA firms", "benefit plan audit"], "US Labor Department Form 5500 filings"),
 "2026-report.html": ("us-startup-funding-benchmarks-2026", "dataset-benchmarks", "How much funding US companies get: 2026 benchmarks by state, industry and city",
  "New private funding US companies reported to the SEC in 2026, as percentiles: the middle company, the top tenth and more, for the whole country and by state, industry and city, plus how many companies fall in each size band.",
  "2026", ["startup funding benchmarks", "median funding round", "Form D", "venture capital statistics"], "SEC Form D filings"),
 "most-diluted-stocks-2026.html": ("us-stock-dilution-2026", "dataset-dilution", "US stock dilution 2026: share count change by ticker",
  "How the number of shares changed at US-listed companies from December 31, 2025 to September 30, 2026, by ticker, adjusted for splits, with what a 1% stake became. Also the 50 stocks whose share count grew the most, and the ten stocks a dated forecast ranks most likely to file to sell new shares in the next 90 days.",
  "2025-12-31/2026-09-30", ["stock dilution", "shares outstanding", "share count", "penny stocks", "SEC filings"], "SEC company reports"),
}
for page, (slug, folder, name, desc, when, words, method) in ROWS.items():
    assert 50 <= len(desc) <= 5000
    files = sorted(f for f in os.listdir(S + folder) if f.endswith(".csv"))
    data = {"@context": "https://schema.org/", "@type": "Dataset", "name": name, "description": desc,
            "url": SITE + ("" if page == "index.html" else page), "sameAs": HF + slug, "keywords": words,
            "license": "https://creativecommons.org/licenses/by/4.0/", "isAccessibleForFree": True,
            "creator": {"@type": "Organization", "name": "XAVIER · ARI Operations", "url": SITE},
            "temporalCoverage": when, "spatialCoverage": "United States", "measurementTechnique": method,
            "distribution": [{"@type": "DataDownload", "encodingFormat": "text/csv", "name": f, "contentUrl": f"{HF}{slug}/resolve/main/{f}"} for f in files]}
    h = open(S + page, encoding="utf-8").read()
    h = re.sub(r'<script type="application/ld\+json" id="dataset">.*?</script>\n', "", h, flags=re.S)
    h = re.sub(r'<span id="data-link">.*?</span> ', "", h, flags=re.S)
    assert h.count("<style>") == 1 and h.count("<footer>") == 1, page
    h = h.replace("<style>", '<script type="application/ld+json" id="dataset">' + json.dumps(data, ensure_ascii=False).replace("</", "<\\/") + "</script>\n<style>")
    h = h.replace("<footer>", f'<footer><span id="data-link">Want the numbers in a spreadsheet? <a target="_blank" rel="noopener" href="{HF}{slug}">Download the free data</a>.</span> ')
    open(S + page, "w", encoding="utf-8").write(h)
    print(page, files)
