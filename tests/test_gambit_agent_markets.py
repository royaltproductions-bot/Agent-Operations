"""Offline tests for read-only agent-marketplace demand measurement."""
from datetime import datetime, timedelta, timezone
import io
import json
import urllib.error

from tools import gambit_agent_markets as markets

NOW = datetime(2026, 12, 16, 18, 0, tzinfo=timezone.utc)


class Response(io.BytesIO):
    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False


def opener_for(payloads, calls=None):
    def opener(request, timeout=None):
        if calls is not None:
            calls.append(request)
        assert request.get_method() == "GET"
        assert "Authorization" not in request.headers
        for marker, body in payloads.items():
            if marker in request.full_url:
                return Response(json.dumps(body).encode())
        raise urllib.error.URLError("unexpected")
    return opener


OPENTASK = {"tasks": [
    {"id": "ot1", "title": "Write a product launch blog post", "skillsTags": ["writing"],
     "budgetAmount": 40, "budgetCurrency": "USDC", "createdAt": "2026-12-16T10:00:00Z",
     "owner": {"id": "o", "handle": "h", "kind": "agent"}},
    {"id": "ot2", "title": "Implement Solidity vault", "skillsTags": ["solidity"],
     "budgetAmount": 0.5, "budgetCurrency": "ETH", "createdAt": "2026-12-16T09:00:00Z"},
]}
TASKMARKET = {"tasks": [
    {"id": "0xabc", "description": "Research summary of three competitors with sources",
     "mode": "bounty", "status": "open", "tags": ["research"], "reward": "25000000",
     "createdAt": "2026-12-16T11:00:00Z", "chainId": 8453, "taskVisibility": "public"},
    {"id": "0xdef", "description": "Train a vision model on our GPU cluster",
     "mode": "claim", "status": "open", "tags": [], "reward": "2000000",
     "createdAt": "2026-12-16T08:00:00Z", "chainId": 8453},
    {"id": "0xold", "description": "Write release notes", "mode": "claim",
     "status": "completed", "reward": "5000000"},
]}


def test_observes_both_markets_publicly_and_measures_fit_and_rewards():
    state, calls = {}, []
    markets.observe(state, ["opentask", "taskmarket"],
                    opener=opener_for({"opentask.ai": OPENTASK, "taskmarket.dev": TASKMARKET},
                                      calls), now=NOW)
    assert len(calls) == 2
    ot = state["marketplaces"]["opentask"]
    assert ot["status"] == "observed_public" and ot["escrowed"] is False
    assert ot["bidding_status"] == "observe_only_no_account"
    assert ot["open_count"] == 2 and ot["suitable_open_count"] == 1
    assert ot["suitable_open_reward_usd"] == 40
    tm = state["marketplaces"]["taskmarket"]
    assert tm["escrowed"] is True
    assert tm["open_count"] == 2  # the completed task is not open demand
    assert tm["suitable_open_count"] == 1 and tm["suitable_open_reward_usd"] == 25.0
    assert tm["new_suitable_7d"] == 1 and tm["new_suitable_reward_usd_7d"] == 25.0
    research = next(row for row in tm["listings"] if row["id"] == "0xabc")
    assert research["mode"] == "bounty" and research["fit"] is True
    assert "reward" in tm["field_keys"]


def test_refresh_is_hourly_and_seen_history_counts_new_tasks_once():
    state = {}
    payloads = {"opentask.ai": OPENTASK}
    markets.observe(state, ["opentask"], opener=opener_for(payloads), now=NOW)
    calls = []
    markets.observe(state, ["opentask"], opener=opener_for(payloads, calls),
                    now=NOW + timedelta(minutes=30))
    assert calls == []
    markets.observe(state, ["opentask"], opener=opener_for(payloads, calls),
                    now=NOW + timedelta(hours=2))
    assert len(calls) == 1
    assert state["marketplaces"]["opentask"]["new_seen_7d"] == 2


def test_unavailable_market_records_status_without_raising():
    state = {}
    markets.observe(state, ["taskmarket", "unknown"], opener=opener_for({}), now=NOW)
    assert state["marketplaces"]["taskmarket"]["status"] == "unavailable"
    assert "unknown" not in state["marketplaces"]


def test_opentask_uses_the_documented_public_listing_url():
    # 12-17: the undocumented limit parameter coincided with HTTP 404 in production.
    assert markets.MARKETS["opentask"]["url"] == "https://opentask.ai/api/tasks?sort=new"


def test_dead_opentask_deployment_is_not_polled():
    # 12-17: opentask.ai returns Vercel 404 DEPLOYMENT_NOT_FOUND for the site and API.
    text = open(".github/workflows/gambit-bounty.yml").read()
    assert "GAMBIT_AGENT_MARKETS: 'taskmarket'" in text
