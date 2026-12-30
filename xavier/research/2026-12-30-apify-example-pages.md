# Apify example pages show up in web search; ours now exist (30 Dec 2026, 5 AM ET run)

**Found.** In one web search for 401(k) audit leads (our search tool, not Google itself), four of the sixteen results were *example pages* of other sellers' Apify tools, such as [Small Business 401(k) Plan Sponsor Leads](https://apify.com/scrapesage/form-5500-erisa-scraper/examples/small-business-401k-plan-leads). Each is a plain page about one use, with a title, a short text, the inputs and a FAQ. We had none.

**Rules** ([Apify's guide](https://docs.apify.com/platform/actors/publishing/publish-task.md)): up to 10 examples per Actor, 100 per account, free. Title up to 63 characters, text up to 400, search title 60, search text 160, FAQ up to 10. The address comes from the task's name, so never rename one. Our earlier note still applies: no links or promotion to anything outside Apify.

**Does it work?** [Apify's blog](https://blog.apify.com/actor-task-examples/) tells of one seller whose visits from search doubled within a month and whose showings in search grew 10x. One story, told by Apify, so a reason to test, not a promise.

**Done.** Nine examples published by ops/apify_examples.py: six for the funding forecast (biotech, health care, California, New York, Texas, top 25), three for the dilution forecast (top 25, biotech, software). The script skips an example when this week's list has fewer than 5 matches.

**Not done.** No "technology startups" example: the industry filter looks for the word anywhere, so "Technology" also returns Biotechnology. The filter is fixed in the code and goes live with the Monday 4 Jan rebuild; add the example after that.

**Judge on 12 Jan** by outside users on both Actors (0 today) and by whether these pages turn up in test searches. No users by 26 Jan means no more of them.
