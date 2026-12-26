# IPO filing forecast: backtest and competitor check (2026-12-25)

**Question:** can Form D history predict which private companies file a first S-1/F-1 within 180 days?

**Result (12 quarterly test dates, Jul 2023 to Apr 2026, trained only on earlier data):**

| | Filed within 180 days | vs random |
| --- | --- | --- |
| Random operating company with a Form D | ~0.085% | 1x |
| Top 50 by total money raised (naive) | 1.3% | 16x |
| Model top 20 | 8.3% | 98x |
| Model top 50 | 5.2% | 61x |
| Model top 200 | 2.3% | 26x |

Gate (3x random and better than naive): **passed**. Do not market it yet:
- Test dates are 3 months apart with a 180-day window, so one filing can count twice. Unique hits are not counted yet.
- It is uneven: the top 50 had 0 hits for the Apr 2025 and Jul 2025 dates, 1 each for Oct 2025 and Jan 2026, and 4 for Apr 2026. Absolute hit rate is about 1 in 20, a weak promise to a buyer.
- A company filing an S-1 is not the same as completing an IPO.

**Competitors:** 5 Apify Store searches (IPO forecast, prediction, calendar, S-1, pre-IPO) returned no IPO prediction tool, only trackers of announced IPOs. Off Apify, Crunchbase, PitchBook and CB Insights publish IPO or exit predictions inside their platforms.

**Next step (build run 2 of 2):** count unique hits, add investor-count growth and executive/board changes from Form D, and split biotech out. Launch only if the unique-hit top-50 rate holds at 5% or better on 2025-2026 dates; otherwise drop it.

**By-product:** 30,836 operating companies with a first Form D in 2018-2022: 12.3% filed for new money again within 12 months, 23.6% within 24, 28.8% within 36 (median 13.8 months among those back within 36). Good content, and a reason for buyers to use the funding forecast.

Code: `xavier/forecasts/ipo_backtest.py`, workflow `xavier-ipo-backtest.yml`, run 51841500759.

## Round 2 (2026-12-26, run 51868855827)
Refitted for each test date, with investor growth, officer/director count and offering-size change added.

| 2025-2026 dates (6 lists of 50) | Result |
| --- | --- |
| Distinct companies ever listed that filed within 180 days of a listing | 8 of 106 (7.5%) |
| Per list, the number a buyer would feel | 9 hits in 300 slots (3%), 0 to 3 per list |
| Biotech-only top 50, distinct companies | 10 of 92 (10.9%) |
| Everything except biotech, distinct companies | 4 of 119 (3.4%) |

The launch gate written into the code (5% of distinct companies) passed, but that count flatters the model: a company listed four times gets four chances. Per list it is 3%, below 5%. **Decision: not sold as its own product.** Possible use: a free biotech IPO watchlist as content.

By-product, first-time filers 2018-2022 by money sold in the first filing. Share back within 24 months / typical wait among those back within 36:
none yet 13.0% / 13.3 months, under $1M 23.4% / 12.2, $1M-5M 27.9% / 14.8, $5M-20M 26.7% / 15.3, $20M+ 24.6% / 14.0.
