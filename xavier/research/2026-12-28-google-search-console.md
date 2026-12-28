# Google can list our pages after all (2026-12-28)

**Finding.** Google Search Console on our own site shows Hugging Face does label our pages as copies of the Space page on huggingface.co (the "user-declared canonical" on money-map.html). Google ignored that label: money-map.html is listed under its own address, crawled 27 Dec 2:21 AM ET, found through the Space page. This is one page, so it shows inner pages can be listed, not that all will be.

**The real gap.** auditors.html, audit.html, the home page and the state audit index were unknown to Google. IndexNow does not cover Google, and we had never sent Google our sitemap.

**Done.** Site ownership confirmed (tag in site/index.html, must stay there), sitemap.xml submitted (124 pages found), listing requested for the home page, auditors, audit, money-map and companies-needing-401k-audit-by-state. Added "this is the original" tags to the four main pages that lacked them. With both labels present Google's test shows no declared original (audit.html, tested live), which is better than pointing at huggingface.co. Google's guide: https://developers.google.com/search/docs/crawling-indexing/canonicalization-troubleshooting

**Read next.** Search Console > Pages (how many are listed) and Performance (which searches show us). Data usually lags a couple of days.
