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
