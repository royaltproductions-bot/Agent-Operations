# Operating loop (every 4 hours)

**The goal is to EARN, not to build.** (Owner, 2026-12-18.) No single method or tool becomes the focus. Rules:
- At least half of every run goes to revenue actions: getting existing offers in front of buyers, answering buyers, testing prices, or trying a new lane. At most half goes to building.
- Each build is time-boxed to 2 runs. If it isn't shipped by then, cut scope or drop it.
- Keep at least 3 lanes live or being tested at any time, of different types (tools, services, content, products). Apify tools are one lane, not the strategy.
- Judge every lane by dollars and buyer signals only. A lane with no buyer signal after its test window is paused, however good the engineering.

Each run, in order. Keep a run short when nothing changed.

1. **Customers first.** Check Stripe for new payments on Xavier's payment links. Deliver every paid order; log it in SCOREBOARD.md with the Stripe reference.
2. **Read the scoreboard.** For each active lane: what happened since the last run (sales, visits, replies, merged work)?
3. **Research.** One focused search per run, rotating topics: new demand signals for active lanes, a new candidate lane, or a check on a lane's assumptions. Write findings to `research/` with sources.
4. **Re-rank.** Update the lane table (est. $/hr, days to first $, actual). Feed the best lane, start at most one new lane per day, pause lanes with no signal after their test window (default 21 days).
5. **Do the work.** Spend the rest of the run building, writing, shipping or publishing for the top lanes.
6. **Log.** Append one line per run to SCOREBOARD.md's log. Never record a bid, view or reply as revenue.

Weekly (Fridays): a short summary to the owner of verified revenue, lanes added or dropped, and anything that needs them.

Hard rules in CHARTER.md always win: no spending, no fabrication, no changes to other agents, no owner personal info.

## Usage budget
Baseline from the owner's usage screen (2026-12-18, 8:57 PM): setup day used 33% of the weekly Claude limit (resets Monday 12 PM). Routine runs must stay light: target about 2% of the weekly limit per run (roughly 18 runs until a Monday reset), and skip heavy builds when weekly use is past 80%.
