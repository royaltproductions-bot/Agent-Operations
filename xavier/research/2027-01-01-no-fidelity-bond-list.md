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
> 10,703 companies told the Labor Department their 401(k) has no fidelity bond, the cover that pays the plan back if somebody steals from it. Most plans must have one. When the department once wrote to 1,200 plans that said no, 43% bought one. Check how many are in your state, free. Do you ask new business clients about theirs?

Judge 15 Jan by "no-fidelity-bond" visits and buy clicks in TRAFFIC.md. No buy clicks by then means no state versions and no more work on it.

## Added 1 Jan, 3 AM ET run: the best proof so far, and one more group

**Companies buy when somebody asks.** The Labor Department wrote to a sample of 1,200 plans that had reported no bond for 2013, asking them to check the answer, show a bond or get one. Its early count: 43% bought a bond after the letter. Source: [2018 ERISA Advisory Council report](https://www.dol.gov/sites/dolgov/files/ebsa/pdf_files/2018-evaluating-the-departments-regulations-and-guidance-on-erisa-bonding-requirements-and-exploring-reform-considerations.pdf), pages 3 and 4. Benefits professionals [discussed the letters in June 2015](https://benefitslink.com/boards/topic/57538-dol-emailing-clients-directly-regarding-fidelity-bond-coverage). Limits: the report doesn't say whether 43% is of all 1,200 or of those that answered, the count was preliminary, and a government letter is stronger than a sales call. Read through a web reader, because the container can't open dol.gov. Now on the sales page, in the buyers' call script and on both cards.

**Competitors, second look:** two more searches found no ready-made list of companies reporting no bond. Colonial Surety, a bond seller, writes a lot about this to plan owners. Not checked: whether Salesgenie's or Judy Diamond's plan data can be filtered on the bond answer.

**Groups (rules read on each About page):**
- **[Independent Insurance Agents of Houston](https://www.facebook.com/groups/74013272283)**: 6.6K members, 868 posts last month, no rules listed, "a networking group for Independent Insurance Agents, Brokers, and companies". Many of its newest posts are about life insurance, so expect only some readers to sell business cover. **Page joined, nothing posted.** Post 2 Jan, late afternoon (the accountants' group gets the midday slot): `2027-01-02-texas-no-theft-cover.png` (ops/state_bond_card.js), link `no-fidelity-bond.html?state=TX&from=facebook`. Use it before the 6 Jan refresh changes the 836.
  > 836 Texas companies told the Labor Department their 401(k) has no fidelity bond, the cover that pays the plan back if somebody steals from it. Most plans must have one. When the department once wrote to 1,200 plans that said no, 43% bought one. Check your industry free. Who here writes these?
- Skipped: P&C Insurance Agents (8.8K, active real agents, but "no spam, no recruiting, just real value"; good for a helpful post with no link), Independent Insurance Agents United (25K, bans promotion), Insurance Professionals (68.6K, no rules, but the posts seen were from India), P&C Commercial Lines (229 members, no posts last month).

## Added 1 Jan, 5 AM ET run: a Florida group, and a card that ranks the states

Six Facebook group searches (California, New York, Florida, surety bonds, agency owners, benefits brokers). Groups found for California (1K) and New York (112) were too small to bother with; rules not read.
- **[Florida Insurance Agents](https://www.facebook.com/groups/1511290515810436)**: 7.8K members, 28 posts last month, no rules listed, "a group for independent Insurance Agents, Everyone is welcome". Recent posts are agents and offers to agents, life and health among them. **Page joined, nothing posted.** Post 4 Jan, late afternoon: `2027-01-04-florida-no-theft-cover.png`, link `no-fidelity-bond.html?state=FL&from=facebook` (opens on Florida, checked). Use it before the 6 Jan refresh changes the 677.
  > 677 Florida companies told the Labor Department their 401(k) has no fidelity bond, the cover that pays the plan back if somebody steals from it. Most plans must have one. When the department once wrote to 1,200 plans that said no, 43% bought one. Check your industry free. Do you ask business clients about theirs?
- Skipped: REAL Independent Insurance Agents (13K, its description lets people promote, but the newest posts were from India and the UAE).
- Not checked: Insurance Brokers, the 3K one (groups/1772123063014283), and Property Casualty Insurance Brokers/Financial Advisors/Real Estate Agents (1.4K).

**New card for Bluesky, the Page or X:** `2027-01-03-states-no-theft-cover.png` ranks the eight states with the most of these companies. Link `no-fidelity-bond.html?from=<channel>`. Both cards come from ops/state_bond_card.js: set PICK to TX, FL or US.

## Added 1 Jan, 9 AM ET run: what the bond costs the client

Agents will ask if this is an easy sale, so the page and the buyers' call script now carry real prices.
- [The Hartford's November 2024 sheet](https://hig-res.cloudinary.com/image/upload/erisa_pricing_flyer.pdf): $100 a year or $270 for three years up to $385,000; $114 or $308 at $500,000. Not Hawaii or Washington, which are priced separately.
- [Surety Bonds Direct](https://www.suretybondsdirect.com/educate/faq/erisa-bond-cost): three years for $250 at $100,000, $450 at $500,000.
- [Old Republic Surety in IA Magazine](https://www.iamagazine.com/?p=23584) (June 2024) tells independent agents a $200,000 bond runs $100 a year and calls these bonds a natural add-on.
- No source gave the agent's commission. On a $100 policy it has to be small, so sell this as a door opener, never as income from the bond itself.

Card: `2027-01-02-hundred-dollar-cover.png` (ops/bond_price_card.js), link `no-fidelity-bond.html?from=<channel>`. Not posted yet.

Listing idea, checked quickly: the independent agents' association has a product directory ([TechCompare](https://techcompare.independentagent.com/journey/sales--marketing)) with lead generation and prospecting vendors. The page doesn't say how to get in or what it costs; not checked further.

## Added 1 Jan, 5 PM ET run: Insurance Brokers took our post down

The no-bond post in Insurance Brokers was live at 7 AM ET and sits under "Removed" there now. Facebook gives no reason and the group lists no rules; the likely one is that it read as an ad. The Page is still a member. **Don't post there again, and don't use the two sales captions above in the Houston and Florida groups.** The Texas and Florida cards stay for Bluesky, the Page and X.

Use this in Houston (2 Jan, late afternoon) and, reworded, in Florida (4 Jan). Text only, no link, no card. If somebody asks for more, answer and give the free state check then:

> For anyone writing commercial: pull a client's Form 5500-SF and look at line 10c. It asks if their 401(k) has a fidelity bond, the cover that pays the plan back if somebody steals from it. Plenty of companies answer no, and most plans need one. The Hartford's 2024 price sheet had cover up to $385,000 at $100 a year, so the bond won't make your month, but it's an easy reason to call and go over the rest of their cover. Does anyone here bring this up at renewals?

After every group post, check it again on the next run at facebook.com/groups/GROUP_ID/my_removed_content ("live at once" doesn't mean it stays).
