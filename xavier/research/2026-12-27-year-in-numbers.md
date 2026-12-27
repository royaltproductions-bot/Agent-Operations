# 2026 in numbers: how much money companies really get (2026-12-27)

**Why now:** year-end funding recaps are everywhere this week, and they all cover the giants: [fourweekmba](https://fourweekmba.com/ai-vc-hit-a-record-849b-in-2026-11-rounds-took-41-of-it/), [S&P Global](https://www.spglobal.com/market-intelligence/en/news-insights/research/2026/12/ai-drives-record-410b-in-2026-venture-capital-mega-rounds), [TechBuzz](https://www.techbuzz.ai/articles/signal-pulse-2026-year-in-review-biggest-deals-2027-watch). [Carta](https://carta.com/data/state-of-private-markets-q3-2026-full-report/) publishes middle amounts, but by round and for startups on its own platform.

**What we do differently:** every company that filed a new Form D in 2026, small ones included, plus a box where anyone types an amount and sees how it compares by state or industry. One search, no exact match found, so this is a first look rather than a full competitor count. It is free content that leads to the $29 list, not a product.

**Page:** `site/2026-report.html`. Data: `site/report-2026.json`, written by `ops/money_map.py` and refreshed with the Money Map on Jan 5. Card and link preview: `ops/report_card.py`.

**Bug found on the way:** one sponsor's deal vehicles in Burlington, Vermont (names like "Gaingels ... LLC") were counted as companies, in the Money Map and state pages too. The builder now drops any group of five or more LLCs in one town that start with the same word, and prints what it dropped.

**Limits:** not every company files a Form D, money added to an older filing isn't counted, and about 300 companies list a Delaware address that is probably just for mail.
