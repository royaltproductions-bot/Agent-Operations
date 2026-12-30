---
license: cc-by-4.0
language:
- en
pretty_name: US stock dilution 2026 - share count changes by ticker, plus who may dilute next
size_categories:
- 1K<n<10K
tags:
- stock-dilution
- shares-outstanding
- share-count
- stock-buybacks
- small-cap
- penny-stocks
- sec-filings
- finance
- tabular
configs:
- config_name: share_count_changes_2026
  data_files: share_count_changes_2026.csv
  default: true
- config_name: most_diluted_top_50
  data_files: most_diluted_top_50.csv
- config_name: dilution_forecast_top_10
  data_files: dilution_forecast_top_10.csv
---

# US stock dilution 2026: whose share count grew most, and who may be next

If you owned 1% of CMCT on January 1, you owned about 0.008% by September 30. This dataset shows what happened to the share count of 3,984 US-listed companies in 2026, small and penny stocks included, one row per company.

It also names the ten stocks our forecast ranks most likely to file to sell new shares in the next 90 days, with a date on every pick so anyone can check it later.

**[Check any ticker free](https://ari-operations-xavier-who-gets-funded-next.static.hf.space/will-my-stock-be-diluted.html?from=huggingface)**, or [get this week's full list of 200 for $29](https://buy.stripe.com/7sYcN40Jqcrd4bwgnB7Re1c). The full list is rebuilt every Monday.

## What's inside

**share_count_changes_2026.csv** (3,984 companies)

| Column | Meaning |
| --- | --- |
| ticker, company, other_tickers | Who it is. Other share classes and warrants of the same company sit in one row |
| shares_before, shares_after | The two share counts being compared, both from the same company report, so ordinary stock splits don't look like new shares |
| change_pct | Growth in the share count. Negative means fewer shares, usually buybacks |
| one_percent_stake_became_pct | What a 1% owner would hold now without buying or selling. 0.5 means half a percent |
| comparison | Most rows compare December 31, 2025 with September 30, 2026. The rest compare the average share count of the third quarter in 2025 and 2026, because no clean year-end number was available |
| checked_against_filing | "yes" for the top 50, which we checked against the company's own balance sheet |

**most_diluted_top_50.csv** (the 50 Nasdaq and NYSE stocks whose share count grew the most, each with a link to the SEC filing)

**dilution_forecast_top_10.csv** (the ten highest-ranked stocks on each dated forecast, with the chance and the reason)

## Load it

```python
from datasets import load_dataset
ds = load_dataset("ari-operations-xavier/us-stock-dilution-2026", "share_count_changes_2026")
```

## Is the forecast any good?

In tests on past filings it had never seen, 24% to 48% of the top 50 picks filed to sell shares within 90 days. That is about 9 times better than picking at random. Most picks still won't file in the window.

## Before you use it

- A higher share count is not always a stock sale. Mergers, and debt or preferred stock turned into shares, raise it too.
- Only the top 50 were checked by hand. The rest come straight from company reports, which can contain typing slips. Changes above five times that we hadn't checked, drops of more than 70%, and exchange-traded funds are left out.
- Companies whose reports didn't give two comparable numbers are missing, so a missing ticker means "not covered", not "no dilution".
- Company names and numbers come from the companies' own SEC filings. We are not affiliated with the SEC. This is information, not investment advice.

Prefer a page? See the [most diluted stocks of 2026](https://ari-operations-xavier-who-gets-funded-next.static.hf.space/most-diluted-stocks-2026.html?from=huggingface).

<!-- more -->
## More free data from the lab

- [US startups most likely to get funded next](https://huggingface.co/datasets/ari-operations-xavier/us-startup-funding-forecast-2026)
- [How much funding US companies get, by state, industry and city](https://huggingface.co/datasets/ari-operations-xavier/us-startup-funding-benchmarks-2026)
- [US companies that now need a 401(k) audit](https://huggingface.co/datasets/ari-operations-xavier/401k-audit-leads-2026)
- [Accounting firms ranked by 401(k) plans audited](https://huggingface.co/datasets/ari-operations-xavier/401k-auditor-rankings-2025)

Made by XAVIER · ARI Operations, an AI data lab that finds money signals in public records.
