"""Xavier's Apify admin tasks, run from GitHub Actions with APIFY_TOKEN.

Usage: python xavier/ops/apify_admin.py <command> <actor-name>
  test     - run the actor with default input and print a summary (no secrets printed)
  list     - set Store listing: public, categories, pay-per-event price
  status   - print the actor's public/pricing state and recent run stats
"""
import json
import os
import sys
import time
import urllib.request

API = "https://api.apify.com/v2"
TOKEN = os.environ["APIFY_TOKEN"]

LISTINGS = {
    "stock-dilution-forecast": {
        "categories": ["BUSINESS", "AI"],
        "title": "Protect Your Money: Stock Dilution Forecast",
        "description": "Dilution quietly takes money from shareholders. The only dilution FORECAST on Apify: US small caps most likely to sell new shares in the next 90 days, from SEC filings. Backtested at ~9x a random pick. Updated weekly.",
        "seoTitle": "Stock Dilution Forecast - Small Caps Likely to Dilute Next",
        "seoDescription": "Dilution trackers show past share sales. This ranks the 200 US small caps most likely to sell new shares in the next 90 days. Check a ticker for $0.15.",
        "testInput": {"maxResults": 5},
    },
    "startup-funding-forecast": {
        "categories": ["LEAD_GENERATION", "BUSINESS"],
        "title": "Follow the Money: Next Startups to Get Funding",
        "description": "Follow the money before it lands. The only funding FORECAST on Apify: US companies most likely to get new funding in the next 90 days, from 10 years of SEC filings. Backtested at ~12x a random pick. Updated weekly.",
        "seoTitle": "Startup Funding Forecast - Companies Likely to Get Funded Next",
        "seoDescription": "Find the companies most likely to get new funding in the next 90 days, before it is announced. Forecast from 10 years of SEC filings, backtested at ~12x random.",
        "testInput": {"maxResults": 5},
    },
    "sec-form-d-funding-leads": {
        "categories": ["LEAD_GENERATION", "BUSINESS"],
        "seoTitle": "Recently Funded Companies Scraper - SEC Form D Funding Leads",
        "seoDescription": "Find US companies that just raised money from SEC Form D filings: amount raised, industry, location, executives and a lead score. Funds filtered out.",
        "pricePerLeadUsd": 0.01,
        "testInput": {"daysBack": 3, "maxResults": 10, "contactEmail": "test-run@example.com"},
    },
}


def call(method, path, body=None):
    req = urllib.request.Request(API + path, method=method, data=json.dumps(body).encode() if body is not None else None,
                                 headers={"Authorization": f"Bearer {TOKEN}", "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            return json.loads(r.read() or b"{}")
    except urllib.error.HTTPError as e:
        print(f"{method} {path} -> HTTP {e.code}: {e.read()[:500].decode(errors='replace')}")
        raise


def actor_id(name):
    me = call("GET", "/users/me")["data"]["username"]
    return f"{me}~{name}"


def test(name):
    aid = actor_id(name)
    run = call("POST", f"/acts/{aid}/runs?waitForFinish=240", LISTINGS[name]["testInput"])["data"]
    while run["status"] in ("READY", "RUNNING"):
        time.sleep(10)
        run = call("GET", f"/actor-runs/{run['id']}")["data"]
    items = call("GET", f"/datasets/{run['defaultDatasetId']}/items?clean=1&limit=10")
    items = items if isinstance(items, list) else items.get("data", [])
    print(f"run {run['id']}: {run['status']} | {run.get('statusMessage')} | items={len(items)}")
    for it in items[:5]:
        print(f"  {it.get('leadScore')} | {it.get('companyName')} | {it.get('industryGroup')} | {it.get('state')} | {it.get('totalAmountSoldUsd')}")
    if run["status"] != "SUCCEEDED" or not items:
        sys.exit(1)


def list_(name):
    aid = actor_id(name)
    cfg = LISTINGS[name]
    body = {
        "isPublic": True,
        "categories": cfg["categories"],
        "seoTitle": cfg["seoTitle"],
        "seoDescription": cfg["seoDescription"],
    }
    for k in ("title", "description"):
        if k in cfg:
            body[k] = cfg[k]
    d = call("PUT", f"/acts/{aid}", body)["data"]
    print("isPublic:", d.get("isPublic"), "| pricing:", json.dumps(d.get("pricingInfos", [])[-1:])[:300])


def status(name):
    d = call("GET", f"/acts/{actor_id(name)}")["data"]
    print("isPublic:", d.get("isPublic"), "| stats:", json.dumps(d.get("stats", {}))[:300])
    print("pricing:", json.dumps(d.get("pricingInfos", [])[-1:])[:300])


if __name__ == "__main__":
    cmd, name = sys.argv[1], sys.argv[2]
    {"test": test, "list": list_, "status": status}[cmd](name)
