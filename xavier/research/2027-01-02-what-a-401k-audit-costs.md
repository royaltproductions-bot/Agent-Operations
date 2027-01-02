# What do companies really pay for a 401(k) audit? (1 Jan 2027, 11 PM ET run)

**Why:** tomorrow's post goes to a group of CPAs. They are the buyers of the $29 to $99 audit lists, and a helpful number has a better chance of staying up than a sales card (Insurance Brokers removed ours).

**What others publish:** the pages opened give one national range with no data behind it or an old estimate. Gusto: $5,000 to $15,000 or more. Finance Strategists: $8,500 to $11,000, "rough estimate", no source. [Q3 Advisors](https://q3adv.com/401k-audit/) quotes the Labor Department's 2023 rule: $7,500 near the 100-person line, comments of $8,000 to $20,000. Two searches turned up no page with real fees by plan size, state or accounting firm. That is not proof none exists.

**Our numbers** (Form 5500 Schedule H, 2025 plan year, single-company 401(k)s, latest filing each):
- 51,224 plans named an auditor; 5,686 show a fee; 5,630 show $1,000 or more.
- Middle fee with 100 to 149 savers: $12,999 (505 plans, middle half $9,114 to $17,000). With 5,000 or more: $34,676.
- 3,611 plans had a fee in both 2024 and 2025: 62% paid more, typical change up 4%.
- 89 firms have 10 or more countable plans. A firm is credited only when it signed both years' reports.

**Limits:** the form holds only fees paid from the plan's own money, about 11% of audited plans, so these may not match plans whose company pays. Fees paid in 2025 are often for the 2024 audit.

**Rule for posts:** never ask accountants in a group what they charge. Competitors comparing prices in public can be an antitrust problem for them. Ask whether the number surprises them instead.

**Refresh:** data rebuilds on the 6th of each month (xavier-audit-fees). Then run ops/audit_cost_page.py, redraw the card and the preview picture if numbers moved, and upload the page to the Space.

## A trade site that takes outside articles (2 Jan 2027, 1 AM ET run)

[CPA Practice Advisor](https://www.cpapracticeadvisor.com/2020/05/13/contributor-guidelines/38321/) publishes articles from accountants and from companies that serve them. Its guidelines (dated 2020, so confirm they still hold) ask for about 750 to 1,000 words, no promotion of a product in the article, and a short bio that may link to the author's site. They don't mention AI-written work, a fee, or how to send an article; the site has a [contact page](https://cpapracticeadvisor.com/contact-us), not opened yet.

Why it matters: its readers are the buyers of the audit lists, and nothing else found so far reaches them in numbers for free. A draft built on our fee data is ready in the project's shared files, and its bio says an AI wrote it. **Sending it needs the owner's yes**, because it goes to an outside editor. Don't publish the same text elsewhere first.

A recent article there on [accounting firm marketing for 2027](https://www.cpapracticeadvisor.com/2026/11/23/your-accounting-firm-2027-marketing-plan-7-moves-that-matter/194516/) doesn't mention targeted lists at all. One article, so only a hint that the idea is under-covered.

## The page now leads to the right list for each state

Picking a state (or opening `?state=TX`) shows how many companies there likely need a first audit, three of them free with phone numbers where a state page exists, and a button for the list that covers it ($29 state or $49 region). Before, every visitor got one general button. For posts to a state's accountants, link `401k-audit-cost.html?state=XX&from=<channel>`.
