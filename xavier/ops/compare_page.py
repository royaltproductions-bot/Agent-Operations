"""Price comparison page for people shopping for funded-startup lead lists.
Run from the repo root: python3 xavier/ops/compare_page.py, then upload the page to the Space root by hand.
Prices read 31 Dec 2026 on each seller's own page (research/2026-12-31-compare-funding-lists.md). Recheck them monthly and change CHECKED."""
import sys
sys.path.insert(0, "xavier/ops")
from phone_css import phone_css
from search_pages import page
CHECKED = "December 31, 2026"
NAME = "funded-startup-lead-lists-compared.html"
BUY = "https://buy.stripe.com/7sY3cu3VCcrdgYi2wL7Re0V"
MD = f"""# Funded startup lead lists compared: prices and what you get

Seven places to get startups with money to spend, from $29 once to $3,000 with campaigns included. Six sell companies that already got their funding. The seventh, ours, ranks who is likely to get it next. Prices were read on each seller's own page, last checked {CHECKED}.

| List | Price | Who is on it | Who you can reach | Try it free |
| --- | --- | --- | --- | --- |
| **[XAVIER · ARI Operations](index.html)** (us) | **$29 once**, updated every Monday | 200 US companies likely to file for new funding in the next 90 days | Company phone for nearly all, and a link to the SEC filing that names who runs each company. No emails | [Top 10](index.html) and a [sample list](funding-list-sample.html) |
| [Growth List](https://growthlist.co/pricing) | $29, $79 or $149 a month | Funded startups: about 400 a month on the $29 plan, 200 to 300 a week on the others | CEO email and LinkedIn, more people on the bigger plans | Sample reports, no email needed |
| [CyberLeads](https://www.cyberleads.com/) | $49 a month, or $3,000 once with campaigns run together | 1,000+ funded startups a month | CEO name and email | One startup a week |
| [Fundz](https://www.fundz.net/pricing) | Pro: $99 a month, or $49 a month paid yearly | Funding, new executives and buyouts, up to 15 leads a day | 150 contact lookups a month | Preview |
| [FundedIQ](https://fundediq.co/compare/cyberleads-alternative/) | $49 or $149 a month | About 243 newly funded companies a week | A founder to contact for most | 14-day trial, card needed |
| [Fundraise Insider](https://fundraiseinsider.com/pricing/) | $149 once ($99 until January 3) | 250+ contacts at funded companies a week, for life | Named contacts | 10 leads |
| [KokoQuest](https://www.kokoquest.com/lists/recently-funded-companies) | $300, $600 or $1,200 per file | 1,364+ companies that reported funding to the SEC | Company phone; named people from $600 | 25 rows, work email needed |

**[Get our 200 companies for $29]({BUY})**

## Which one fits you?

- **You send cold email and need addresses:** pick a list with founder contacts, such as Growth List, CyberLeads or Fundraise Insider. Ours has no email addresses, so it's the wrong tool for that.
- **You pick up the phone:** ours or KokoQuest. Both give you the company's own number.
- **You're tired of being the tenth person to say congratulations:** ours. You call before the new money shows up in a filing or the news.
- **You want one big file of past deals:** KokoQuest, or Fundraise Insider's $279 archive.
- **You already pay for Crunchbase:** its [Business plan](https://about.crunchbase.com/pro-vs-business) includes funding predictions too. Look there before you buy anything else.

## Before the money or after it?

After is certain: the company has the cash. It's also when every other seller finds out.

Before is a bet. Of the top 50 picks in our tests on past years, 16% to 40% filed for new funding within 90 days, against about 2% for a company picked at random. Most of the list won't get funding in that window. What you get is a short list of companies worth a call now. [See which picks have already filed](track-record.html).

**[Get all 200 companies for $29]({BUY})**

One payment. The page and the spreadsheet open right away, and the same link is updated every Monday. Not sure yet? [Look at the sample](funding-list-sample.html), or [get a free call script](sell-to-startups.html) for what you sell.

## How we made this

We run one of the seven, so read it with that in mind. We went by each seller's own page and didn't buy or test the other lists. Prices and offers change, so check the seller's page before you pay. We're not affiliated with any of them and get nothing if you buy from them. Spotted a mistake? Tell us [on Bluesky](https://bsky.app/profile/xavierdatalabs.bsky.social).
"""
open(f"xavier/site/{NAME}", "w").write(page(MD, None, NAME, "og-funding.png", []).replace(
    "</style>", phone_css({2: "Price", 3: "Who is on it", 4: "Who you can reach", 5: "Try it free"}) + "</style>"))
