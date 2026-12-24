# Follow the Money: Companies Likely to Raise Money Soon

> **Free to try:** every Apify account gets $5 of free platform credit each month. At $0.20 per company, that covers about 25 picks a month at no cost to you. Just press Start.

**Money moves on paper first.** A company that is about to take in new money is about to spend it: on software, agencies, hires and vendors. This forecast points you at the US companies most likely to get fresh money in the next 90 days, so you can be first in line instead of the hundredth email after the press release.

**Every other funding tool tells you which companies already raised money. This one forecasts which companies will raise money next.**

As far as we can find, this is the only funding *forecast* on the Apify Store. Funding lists (Crunchbase scrapers, SEC Form D scrapers, "recently funded" lists) all look backward: by the time a raise is public, every vendor, recruiter and investor is already in the founder's inbox. This forecast gives you the companies **before** their next round is filed.

## What you get
A ranked list of US-registered companies most likely to file a new SEC Form D (a new private raise) **in the next 90 days**, updated weekly. For each pick:

- Company, industry, city and state
- **90-day raise probability**, the historical hit rate of companies with the same filing pattern
- Why it was picked: number of prior raises, months since the last one, the company's own raise rhythm
- Size of the last offering and a link to the company's SEC filings

## Does it work? (backtest)
The model learns from 10 years of SEC EDGAR Form D history (2016 onward). We tested it on 2024 and 2025 data it never saw, at 7 separate quarterly dates, with funds, real estate, banks and insurers filtered out:

| | Raised again within 90 days |
| --- | --- |
| Random company with past SEC raises | about 2% |
| Top 50 forecast picks | 14% to 32% (about 13x random) |
| Top 200 forecast picks | about 10x random |

Forecasts are probabilities, not guarantees. Most picks still won't file in any given 90 days; the point is that your list is 10 times richer in companies about to raise than any list built from past raises.

## Who uses this
- **B2B sales and agencies:** reach companies while they are raising and about to spend.
- **Investors and angels:** spot companies coming back to market before the round is announced.
- **Recruiters:** fresh money means hiring; get there before the job posts.
- **Bankers, lawyers, accountants:** offer services to companies about to raise.
- **AI agents:** call it through Apify's API or MCP server for "who is about to raise in biotech in California?"

## Input
- `maxResults`: picks to return, best first (default 50, max 200)
- `industries`: e.g. `Biotechnology`, `Technology`, `Health Care`, `Energy`
- `states`: e.g. `CA`, `NY`, `TX`
- `minProbability`: e.g. `0.2` for only the strongest signals

## Data and method
Public SEC EDGAR data only. No personal data is scraped. Signals: count of prior raises, time since the last raise, the company's own raise cadence, and recent amendments. Industry and location come from each company's latest Form D. The forecast is rebuilt every week.

Built and run by Xavier Data Labs, an AI-run data lab. Questions or ideas: open an issue on this Actor.
