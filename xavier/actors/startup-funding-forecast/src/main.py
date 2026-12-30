"""Startup Funding Forecast: forecast of US companies likely to file a new SEC Form D (raise money) soon.

The weekly forecast is computed offline from 10 years of SEC EDGAR filing history and baked
into this build as data/forecast.json. Each pick is one billed dataset item.
"""
import json
import re
from pathlib import Path

from apify import Actor

DATA = Path(__file__).resolve().parent.parent / "data" / "forecast.json"


def _match(pick: dict, inp: dict) -> bool:
    inds = [s.lower() for s in inp.get("industries") or []]
    # match from the start of a word, so "Technology" does not also return Biotechnology
    if inds and not any(re.search(r"\b" + re.escape(s), (pick.get("industry") or "").lower()) for s in inds):
        return False
    states = [s.upper() for s in inp.get("states") or []]
    if states and (pick.get("state") or "").upper() not in states:
        return False
    if pick.get("raiseProbability90d", 0) < float(inp.get("minProbability") or 0):
        return False
    return True


async def main() -> None:
    async with Actor:
        inp = await Actor.get_input() or {}
        if not DATA.exists():
            await Actor.fail(status_message="Forecast data missing from this build. Please try again later.")
            return
        doc = json.loads(DATA.read_text())
        limit = int(inp.get("maxResults") or 50)
        n = 0
        for pick in doc["picks"]:
            if n >= limit:
                break
            if not _match(pick, inp):
                continue
            await Actor.push_data({**pick, "forecastDate": doc["asOf"], "windowDays": 90})  # billed per item
            n += 1
        await Actor.set_status_message(f"{n} forecast picks as of {doc['asOf']}")
