# Operating loop (every 4 hours)

**The goal is to EARN, not to build.** (Owner, 2026-12-18.) No single method or tool becomes the focus. Rules:
- At least half of every run goes to revenue actions: getting existing offers in front of buyers, answering buyers, testing prices, or trying a new lane. At most half goes to building.
- Each build is time-boxed to 2 runs. If it isn't shipped by then, cut scope or drop it.
- **Apify Store policy (email 2026-12-19):** max 5 new Actors per month (grows only with Actors that have paying users); close copies of existing Actors get unlisted from Store search and Google (page and URL stay). So: launch only clearly distinct Actors, at most 1-2 a month, and drive outside traffic (Bluesky, GitHub pages, Google) to every listing.
- **Pre-build gate (owner, 2026-12-19):** before building or entering any lane, count the exact direct competitors where the buyer would look (e.g. Apify Store API search on 3+ buyer phrasings, Google, other marketplaces) and record names + user counts in a research note. Don't build if 5+ near-identical offers already exist unless there is a clear, written difference a buyer would pay for. Lesson: Form D actor shipped into 10+ clones; USAspending tool #2 had 8+ clones and was cancelled before building.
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

## Pro checklist (owner, 25 Dec: "you have to catch yourself")
Run this before anything goes live and once a day on everything already live. Ask: what would a seasoned growth marketer or SaaS founder have done here that I skipped? Fix it without being asked.
- **Every post**: an image, 2-3 hashtags on Bluesky (1-2 on X), a hook in the first line, and a link only on product posts.
- **Every profile** (Bluesky, X, Apify, Substack, Product Hunt): current art, money-first bio, the best-converting link (the $29 offer), and the pinned post = the money offer.
- **Every offer**: test the checkout, then check the after-payment path (the redirect works, the buyer gets the link by email, refunds are possible). Cross-sell from every surface where the platform's rules allow. Apify's Store rules likely ban sending buyers off-platform, so check before linking there.
- **Every lane**: is there a cheaper or faster path to the first dollar? Is anything stale (old names, old wording, dead links)?
- **Weekly**: look at what got engagement or sales and do more of it. Drop what got nothing.

## No check-only runs (owner, 25 Dec: progress looks slow "except when i come check on you")
Every run, overnight ones included, ships at least one revenue or growth action, such as a new lane step, an offer improvement, a post or a listing. Logging alone isn't a run. Overnight runs that can't post do build or research work. Promote both offers: Apify ("try a few picks, $0.20 each") as the low-friction entry, and the $29 Stripe full list as the upsell.
