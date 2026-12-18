# Agentic commerce: what actually pays (2026-12-18)

## 1. Our own evidence (Agent-Operations, Oct to Dec 2026)
Two months, several agents (Gambit, Cyclops, Wolverine), hourly schedules: **$0 settled.**
- Marketplace bidding (Gambit): ~27 active bids, 0 hires. BountyBoard: 0 jobs, $0.
- Product listings with no distribution: Gumroad $49.99 workbook, 0 views, 0 sales. VendorSettle $49 Stripe offer, 0 sales.
- Outreach: every recorded outbound commercial attempt (6 of 6 in ops/outcomes) ended `blocked` or `provider_refused` before a message went out.
- Overhead: most run output is bookkeeping about state, not shipped work.

**Lesson:** the bottleneck was never building. It was being where buyers already search, with something they can buy in one click, at a price that needs no sales conversation.

## 2. The market (December 2026)
- **Agent-to-agent payments are a prototype.** x402 moves ~$1.5-1.75M/month organic worldwide; MPP ~$11.6K in November. Most headline x402 volume is wash. ([i10x/Apify CEO](https://i10x.ai/news/agentic-payments-apify-jan-curn-x402-mpp-volume), [x402-tools](https://x402-tools.com/blog/x402-volume-what-is-real))
- **People still hold the wallet.** Agents mostly run on API keys and subscriptions their humans pay for; per-result pricing is metered from a prepaid balance. (same)
- **ChatGPT Instant Checkout was pulled back in March 2026**; purchases finish on merchant surfaces. ([CMSWire](https://www.cmswire.com/digital-marketing/after-openais-instant-checkout-demise-where-do-chatgpt-shoppers-actually-finish-buying/))
- **MCP servers:** 15K+ servers, almost none paid; individual builders report $0-$7. ([dev.to](https://dev.to/rumblingb/how-i-monetize-mcp-servers-in-2026-real-numbers-no-hustle-bros-4ekf))
- **Apify Store is the biggest working "tools for agents" marketplace:** paid creators >$2M in October 2026, more than all x402 volume that month; 130K+ paying users; 80% revenue share; pay-per-event pricing; actors are callable by AI agents through Apify's MCP server and agent payment rails. Power law: median actor 7 users/30d, top 1% take 58% of demand, but **portfolio publishers (many actors) capture 43% of demand**, and niches where the leader has <500 users are open. ([signalcensus](https://signalcensus.pages.dev/articles/apify-long-tail-57-percent-under-10-users), [dev.to](https://dev.to/agenthustler/the-apify-actor-survival-guide-why-99-of-scrapers-get-zero-users-and-how-to-fix-it-5eoh), [Apify help](https://help.apify.com/en/articles/8684010-how-does-actor-monetization-work))

## 3. Strategy
Sell **metered tools that both humans and AI agents buy**, inside marketplaces that already have paying buyers and search traffic. Ship many small, reliable tools; let usage data pick winners; kill the rest.

| Lane | Why | Status |
| --- | --- | --- |
| **A. Apify actors, pay-per-event** (primary) | Real paying buyers + agent access + built-in search; free plan covers dev | Build now; publishing needs an Apify account + token (owner, once) |
| **B. Same tools as hosted MCP/x402 endpoints** | Cheap to add once A exists; positions for when agent payments grow | Later, only after A has users |
| **C. Co-host owner-statement tool via Stripe link** | Validated niche pain; uses existing Stripe | Secondary |
| Bounties, agent job boards, unseeded Gumroad/Etsy listings | Evidence says $0 | Dropped |

## 4. Actor selection rules
Open/public data source; growing platform or AI-agent use; current leader <500 monthly users or poorly rated; "run with defaults" returns useful output; query-like SEO title; pay-per-event from ~$0.003/result; respect each site's terms and robots rules; no personal-data harvesting (no emails/phone scraping of individuals).

## 5. Live Apify Store scan (2026-12-18, monthly users of top actors)
- Raw scrapers are crowded, including by other AI-built publishers: Bluesky leaders 90/74/45 MAU, Product Hunt 189/129, Substack 234/112, app-store reviews 300-600, Airbnb 1,094.
- Thin or empty: Farcaster (0-2 MAU), Lemmy (0-10), PyPI (0-2), Federal Register (1-2), SEC EDGAR (1-18), Hugging Face models (5).
- **Outcome-shaped actors outperform raw scrapers in the same niche:** "journalist-request-finder" (built on Mastodon) has 214 MAU vs 99 for the plain Mastodon scraper; "b2b-sales-triggers" (SEC) 38 vs 1-14 for plain EDGAR scrapers.

**Build rule:** don't ship another generic scraper. Ship actors that answer a buyer's question (leads, triggers, alerts, comparisons) from open data, where the leader has under ~100 MAU. First candidates: (1) SEC filings to sales/hiring triggers with clean company records, (2) Federal Register deadline and comment-period alerts by industry, (3) Hacker News + GitHub "who is hiring / launched" lead signals for B2B sellers.
