# Companies that report no theft cover on their 401(k) (1 Jan 2027, 1 AM ET run)

**Idea:** most 401(k) plans must be covered by a fidelity bond, and each year's plan report asks if there is one. Companies that answer no are a warm call for business insurance agents. This is a new buyer for the lab: until now we had startup sellers, accountants and stock readers.

**Gate, competitors:** four web searches found no one-time list of these companies. Judy Diamond Associates looked at [19 warning signs in 401(k) filings](https://benefitspro.com/2016/10/03/5-major-signs-of-administrative-risk-in-401k-plans), and [Zywave's miEdge](https://www.zywave.com/products/miedge/) sells plan filing data to insurance brokers; whether either lets users filter on the bond answer, and at what price, was not checked. Our difference: one payment, already filtered, with the bond size worked out. Not checked: marketplaces, Facebook sellers.

**Test, do they get one?** 10,697 companies fitted the rule for 2024. 9,874 of them have filed a 2025 report since, and 2,533 (26%) now say they have a bond. Some bought one, some may have fixed a wrong answer. There is no comparison group, so don't say the list makes anyone more likely to buy.

**Rule:** 401(k), one employer, short form, 25 or more people with balances, money in the plan, not closing, bond question answered no. 10,703 companies for 2025, 10,617 with a phone, 7,980 that also said no for 2024. Smaller plans say no more often (21% of plans with 1 to 4 people, 5% at 100 or more), but are weaker insurance customers.

**Bond rules:** about 10% of the money handled, $1,000 to $500,000 ([Labor Department](https://www.dol.gov/sites/dolgov/files/ebsa/pdf_files/2008-04.pdf)).

**Care:** no company names in public, because this is about a gap they reported. Say "report no bond", never "breaking the law": some marked the wrong box and a few are exempt.

**Files:** ops/bond_sale.py (list, checkout, counts), ops/bond_page.py (sales page), workflow xavier-bond-list (6th of each month). The page is uploaded to the Space by hand only when its text changes; its numbers load by themselves. The preview picture and card carry fixed numbers, so redraw ops/og_bond_card.js and ops/bond_card.js after each refresh.

## Post for Insurance Brokers (1 Jan, daytime), replaces the startup card planned there

Card `2027-01-01-no-theft-cover.png`, link `no-fidelity-bond.html?from=facebook`.
> 10,703 companies told the Labor Department their 401(k) has no fidelity bond, the cover that pays the plan back if somebody steals from it. Most plans must have one. Check how many are in your state, free. Do you ask new business clients about theirs?

Judge 15 Jan by "no-fidelity-bond" visits and buy clicks in TRAFFIC.md. No buy clicks by then means no state versions and no more work on it.
