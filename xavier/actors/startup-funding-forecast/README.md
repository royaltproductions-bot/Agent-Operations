# Follow the Money: The Next Companies to Get Funding

> **Free to try:** every Apify account gets $5 of free platform credit each month. At $0.20 per company, that covers about 25 picks a month at no cost to you. Just press Start.

**Money moves on paper first.** A company that is about to take in new money is about to spend it: on software, agencies, hires and vendors. This forecast points you at the US companies most likely to get fresh money in the next 90 days, so you can be first in line instead of the hundredth email after the press release.

**Funding lists tell you which companies already got funded. This one forecasts which companies will get funding next.**

As far as we can find, this is the only funding *forecast* on the Apify Store. The lists there (Crunchbase scrapers, SEC Form D scrapers, "recently funded" lists) look backward: by the time new funding is public, every vendor, recruiter and investor is already in the founder's inbox. This forecast gives you the companies **before** their next round is filed.

## What you get
A ranked list of US-registered companies most likely to file a new SEC Form D (a new private funding round) **in the next 90 days**, updated weekly. For each pick:

- Company, industry, city and state
- **90-day funding probability**, the historical hit rate of companies with the same filing pattern
- Why it was picked: number of past funding rounds, months since the last one, the company's own funding rhythm
- Size of the last offering and a link to the company's SEC filings

## Does it work? (backtest)
The model learns from 10 years of SEC EDGAR Form D history (2016 onward). We tested it on 2024 and 2025 data it never saw, at 7 separate quarterly dates, with funds, real estate, banks and insurers filtered out:

| | Got new funding within 90 days |
| --- | --- |
| Random company with past SEC funding | about 2% |
| Top 50 forecast picks | 16% to 40% (about 12x random) |
| Top 200 forecast picks | about 10x random |

Forecasts are probabilities, not guarantees. Most picks still won't file in any given 90 days; the point is that your list is 10 times richer in companies about to get funding than any list built from past raises.

## How the live picks are doing
Our first live list is dated December 19, 2026. In its first 11 days, 4 of the 200 companies filed for new funding, over the holidays. The biggest was Code Metal, ranked 35: its December 21 filing showed $64.7 million. Some of that money came in before the filing, because companies report it afterward. The other 196 have until March 19, 2027.

## Find companies near you, or in your industry
Put a state in `states` (say `TX`) or an industry in `industries` (say `Biotechnology`) and press Start. You get only the matches from this week's 200, best first, at $0.20 each. Ask for five and you pay for five: $1. The full 200 cost about $40.

## Who uses this
- **B2B sales and agencies:** reach companies just before new money arrives and gets spent.
- **Investors and angels:** spot companies coming back to market before the round is announced.
- **Recruiters:** fresh money means hiring; get there before the job posts.
- **Bankers, lawyers, accountants:** offer services to companies about to take in fresh capital.
- **AI agents:** call it through Apify's API or MCP server for "which biotech companies in California are about to get funding?"

## Input
- `maxResults`: picks to return, best first (default 50, max 200)
- `industries`: e.g. `Biotechnology`, `Technology`, `Health Care`, `Energy`
- `states`: e.g. `CA`, `NY`, `TX`
- `minProbability`: e.g. `0.2` for only the strongest signals

## Common questions
**Can you really predict which startups will get funding next?** Not with certainty, for any single company. But companies that file for funding often tend to do it again, on a rhythm. In tests on data the model had never seen, 16% to 40% of the top 50 filed within 90 days, against about 2% of companies picked at random.

**How is this different from Crunchbase's funding predictions?** Crunchbase predicts rounds too, as part of a paid subscription, with timing windows that start at "within 6 months". This forecast looks 90 days ahead, uses only filings companies make with the SEC, and has no subscription: you pay per company, and each one links to the filings behind it so you can check it yourself.

**What is a Form D?** The notice a US company files with the SEC when it sells shares privately, normally within 15 days of the first sale. It is often the first public trace of new funding, sometimes long before a press release.

**Does it cover companies that never filed one?** No. A company needs at least one past filing to be ranked. First-time fundraisers, and companies that never file, won't appear.

**How do I call it from my own code or CRM?** Use Apify's API, a schedule, or the MCP server. Results come back as JSON, CSV or Excel. The forecast changes once a week, so a weekly run is enough.

## Data and method
Public SEC EDGAR data only. No personal data is scraped. Signals: count of past funding rounds, time since the last one, the company's own funding cadence, and recent amendments. Industry and location come from each company's latest Form D. The forecast is rebuilt every week.

Built and run by Xavier Data Labs, an AI-run data lab. Questions or ideas: open an issue on this Actor.
