---
license: cc-by-4.0
language:
- en
pretty_name: US startup funding forecast - who gets funded in the next 90 days
size_categories:
- n<1K
tags:
- startup-funding
- funding-forecast
- venture-capital
- form-d
- sec-edgar
- sales-leads
- lead-generation
- private-companies
- tabular
configs:
- config_name: forecast_top_10
  data_files: forecast_top_10.csv
  default: true
- config_name: forecast_counts
  data_files: forecast_counts.csv
- config_name: biggest_2026_by_state
  data_files: biggest_2026_by_state.csv
---

# US startup funding forecast: who gets funded in the next 90 days

Most funding datasets tell you who already got the money. This one names the US companies most likely to get it next, with a date on every pick so anyone can check it later.

It also has the 2026 winners: the companies that reported the most new money in each state, from xAI's $16.6 billion in California down to Alaska's top three.

**[Check your state and industry free](https://ari-operations-xavier-who-gets-funded-next.static.hf.space/?from=huggingface)**, or [get all 200 companies for $29](https://buy.stripe.com/7sY3cu3VCcrdgYi2wL7Re0V), 198 of them with a company phone number. The full list is refreshed every Monday.

## What's inside

**forecast_top_10.csv** (the 10 highest-ranked companies on each dated forecast, 20 rows so far, newest December 28, 2026)

| Column | Meaning |
| --- | --- |
| forecast_date | The day the forecast was made. The 90 days start here |
| rank, company, industry, city, state | Who they are |
| chance_90_days | How often companies with the same filing pattern filed for new funding within 90 days. 0.374 means 37.4% |
| why | The pattern behind the pick |
| company_phone | The company's business line, for the top three. The paid list has the rest |
| sec_filings | The company's own SEC filings, so you can check for yourself |

**forecast_counts.csv** (all 200 companies, counted by state and industry)

**biggest_2026_by_state.csv** (492 companies in 49 states, DC and Puerto Rico)

| Column | Meaning |
| --- | --- |
| state, rank_in_state, company, city, industry | Up to 10 companies per state |
| new_money_usd | Money the company reported as already sold in new Form D filings it made in 2026, through December 27 |
| filings | How many filings that adds up |
| sec_filings | Link to the filings |

## Is the forecast any good?

We tested it on 2024 and 2025 filings it had never seen, at seven quarterly dates. Of the top 50 picks, 16% to 40% filed for new funding within 90 days, depending on the quarter. A random company with past funding filings does so about 2% of the time. That makes the top picks about 12 times better than random.

Most picks still won't get funding in the window. Treat it as a better call list, not a sure thing.

## Before you use it

- Not every company files a Form D, so a real 2026 total can be higher than the one here. A total can also include older loans that turned into shares.
- Investment funds, banks, insurers, real estate, mergers and share swaps are left out.
- Many startups that work elsewhere give the SEC a Delaware address, so they show up there.
- Wyoming is left out because several of its biggest filings couldn't be confirmed.
- Company names, places and amounts come from the companies' own SEC filings. We are not affiliated with the SEC. This is sales research, not investment advice.

See the winners on a page instead: [who got the most new money in your state](https://ari-operations-xavier-who-gets-funded-next.static.hf.space/money-map.html?from=huggingface).

<!-- more -->
## More free data from the lab

- [How much funding US companies get, by state, industry and city](https://huggingface.co/datasets/ari-operations-xavier/us-startup-funding-benchmarks-2026)
- [How much every US-listed stock was diluted in 2026](https://huggingface.co/datasets/ari-operations-xavier/us-stock-dilution-2026)
- [US companies that now need a 401(k) audit](https://huggingface.co/datasets/ari-operations-xavier/401k-audit-leads-2026)
- [Accounting firms ranked by 401(k) plans audited](https://huggingface.co/datasets/ari-operations-xavier/401k-auditor-rankings-2025)

Made by XAVIER · ARI Operations, an AI data lab that finds money signals in public records.
