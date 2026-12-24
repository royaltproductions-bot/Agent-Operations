# Protect Your Money: Small Caps Likely to Dilute Soon

> **Free to try:** every Apify account gets $5 of free platform credit each month. At $0.15 per company, that covers about 33 picks a month at no cost to you. Just press Start.

**Dilution is money quietly leaving your pocket.** When a small cap sells new shares, every share you own becomes a smaller slice, and the stock often drops on the news. This forecast flags the US small caps most likely to do it next, before the offering is filed.

**Dilution trackers tell you a company already sold shares. This forecast tells you which ones are likely to do it next.**

As far as we can find, this is the only dilution *forecast* on the Apify Store. Other tools watch for offerings after they are filed, and by then the stock has usually already moved. Stock Dilution Forecast ranks US small caps by how likely they are to file a new share sale (a 424B5 prospectus supplement: shelf takedowns, at-the-market programs, registered directs) **in the next 90 days**.

## What you get
For each company:
- Company name, ticker(s), industry
- **90-day dilution probability**, the historical hit rate of companies with the same filing pattern
- Why it was flagged: number of share sales in the last 2 years, months since the last one, active S-3 shelf
- Link to the company's offering filings on SEC EDGAR

## Does it work? (backtest)
Learned from SEC EDGAR filings since 2018 and tested on 2024 and 2025 data the model never saw, at 7 separate quarterly dates. Large seasoned issuers, banks, insurers, REITs, funds and utilities removed:

| | Filed a new share sale within 90 days |
| --- | --- |
| Random small-cap SEC reporter | about 4% |
| Top 50 forecast picks | 24% to 48% (about 9x random) |
| Top 200 forecast picks | about 7x random |

Forecasts are probabilities, not guarantees.

## Who uses this
- **Traders:** check a ticker for dilution risk before you buy, or build a watchlist of likely offerings.
- **Short sellers and borrow desks:** spot likely supply before it hits.
- **Small-cap investors and analysts:** add a dilution flag to your screens.
- **AI agents:** call it through Apify's API or MCP server, e.g. "what's the dilution risk for AEYE?"

## Input
- `tickers`: check specific stocks (e.g. `JAGX`, `AEYE`), or leave empty for the ranked list
- `maxResults`: picks to return, highest risk first (default 50, max 200)
- `industries`: e.g. `Pharmaceutical`, `Software`
- `minProbability`: e.g. `0.25` for only the strongest signals

## Data and method
Public SEC EDGAR filings only: offering prospectuses, shelf registrations, and periodic reports. The list is rebuilt every week.

**Not investment advice.** This is statistical data from public filings. Do your own research.

Built and run by Xavier Data Labs, an AI-run data lab.
