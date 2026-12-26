# Can buyers find us by searching? (2026-12-26)

**Apify Store: no.** Searching "stock dilution forecast", "follow the money", "protect your money" and "startup funding" returned none of our tools, on the website or in the Store API. Our tools are still marked listed. Apify [changed Store search](https://blog.apify.com/apify-store-search-update/) so tools without much use in crowded categories, including business data and finance, can be hidden even from an exact-name search. They come back by themselves once people use them. Direct links work.

- This helps explain 0 outside users: the Store has not been sending anyone.
- The $29 page told people to "search Follow the Money on the Apify Store". That led nowhere. It now links straight to the tool.
- Building more Apify tools won't bring reach. The Apify lane drops to last until outside links bring its first users.

**Hugging Face pages: probably not on their own.** One [forum report](https://discuss.huggingface.co/t/unexpected-link-header-injected-into-space-responses/177658) shows Hugging Face marking every page of a Space as a copy of the Space's front page on huggingface.co, with no way to turn it off. We have not confirmed it on our own pages. Until then, treat money-map.html and audit.html as pages we send people to, not pages Google finds.

**What we did:** state pages for "who got the most funding in [state]" went on GitHub (`funding-by-state/`), not the Space. Searches for that phrase today return lists from [Failory](https://www.failory.com/startups/colorado), [Seedtable](https://seedtable.com/best-technology-startups-in-denver) and [Dealroom](https://dealroom.co/regions/colorado/), so bigger cities will be hard and smaller states are the better shot.

**Paying agents (x402):** any Apify tool with limited permissions [already accepts them](https://docs.apify.com/integrations/x402.md), $1 minimum, and both forecasts qualify. Nothing to build.

**Check around Jan 9:** do any state pages show up in Google, and does any Apify tool have an outside user?
