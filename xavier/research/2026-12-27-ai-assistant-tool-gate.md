# Should the lab offer its data as a tool inside AI assistants? (27 Dec 2026)

Idea: a free connector (MCP server) so people can ask Claude or ChatGPT "who just got funded in Texas?" and get our data, with a link to the paid lists.

**Decision: don't build it now.**
- Funding data is crowded. One search returned well over 5 near-identical connectors: three SEC Form D ones on Apify, plus fundingdata.com, fundedthisweek, SEC Funding Tracker, raising.fi, Octagon, FundzWatch and Crunchbase's own. That fails the 5-competitor gate.
- 401(k) data has at least two already (5500mcp on mcpbundles.com, @pipeworx/mcp-form5500). Neither search result mentions flagging companies that just crossed the audit line; their tools were not opened.
- Hosting: Hugging Face now marks Gradio and Docker Spaces "Paid" for our account (seen on the new Space page), so only static pages are free there.

# What is one 401(k) audit worth to an accounting firm?
- Gusto: "typically range from $5,000 to $15,000 or more for larger plans" (https://gusto.com/resources/glossary/401k-plan-audit.md)
- Human Interest: $10,000 to $15,000+ a year (https://humaninterest.com/learn/articles/what-you-need-to-know-about-the-irs-annual-401k-audit-requirement/)
- Used on the audit list page, credited to Gusto. No public price for a comparable lead list turned up in one search.
