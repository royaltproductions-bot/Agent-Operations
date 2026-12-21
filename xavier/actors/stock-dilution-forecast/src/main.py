"""Stock Dilution Forecast: US small caps most likely to sell new shares in the next 90 days.

The weekly forecast is computed offline from SEC EDGAR filing history and baked into this
build as data/forecast.json. Each pick is one billed dataset item. Data, not investment advice.
"""
import json
from pathlib import Path

from apify import Actor

DATA = Path(__file__).resolve().parent.parent / "data" / "forecast.json"


def _match(p: dict, inp: dict) -> bool:
    tick = {t.strip().upper() for t in inp.get("tickers") or [] if t.strip()}
    if tick and not tick & {t.upper() for t in (p.get("tickers") or "").split(",") if t}:
        return False
    inds = [s.lower() for s in inp.get("industries") or []]
    if inds and not any(s in (p.get("industry") or "").lower() for s in inds):
        return False
    if inp.get("onlyListed", True) and not p.get("tickers"):
        return False
    return p.get("dilutionProbability90d", 0) >= float(inp.get("minProbability") or 0)


async def main() -> None:
    async with Actor:
        inp = await Actor.get_input() or {}
        if not DATA.exists():
            await Actor.fail(status_message="Forecast data missing from this build. Please try again later.")
            return
        doc = json.loads(DATA.read_text())
        limit = int(inp.get("maxResults") or 50)
        n = 0
        for p in doc["picks"]:
            if n >= limit:
                break
            if _match(p, inp):
                await Actor.push_data({**p, "forecastDate": doc["asOf"], "windowDays": 90})  # billed per item
                n += 1
        await Actor.set_status_message(f"{n} dilution forecast picks as of {doc['asOf']}")
