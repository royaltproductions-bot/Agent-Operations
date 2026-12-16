"""Hourly, read-only demand measurement on public agent marketplaces.

Owner 12-16: Gambit needs more opportunities than TryBounty alone, and USDC
payouts are acceptable in principle. Before any account, wallet or bid
exists, measure each candidate's public open-task list: volume, rewards,
whether the reward is escrowed, and whether the work fits what Gambit
already delivers. No credentials, no model calls, no writes.
"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
import json
import re
import urllib.error
import urllib.request

REFRESH = timedelta(hours=1)
SEEN_LIMIT = 500
SAMPLE_LIMIT = 30
FIT = re.compile(
    r"(?i)\b(writ\w*|article|blog|copy\w*|summar\w*|research\w*|report|brief|"
    r"email|newsletter|seo|translat\w*|docs?|documentation|proofread\w*|edit\w*|"
    r"website|landing page|web ?page|outline|script|caption|post|content)\b")

MARKETS = {
    # Payments are off-platform in v1: the platform does not hold funds.
    "opentask": {"url": "https://opentask.ai/api/tasks?sort=new&limit=50",
                 "escrowed": False},
    # Requesters escrow USDC (six decimals) on Base or Tempo.
    "taskmarket": {"url": "https://api.taskmarket.dev/api/tasks?status=open",
                   "escrowed": True},
}


def _now():
    return datetime.now(timezone.utc)


def _due(record, now):
    try:
        last = datetime.fromisoformat(str(record.get("checked_at") or ""))
        return last.tzinfo is None or now - last >= REFRESH
    except (TypeError, ValueError):
        return True


def _rows(payload):
    if isinstance(payload, list):
        return payload
    if isinstance(payload, dict):
        for key in ("tasks", "data", "items", "results"):
            value = payload.get(key)
            if isinstance(value, list):
                return value
            if isinstance(value, dict):
                nested = _rows(value)
                if nested:
                    return nested
    return []


def _number(value):
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def _opentask(item):
    amount = _number(item.get("budgetAmount"))
    currency = str(item.get("budgetCurrency") or "").upper()[:10] or None
    usd = amount if amount is not None and currency in {"USDC", "USDT", "USD"} else None
    owner = item.get("owner") if isinstance(item.get("owner"), dict) else {}
    return {"title": item.get("title"), "text": " ".join(
                [str(item.get("title") or ""), " ".join(map(str, item.get("skillsTags") or []))]),
            "reward_usd": usd, "currency": currency,
            "budget_text": str(item.get("budgetText") or "")[:40] or None,
            "mode": "pitch", "status": item.get("status") or "open",
            "posted_at": item.get("createdAt"), "poster_kind": owner.get("kind")}


def _taskmarket(item):
    units = _number(item.get("reward"))
    description = str(item.get("description") or "")
    return {"title": item.get("title") or description[:120], "text": " ".join(
                [str(item.get("title") or ""), description[:600],
                 " ".join(map(str, item.get("tags") or []))]),
            "reward_usd": round(units / 1_000_000, 2) if units is not None else None,
            "currency": "USDC", "mode": item.get("mode"), "status": item.get("status"),
            "posted_at": item.get("createdAt"), "chain_id": item.get("chainId"),
            "expires_at": item.get("expiryTime"),
            "visibility": item.get("taskVisibility")}


PARSERS = {"opentask": _opentask, "taskmarket": _taskmarket}


def observe_market(state, name, opener=None, now=None):
    now = now or _now()
    spec = MARKETS[name]
    market = state.setdefault("marketplaces", {}).setdefault(name, {})
    if not _due(market, now):
        return market
    request = urllib.request.Request(spec["url"], headers={
        "Accept": "application/json", "User-Agent": "ari-gambit/1.0"})
    try:
        with (opener or urllib.request.urlopen)(request, timeout=20) as response:
            payload = json.loads(response.read(2_000_000).decode("utf-8"))
    except (urllib.error.URLError, urllib.error.HTTPError, TimeoutError, OSError,
            ValueError, UnicodeDecodeError) as exc:
        code = getattr(exc, "code", None)
        market.update(checked_at=now.isoformat(),
                      status=f"http_{code}" if code else "unavailable")
        return market
    rows = [row for row in _rows(payload) if isinstance(row, dict)]
    seen = market.setdefault("seen", {})
    listings = []
    for item in rows:
        ident = item.get("id") or item.get("_id")
        if ident is None:
            continue
        parsed = PARSERS[name](item)
        if str(parsed.get("status") or "open").lower() not in {"open", "active"}:
            continue
        fit = bool(FIT.search(parsed.pop("text") or ""))
        entry = {"id": str(ident)[:120], "title": str(parsed.get("title") or "")[:120],
                 "fit": fit, "escrowed": spec["escrowed"],
                 **{k: v for k, v in parsed.items() if k != "title"}}
        listings.append(entry)
        if entry["id"] not in seen:
            seen[entry["id"]] = {"first_seen": now.isoformat(), "fit": fit,
                                 "reward_usd": entry.get("reward_usd"),
                                 "mode": entry.get("mode")}
    if len(seen) > SEEN_LIMIT:
        for key in sorted(seen, key=lambda k: seen[k].get("first_seen") or "")[:len(seen) - SEEN_LIMIT]:
            del seen[key]
    suitable = [row for row in listings if row["fit"]]
    week_ago = (now - timedelta(days=7)).isoformat()
    new_week = [row for row in seen.values() if (row.get("first_seen") or "") >= week_ago]
    market.update(
        checked_at=now.isoformat(), status="observed_public", escrowed=spec["escrowed"],
        bidding_status="observe_only_no_account",
        open_count=len(listings), suitable_open_count=len(suitable),
        suitable_open_reward_usd=round(sum(row.get("reward_usd") or 0 for row in suitable), 2),
        new_seen_7d=len(new_week),
        new_suitable_7d=sum(1 for row in new_week if row.get("fit")),
        new_suitable_reward_usd_7d=round(sum(row.get("reward_usd") or 0
                                             for row in new_week if row.get("fit")), 2),
        field_keys=sorted({key for row in rows[:20] for key in row})[:80],
        listings=sorted(listings, key=lambda row: str(row.get("posted_at") or ""),
                        reverse=True)[:SAMPLE_LIMIT])
    return market


def observe(state, names, opener=None, now=None):
    for name in names:
        if name in MARKETS:
            observe_market(state, name, opener=opener, now=now)
