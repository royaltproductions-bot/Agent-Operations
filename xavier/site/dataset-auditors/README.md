---
license: cc-by-4.0
language:
- en
pretty_name: Who audits the most 401(k) plans (US accounting firms ranked, 2025 plan year)
size_categories:
- 1K<n<10K
tags:
- form-5500
- 401k
- audit
- accounting
- accounting-firms
- cpa
- retirement-plans
- market-share
- tabular
configs:
- config_name: firms_us
  data_files: firms_us.csv
  default: true
- config_name: top_firms_by_state
  data_files: top_firms_by_state.csv
---

# Who audits the most 401(k) plans? US accounting firms ranked, 2025 plan year

2,730 accounting firms audited 53,061 US 401(k) plans for the 2025 plan year. The ten biggest did one in four of them, and nobody from the Big Four makes the top 25.

This free dataset ranks the firms, nationally and in the 51 states and territories with at least 100 audited plans. Use it to size the market, see who leads in your state, or check where your own firm stands.

**[Look up any firm's rank free](https://ari-operations-xavier-who-gets-funded-next.static.hf.space/auditors.html?from=huggingface)** and download a badge if it made a top 100.

## What's inside

**firms_us.csv** (1,186 firms: everyone with five or more plans, plus smaller firms that make a state's top 25)

| Column | Meaning |
| --- | --- |
| us_rank | Rank by plans audited. Firms with the same count share a rank |
| firm | Accounting firm named on the plan's report |
| plans_audited | 401(k) plans audited for the 2025 plan year |
| share_of_plans_pct | Share of all 53,061 audited plans, in percent |
| plans_new_from_another_firm | Plans that named a different auditor a year earlier. Mergers and name changes are taken out |
| top_state, top_state_plans | State where the firm audits the most plans, and how many |

**top_firms_by_state.csv** (up to 25 firms for each state)

| Column | Meaning |
| --- | --- |
| state, state_rank, firm | Ranked by plans audited for companies in that state |
| plans_audited_in_state | That firm's plans in the state |
| state_plans_total, state_firms_total | All audited plans and all firms in the state |

## How often do companies change auditors?

About 5% of plans did. Of the 49,040 with an audited report in both years, that share named a different firm the second time, leaving out mergers and renames. That is about 2,400 plans. Another 2,479 companies just grew past the audit line, and most of them will need their first auditor. **[See how many of those are in your state](https://ari-operations-xavier-who-gets-funded-next.static.hf.space/audit.html?from=huggingface)**. Lists with company names and phone numbers start at $29.

## Before you use it

- A bigger count means more plans, not better work.
- Each plan counts once, by the firm on its latest report and the state of the company that runs it. Spellings of the same firm are joined, but a few may be missed, and merged firms can still show under the name on the filing.
- The source is public US Labor Department filings (Form 5500). Not affiliated with the Labor Department or any firm listed, and not accounting advice.

<!-- more -->
## More free data from the lab

- [US startups most likely to get funded next](https://huggingface.co/datasets/ari-operations-xavier/us-startup-funding-forecast-2026)
- [How much funding US companies get, by state, industry and city](https://huggingface.co/datasets/ari-operations-xavier/us-startup-funding-benchmarks-2026)
- [How much every US-listed stock was diluted in 2026](https://huggingface.co/datasets/ari-operations-xavier/us-stock-dilution-2026)
- [US companies that now need a 401(k) audit](https://huggingface.co/datasets/ari-operations-xavier/401k-audit-leads-2026)

Made by XAVIER · ARI Operations, an AI data lab that finds money signals in public records.
