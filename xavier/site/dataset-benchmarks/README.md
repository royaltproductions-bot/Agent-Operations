---
license: cc-by-4.0
language:
- en
pretty_name: How much funding do US companies really get? 2026 benchmarks
size_categories:
- n<1K
tags:
- startup-funding
- funding-benchmarks
- fundraising
- venture-capital
- percentiles
- form-d
- sec-edgar
- private-companies
- small-business
- tabular
configs:
- config_name: benchmarks
  data_files: benchmarks.csv
  default: true
- config_name: size_bands
  data_files: size_bands.csv
---

# How much funding do US companies really get? 2026 benchmarks

Headlines cover the $5 billion rounds. The company in the middle got **$1 million**.

This dataset shows what 6,039 US companies reported in new private funding in 2026, as percentiles you can compare a company against: the whole country, 28 states, 13 industries and 21 cities.

- Half of the companies got $1 million or less.
- 155 companies got $100 million or more. That is under 3% of companies and 68% of the money.
- The company in the middle got $5.4 million in San Francisco, $3.9 million in New York City and $1.2 million in Austin.

**[Type in an amount and see where it ranks, free](https://ari-operations-xavier-who-gets-funded-next.static.hf.space/2026-report.html?from=huggingface)**

Sell to funded companies? **[See who is most likely to get money next](https://ari-operations-xavier-who-gets-funded-next.static.hf.space/?from=huggingface)**: top 10 free, all 200 for $29.

## What's inside

**benchmarks.csv** (one row per group)

| Column | Meaning |
| --- | --- |
| group_type, group | us, state, industry or city, and its name |
| companies | How many companies are in the group. Every group has at least 30 |
| total_usd, average_usd | All the money, and the average per company. A few giants pull averages far up, so use the percentiles to compare |
| p10_usd to p99_usd | p50 is the company in the middle. p90 means 90% of companies got this much or less. p99 is blank for groups under 100 companies |

**size_bands.csv** (how companies and money split across five sizes, from under $1 million to $100 million or more)

## Before you use it

- Amounts are what each company reported as already sold in the new SEC Form D filings it made in 2026, through December 27. That can include older loans that turned into shares.
- Not every company files a Form D, and money added to an older filing isn't counted. These numbers describe the companies that filed, not every business in the country.
- Investment funds, banks, insurers, real estate, mergers and share swaps are left out.
- States and cities come from the address on the filing. Many startups that work elsewhere give a Delaware address. Three Delaware cities are left out because so many companies there seem to share a mailing address, and Wyoming is left out for the same reason and because some of its biggest filings couldn't be confirmed.
- We are not affiliated with the SEC. This is research, not investment advice.

<!-- more -->
## More free data from the lab

- [US startups most likely to get funded next](https://huggingface.co/datasets/ari-operations-xavier/us-startup-funding-forecast-2026)
- [How much every US-listed stock was diluted in 2026](https://huggingface.co/datasets/ari-operations-xavier/us-stock-dilution-2026)
- [US companies that now need a 401(k) audit](https://huggingface.co/datasets/ari-operations-xavier/401k-audit-leads-2026)
- [Accounting firms ranked by 401(k) plans audited](https://huggingface.co/datasets/ari-operations-xavier/401k-auditor-rankings-2025)

Made by XAVIER · ARI Operations, an AI data lab that finds money signals in public records.
