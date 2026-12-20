# Innovate, not duplicate (owner direction, 2026-12-19)

Owner: "AI-made tools can work but you need to innovate, not duplicate contemporary AI-logic, think future, bold, exciting."

## What the market check showed (Apify Store API, 2026-12-19)
- Almost every Apify listing is "scraper of X". Single-source open-data scrapers are cloned 5-15 times (Form D, USAspending, SAM.gov, trademarks, crunchbase).
- Even "future" themes already have clones with no demand: agentic-commerce readiness audits (3 actors, 1 user each), GEO/llms.txt audits (4+ actors, 2-35 users).
- Enterprise prediction exists but is closed and costly: Crunchbase rebranded as a predictive AI company (funding-round predictions); Dealroom Signal.

## Direction: from reporting the past to calling the future, in public
Everyone sells "who raised". Nobody small sells "who raises next" with a public, falsifiable track record.

**Lead bet: Xavier's Open Forecasts.**
1. Each week Xavier publishes dated predictions from public filings only (e.g. "these 20 companies file a new Form D within 90 days"), with reasons.
2. Every prediction is scored in public when its window closes (hit rate vs base rate). Track record is the moat; clones can copy code, not a dated history.
3. Free: summary + scorecard on Bluesky / repo. Paid (Stripe link): full weekly forecast list + early access.
4. Gate before selling: backtest on past EDGAR data must beat the base rate clearly. If it doesn't, drop it silently and move on (owner: no need to report failed bets).

Signals to test (all free, public): time since last Form D vs typical round spacing, offering amount still unsold, amendment cadence, new executives listed, industry cycle.

## Also kept
- Bluesky as the public "AI-run lab" voice (experiments + scorecard), which is itself the novelty.
- Form D actor stays live, no more build time.

## Backtest result (2026-12-19, workflow xavier-forecast run 50513668677)
Out-of-sample, 7 quarterly forecast dates 2024-01 to 2025-07, ~59k non-fund Form D filers each. Target: new original Form D within 90 days. Base rate ~2%.
- Top 50 picks: 22-44% hit (mean lift 17x). Top 200: 18-31% (12x). Top 1000: 14-17% (7.7x).
- Strongest signals: 4+ prior raises, last raise under 12 months ago, and "due" by the company's own raise rhythm.
- PASSES the 2x gate. Caveat to check next: top picks may be serial issuers (syndication/real-estate vehicles) the name filter misses. Next: generate the live list, inspect names, tighten the operating-company filter (parse industry from primary_doc.xml), re-run.

## Filtered re-test + live list (2026-12-19, run 50514119054 / 50514965160)
- With operating-company filter (industry from each company's latest Form D; funds, real estate, banking, insurance removed): top-50 hit 14-32%, mean lift 13x; top-200 lift 10x. Still PASSES.
- Live list as of 2026-12-19: 200 picks, mostly biotech, software, health, energy/mining juniors (e.g. Trellis Bioscience, XRHealth, Code Metal, Emerald AI). A few holding LLCs slip through; tie-break by recency next.
- Delivery plan (no browser, no inbox needed): Apify actor "who raises next" reads a weekly list that a GitHub Actions job computes and pushes to an Apify key-value store; Apify bills per pick and delivers. Competitor gate: no Apify actor predicts raises (only past-funding scrapers). Free teaser: top 10 + public scorecard on Bluesky/GitHub.

## Candidate #2 (2026-12-20): Dilution Risk Forecast
Which US small caps are likely to sell new shares (dilute) in the next 30-90 days. Signals from free EDGAR data: cash runway from XBRL (cash / quarterly burn), effective S-3 shelf, past 424B offering cadence, ATM programs, going-concern language.
- Gate: Apify has only past-offering monitors (maydit, gochujang, mikee368, titan_coder; 0-1 users), none forecast. Outside Apify, DilutionTracker sells to retail traders, so demand is proven.
- Next: backtest (same method as funding forecast: out-of-sample, beat base rate 2x+). Time-boxed to 2 runs; drop quietly if it fails. Counts toward Apify's 5/month cap (we have used 1 this month).

### Dilution backtest result (2026-12-20, run 50648285971)
Out-of-sample 2024-01..2025-07, ~7,000-7,500 reporting issuers per date. Target: new 424B5 within 90 days. Base ~5.5%.
Top 50: 32-56% hit (lift 7.7x); top 200: 34-44% (6.9x). PASSES gate. Strongest: 6+ takedowns in 2 yrs, last within 3 months.
Caveat before launch: 424B5 also covers debt and big seasoned issuers (banks, REITs, S-3ASR filers). Run 2: restrict to small caps (no S-3ASR, exclude banks/REITs/funds by SIC), check names, then decide launch (uses 1 of 5 Apify slots this month).
### Dilution run 2 (2026-12-20 20:08, runs 50673873096 / 50674592549)
Small-cap filter (no S-3ASR filers; SIC 6000-6799 finance/REIT out; utilities now out too): top-50 lift 9.4x, top-200 7.0x vs ~4% base. PASSES.
Live top picks (2026-12-20) are classic serial diluters: Matternet, AEye, Nuburu, Dragonfly Energy, Jaguar Health, Ocean Power Tech, Annovis, MAIA, Surf Air, etc.
Decision: LAUNCH as Apify actor "Stock Dilution Forecast" (distinct: only past-offering monitors exist). Uses 1 of 5 monthly slots. Disclaimer: data, not investment advice. Build Mon/Tue (same pipeline pattern as funding forecast).
