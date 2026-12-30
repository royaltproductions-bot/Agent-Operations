# Google lists our main pages, but not the state pages (30 Dec 2026)

Checked by hand in Search Console, one page at a time:

| Page | On Google? |
| --- | --- |
| auditors.html, most-diluted-stocks-2026.html, 2026-report.html, companies-needing-401k-audit-by-state.html | Yes |
| audit.html, money-map.html | Yes (seen in earlier runs) |
| does-my-401k-need-an-audit.html | No: read 28 Dec, not listed. Asked again in the last run |
| companies-needing-401k-audit-texas.html, ...-california.html, nxtt-stock-dilution-2026.html | No: unknown to Google |

Performance report: 1 showing in search results so far (money-map.html), 0 clicks. It covers 27 and 28 Dec only.

**What it means.** Getting listed is no longer the block for the main pages. Being shown for real searches is.
The unknown state pages had no link from any main page except through a by-state index, so audit.html, auditors.html and
money-map.html now link all 115 of them (ops/state_links.py; every link answered live).

**Limit.** The daily quota for listing requests was used up at 9 PM ET. Ask for Texas, California, Florida and New York first,
because each has its own $29 checkout.

**Where accountants gather.** One search: the AICPA's Employee Benefit Plan Audit Quality Center is a membership for firms that do
these audits, and it offers a "firm members" download (https://www.aicpa-cima.com/resources/download/ebpaqc-firm-members).
Not opened. Useful only for knowing who the buyers are: we don't cold-email without the owner's OK.
