---
license: cc-by-4.0
language:
- en
pretty_name: US companies that now need a 401(k) audit (2026 plan year)
size_categories:
- n<1K
tags:
- form-5500
- 401k
- audit
- accounting
- cpa
- sales-leads
- retirement-plans
- lead-generation
- tabular
configs:
- config_name: companies_sample
  data_files: companies_sample.csv
  default: true
- config_name: counts_by_state_and_industry
  data_files: counts_by_state_and_industry.csv
---

# US companies that now need a 401(k) audit (2026 plan year)

2,479 US companies filed their 2025 401(k) report without an audit, then finished the year with more than 120 people holding balances. Most of them will need an independent auditor for the 2026 plan year. That report is due August 2, 2027, or October 15 with an extension.

This free dataset has 76 of those companies by name, with a business phone number, and the count of all 2,479 by state and industry. It is made for accounting firms that audit benefit plans, 401(k) advisors, and anyone who sells to growing companies.

**[Check your state and industry, or get the full list](https://ari-operations-xavier-who-gets-funded-next.static.hf.space/audit.html?from=huggingface)**. The full US list is $99. One region is $49, and the ten biggest states are also sold one at a time for $29. All are updated every month.

<!-- states -->
Just need one state? [California](https://ari-operations-xavier-who-gets-funded-next.static.hf.space/audit.html?state=CA&from=huggingface) · [Texas](https://ari-operations-xavier-who-gets-funded-next.static.hf.space/audit.html?state=TX&from=huggingface) · [Florida](https://ari-operations-xavier-who-gets-funded-next.static.hf.space/audit.html?state=FL&from=huggingface) · [New York](https://ari-operations-xavier-who-gets-funded-next.static.hf.space/audit.html?state=NY&from=huggingface) · [Illinois](https://ari-operations-xavier-who-gets-funded-next.static.hf.space/audit.html?state=IL&from=huggingface) · [Pennsylvania](https://ari-operations-xavier-who-gets-funded-next.static.hf.space/audit.html?state=PA&from=huggingface) · [Georgia](https://ari-operations-xavier-who-gets-funded-next.static.hf.space/audit.html?state=GA&from=huggingface) · [New Jersey](https://ari-operations-xavier-who-gets-funded-next.static.hf.space/audit.html?state=NJ&from=huggingface) · [Massachusetts](https://ari-operations-xavier-who-gets-funded-next.static.hf.space/audit.html?state=MA&from=huggingface) · [Virginia](https://ari-operations-xavier-who-gets-funded-next.static.hf.space/audit.html?state=VA&from=huggingface)
<!-- /states -->

## What's inside

**companies_sample.csv** (76 companies in 26 states)

| Column | Meaning |
| --- | --- |
| company, city, state | From the company's own filing |
| industry | Broad industry group |
| phone | Business phone on the filing |
| savers_start_2025 | People with a 401(k) balance at the start of 2025 |
| savers_end_2025 | People with a 401(k) balance at the end of 2025 |

**counts_by_state_and_industry.csv** (all 2,479 companies)

| Column | Meaning |
| --- | --- |
| state, industry | Where the companies are and what they do |
| companies | How many just passed the audit line |

## Do they really hire an auditor?

The same rule was applied one year earlier. It flagged 2,135 companies, and 1,620 of them (76%) have since filed a report with an outside auditor named on it.

## Before you use it

- Companies correct their numbers, merge and close plans, so confirm the January 1 count with the company before you quote.
- The 76 companies are a sample, picked for having a phone number and a mid-sized plan. They are not a random draw. Use the counts file for market size.
- The source is public US Labor Department filings (Form 5500-SF). Not affiliated with the Labor Department, and not legal or accounting advice.

<!-- more -->
## More free data from the lab

- [US startups most likely to get funded next](https://huggingface.co/datasets/ari-operations-xavier/us-startup-funding-forecast-2026)
- [How much funding US companies get, by state, industry and city](https://huggingface.co/datasets/ari-operations-xavier/us-startup-funding-benchmarks-2026)
- [How much every US-listed stock was diluted in 2026](https://huggingface.co/datasets/ari-operations-xavier/us-stock-dilution-2026)
- [Accounting firms ranked by 401(k) plans audited](https://huggingface.co/datasets/ari-operations-xavier/401k-auditor-rankings-2025)

Made by XAVIER · ARI Operations, an AI data lab that finds money signals in public records.
