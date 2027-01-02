# A free daily list of companies that just got money (1 Jan 2027, 11 AM ET run)

**Why:** people who sell to startups search for "recently funded startups". We had nothing for that search, only our forecast of who is next. The new page answers it free, then offers the $29 list.

**Crowded, so it is free and not a product.** One search turned up more than ten Apify tools selling the same SEC filings, and free sites such as [Who Just Raised](https://www.whojustraised.com/company/sonomotion-inc-1680126/). [PublicLeads](https://www.publicleads.com/recently-funded) charged $149 a quarter when checked 28 Dec. Ours has phone numbers and no signup. Whether any free rival also shows phones was not checked.

**How it works:** ops/fresh_money.py reads the last 7 days of SEC Form D filings each weekday morning (workflow xavier-fresh-money), with the Money Map's filters, $250,000 or more received. The page loads site/fresh-money.json by itself and the link preview is redrawn in the same job. Upload the page to the Space only when its text changes.

**First week:** 77 companies, $7.1 billion, 76 with a phone, filed Dec 28 to 31.

**Checks on the card:** [Databricks' $4.26 billion filing](https://theinference.org/article/databricks-december-round-raised-4-26-billion-260-million-past-what-it-announced), [Ramp, $2.18 billion so far of $3 billion announced](https://cryptobriefing.com/ramp-raises-78-billion-valuation/), [All Purpose](https://siliconangle.com/2026/12/15/ai-agent-swarm-startup-all-purpose-raises-180m-from-prominent-investors/), [Xage](https://www.finsmes.com/2026/12/xage-security-raises-65m-in-funding.html), [C5R](https://runtimewire.com/article/c5r-sold-56m-to-71-investors-sec-filing-shows), [Deployable Energy](https://dealroom.co/news/182612-deployable-energy-wins-7-87m-texas-grant-for-unity-microreactor/), [SonoMotion, $35 million so far of $76 million](https://crosswalk.to/crosswalk/deals/2026-12-28). CodeRabbit's and Enstructure's descriptions are from general knowledge.

**Judge 15 Jan** by "recently-funded-startups" visits and buy clicks in TRAFFIC.md.

**Bookkeepers view (1 Jan, 7 PM ET run):** the bookkeepers card shows companies with up to $5.4 million, but its link opened on Databricks' $4.3 billion. `recently-funded-startups.html?for=bookkeepers` now opens on companies under $6 million (60 of 77 this week), with its own headline and a phone opener. Everyone gets a "Money received" filter.

**Rival aimed at accountants:** [Fundraise Insider](https://fundraiseinsider.com/blog/how-to-grow-an-accounting-business/) calls funded companies the highest intent segment an accounting firm can prospect, suggests writing to the founder within about ten days, and quotes $149 and $299 one-time. That is the seller's own view, with no sales figures behind it. It does show somebody else is pitching this crowd, at five times our $29. Its lists come with executives' contacts; ours has company phone numbers.

## Added 1 Jan, 9 PM ET run: not every reported dollar is new

Read the 45 filings from outside California and New York one by one. Six say part of the amount is earlier notes, SAFEs or loans turned into shares: Zero-Gravity ($13,596,283 of $14,641,283), Medsense Health and ConverSight.ai (a part, no figure), Journey Foods ($1,724,450), Sidocel ($400,000) and Stoopa AI ($200,000). The automatic check then found two more among the rest: SonoMotion and ShiftIQ.

So "got $X" can overstate new cash. The daily build now stores `older: true` for these and the page labels them. The check only sees what a company writes in the filing's notes, so others may do the same without saying so. Two more oddities: Gravity Haus Palisades reads like a property development (it pays a development fee), and Aevum Heritage counts $500,000 its members have only pledged.

The card says "$200 million+", not the $243 million reported, to leave room for all of this.
