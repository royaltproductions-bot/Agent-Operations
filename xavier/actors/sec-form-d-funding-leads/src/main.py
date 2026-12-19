"""Apify entry point: SEC Form D Funding Leads."""
import asyncio
import datetime as dt

from apify import Actor

from . import formd


async def main() -> None:
    async with Actor:
        opts = await Actor.get_input() or {}
        days = max(1, min(int(opts.get("daysBack", 7)), 90))
        max_results = max(1, int(opts.get("maxResults", 100)))
        end = dt.date.today()
        start = end - dt.timedelta(days=days)
        # SEC fair-access policy requires a User-Agent with a contact email.
        contact = (opts.get("contactEmail") or "").strip()
        if "@" not in contact:
            await Actor.fail(status_message="Please enter your contact email. SEC requires automated requests to identify who is asking.")
            return
        client = formd.SecClient(f"FormDFundingLeads {contact}")
        keyword = (opts.get("keyword") or "").strip()

        Actor.log.info(f"Scanning Form D filings {start} to {end}" + (f" matching '{keyword}'" if keyword else ""))
        kept = scanned = 0
        loop = asyncio.get_running_loop()
        for hit in formd.search_filings(client, start, end, query=keyword, max_hits=max(500, max_results * 8)):
            scanned += 1
            try:
                rec = await loop.run_in_executor(None, formd.build_lead, client, hit)
            except Exception as e:  # one bad filing must not kill the run
                Actor.log.warning(f"Skipped {hit.get('_id')}: {e}")
                continue
            if not formd.passes(rec, opts):
                continue
            await Actor.push_data(rec)  # billed per dataset item (pay-per-event default)
            kept += 1
            if kept >= max_results:
                break
        Actor.log.info(f"Done: scanned {scanned} filings, returned {kept} leads.")
        await Actor.set_status_message(f"{kept} funding leads from {scanned} Form D filings ({start} to {end}).")
