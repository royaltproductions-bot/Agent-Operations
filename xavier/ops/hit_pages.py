"""Pages about companies we listed before their funding filing, for people searching the company's name.
Run from the repo root: python3 xavier/ops/hit_pages.py, then upload the page to the Space root by hand.
Facts read 30 Dec 2026: formds.com (all seven Form D filings), eWeek and WIRED (Series B), Fortune, Aug 14 (Pentagon contract)."""
import sys
sys.path.insert(0, "xavier/ops")
from search_pages import page
ROWS = [("Dec 21, 2026", 64_700_000, 12), ("Jul 13, 2026", 0, 4), ("Mar 12, 2026", 122_999_688, 12), ("Nov 13, 2025", 36_474_898, 15), ("Jul 10, 2025", 6_500_000, 4), ("Aug 1, 2024", 12_822_777, 6), ("Dec 20, 2023", 3_150_000, 4)]
total = sum(r[1] for r in ROWS)
assert round(total / 1e6, 1) == 246.6, total
table = "\n".join(f"| {d} | {f'${v:,}' if v else 'None yet'} | {n} |" for d, v, n in ROWS)
MD = f"""# Code Metal funding: $64.7 million in its newest SEC filing

Code Metal, the Boston AI company that translates and checks software code, told the SEC on December 21, 2026 that it had sold $64.7 million of a $75 million stock offering to 12 investors. The first money came in on November 6.

Its filings since 2023 add up to about ${total / 1e6:,.0f} million.

## Every funding filing so far

| Filed with the SEC | Money taken in | Investors |
| --- | --- | --- |
{table}

The July 2026 filing listed four investors and no money yet at the time. The SEC doesn't check these numbers; they are what the company reported.

## What the new filing doesn't say

It doesn't name the investors or say what the company is worth now. The last public figure was $1.25 billion, from the $125 million round led by Salesforce Ventures in February 2026. The offering had $10.3 million left to sell when the filing went in, so the total could still grow.

## What Code Metal does

It turns existing software into other programming languages, including ones that run on specific chips, then tests that the new version behaves like the old one. Early customers include the US Air Force, L3Harris, RTX and Toshiba. In August 2026 it landed an $80 million Pentagon contract for military wargaming software. Peter Morales is the chief executive.

## We had it on our list two days before the filing

Code Metal was number 35 of 200 on our December 19 list of US companies most likely to file for new funding within 90 days. Four of those 200 filed in the first 11 days. [See every pick that has filed, and the score so far](track-record.html).

Companies with fresh money hire, buy software and sign leases. If you sell to them, the best time to call is before everyone else reads the news. **[See who is on this week's list, free top 10](index.html)**, or [look at a sample of the full 200 with phone numbers](funding-list-sample.html).

Sources: Code Metal's Form D filings with the SEC, eWeek, WIRED, Fortune. As of December 30, 2026. This page is not affiliated with Code Metal and is not investment advice.
"""
open("xavier/site/code-metal-funding.html", "w").write(page(MD, None, "code-metal-funding.html", "og-funding.png", []))
