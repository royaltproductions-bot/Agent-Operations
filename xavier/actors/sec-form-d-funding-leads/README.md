# Recently Funded Companies (SEC Form D) - Funding Leads

Find US companies **that just raised money**, days after the raise, from official SEC Form D filings. Every result includes the amount raised, industry, city and state, company phone, the named executives and directors, and a **lead score** that ranks fresh operating-company raises above funds and stale amendments.

Built for **B2B sales teams, agencies, recruiters, fractional CFOs, lawyers and investors** who want to reach companies the moment they have new budget.

## Why this instead of Crunchbase scraping
- **Primary source:** data comes straight from SEC EDGAR, the legal filing, not a third-party database.
- **Fresh:** Form D is due within 15 days of the first sale, often before any press release.
- **Clean by default:** investment funds and amendments are filtered out, so you get operating companies with new money.
- **Ready to use:** one row per company with amounts parsed as numbers and a 0-100 lead score with plain-English reasons.

## Example output
```json
{
  "leadScore": 95,
  "leadReasons": ["raised $10M+", "young company (<5 yrs)", "new filing, not an amendment", "first sale within 60 days"],
  "companyName": "Example Robotics, Inc.",
  "industryGroup": "Other Technology",
  "city": "SAN FRANCISCO", "state": "CA",
  "totalAmountSoldUsd": 11044996,
  "totalOfferingAmountUsd": 15000000,
  "dateOfFirstSale": "2026-11-20",
  "filedDate": "2026-12-17",
  "companyPhone": "415-555-0100",
  "executives": [{"name": "Jane Doe", "roles": ["Executive Officer", "Director"]}],
  "numberOfInvestors": 14,
  "securitiesOffered": ["Equity"],
  "filingUrl": "https://www.sec.gov/Archives/edgar/data/.../"
}
```

## Inputs
| Field | Default | What it does |
| --- | --- | --- |
| Your contact email | required | SEC requires automated requests to name a contact; sent only to SEC |
| Days back | 7 | Filing window, 1-90 days |
| Max leads | 100 | Stop after this many |
| Minimum amount raised | 0 | e.g. 1000000 for $1M+ raises |
| Industry groups | all | e.g. Other Technology, Biotechnology, Restaurants |
| States | all | e.g. CA, NY, TX |
| Keyword | none | full-text match inside filings |
| Only young companies | off | incorporated in the last 5 years |
| Exclude funds / amendments | on | keep only new operating-company raises |

## Use it from AI agents
This actor works as a tool for AI agents through Apify's MCP server and API. Ask your agent for "companies in Texas that raised over $2M this week" and point it at this actor.

## Pricing
Pay per lead returned. No charge for filings that are filtered out.

## Notes
- Data is public SEC filing data. Amounts are what the company reported; "Indefinite" offering sizes appear as `totalOfferingIndefinite: true`.
- Contact details are the company's business phone from the filing. No personal emails or phone numbers are collected.
- Follow anti-spam and privacy laws (CAN-SPAM, GDPR where relevant) when you reach out.
- Not affiliated with the SEC.
