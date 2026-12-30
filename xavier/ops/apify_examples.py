"""Publish example pages for our two Apify forecasts: apify.com/ari_profx/<actor>/examples/<task>.

Other sellers' example pages turn up in web searches, so each one here answers one question a buyer would type.
Apify allows 10 per Actor and bans links or promotion to anything outside Apify, so keep our site out of the text.
Usage (in Actions, workflow xavier-apify-admin, command "examples"): python xavier/ops/apify_examples.py <actor>
Safe to rerun: an example that exists is updated. A task's name is its address, so never rename one.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from apify_admin import actor_id, call

FUNDING = "startup-funding-forecast"
DILUTION = "stock-dilution-forecast"
LINE = {
    FUNDING: "Ranked from 10 years of SEC filings and rebuilt every week. In tests on years it had never seen, 16% to 40% of the top 50 got new funding within 90 days, against about 2% of companies picked at random. $0.20 per company.",
    DILUTION: "Ranked from SEC filings and rebuilt every week. In tests on years it had never seen, 24% to 48% of the top 50 filed to sell new shares within 90 days, against about 4% of small caps picked at random. $0.15 per company. Not advice.",
}
FAQ = {
    FUNDING: [
        ("What does each company in this funding forecast come with?", "Name, industry, city, state, the chance of new funding within 90 days, how many times it filed for funding before, and a link to its SEC filings."),
        ("How sure is the funding forecast?", "Treat it as odds. In tests, 16% to 40% of the top 50 filed for new funding within 90 days. Most companies on any list will not, so work the list from the top."),
        ("How often does the funding forecast change?", "Once a week, on Monday. Running it more often than that returns the same companies."),
        ("Which companies can the funding forecast not see?", "Companies that have never filed a Form D with the SEC. First-time founders and companies that skip the filing will not appear."),
    ],
    DILUTION: [
        ("What does each stock in this dilution forecast come with?", "Company, ticker, industry, the chance it files to sell new shares within 90 days, its share sales in the last two years, and a link to its SEC filings."),
        ("Does a high dilution probability mean the stock will fall?", "No. It is the chance of a new share-sale filing within 90 days, based on companies with the same filing pattern. It is information, not advice."),
        ("How often does the dilution forecast change?", "Once a week, on Monday. Running it more often than that returns the same stocks."),
        ("How is this different from a dilution tracker?", "Trackers report share sales that were already filed. This ranks which companies are likely to file the next one."),
    ],
}
# name: (title, first sentence, search title, search description, input)
EXAMPLES = {
    FUNDING: {
        "biotech-companies-likely-to-get-funding-next": (
            "Biotech companies likely to get funding next", "The US biotech companies most likely to get new private funding in the next 90 days, for anyone who sells to labs or invests in them.",
            "Biotech Companies Likely to Get Funding Next", "Which US biotech companies get funding next? Ranked list for the next 90 days with each company's odds, city and SEC filings. Updated weekly.",
            {"industries": ["Biotechnology"], "maxResults": 10}),
        "california-startups-likely-to-get-funding-next": (
            "California startups likely to get funding next", "The California companies most likely to get new private funding in the next 90 days, so you can call before the news does.",
            "California Startups Likely to Get Funding Next", "Which California startups get funding next? Ranked list for the next 90 days with each company's odds, industry and SEC filings. Updated weekly.",
            {"states": ["CA"], "maxResults": 10}),
        "new-york-startups-likely-to-get-funding-next": (
            "New York startups likely to get funding next", "The New York companies most likely to get new private funding in the next 90 days, so you can call before the news does.",
            "New York Startups Likely to Get Funding Next", "Which New York startups get funding next? Ranked list for the next 90 days with each company's odds, industry and SEC filings. Updated weekly.",
            {"states": ["NY"], "maxResults": 10}),
        "texas-startups-likely-to-get-funding-next": (
            "Texas startups likely to get funding next", "The Texas companies most likely to get new private funding in the next 90 days, so you can call before the news does.",
            "Texas Startups Likely to Get Funding Next", "Which Texas startups get funding next? Ranked list for the next 90 days with each company's odds, industry and SEC filings. Updated weekly.",
            {"states": ["TX"], "maxResults": 10}),
        "health-care-startups-likely-to-get-funding-next": (
            "Health care startups likely to get funding next", "The US health care companies most likely to get new private funding in the next 90 days, for anyone who sells to them or invests in them.",
            "Health Care Startups Likely to Get Funding Next", "Which US health care startups get funding next? Ranked list for the next 90 days with each company's odds, city and SEC filings. Updated weekly.",
            {"industries": ["Health Care"], "maxResults": 10}),
        "predict-startup-funding-rounds-top-25": (
            "Predict startup funding rounds: this week's top 25", "The 25 US companies with the best odds of new private funding in the next 90 days, in every industry and state.",
            "Predict Startup Funding Rounds: This Week's Top 25", "The 25 US startups with the best odds of a new funding round in the next 90 days, from SEC filings. Tested at about 12x a random pick. Updated weekly.",
            {"maxResults": 25}),
    },
    DILUTION: {
        "stocks-likely-to-dilute-next-top-25": (
            "Stocks likely to dilute next: this week's top 25", "The 25 US small caps most likely to file to sell new shares in the next 90 days.",
            "Stocks Likely to Dilute Next: This Week's Top 25", "The 25 US small caps most likely to sell new shares in the next 90 days, from SEC filings. Tested at about 9x a random pick. Updated weekly.",
            {"maxResults": 25}),
        "biotech-stocks-likely-to-dilute-next": (
            "Biotech stocks likely to dilute next", "The US biotech and drug stocks most likely to file to sell new shares in the next 90 days.",
            "Biotech Stocks Likely to Dilute Next", "Which biotech stocks will sell new shares next? Ranked list for the next 90 days with tickers, odds and SEC filings. Updated weekly.",
            {"industries": ["Pharmaceutical", "Biological"], "maxResults": 10}),
        "software-stocks-likely-to-dilute-next": (
            "Software stocks likely to dilute next", "The US small-cap software and computer stocks most likely to file to sell new shares in the next 90 days.",
            "Software Stocks Likely to Dilute Next", "Which small-cap software stocks will sell new shares next? Ranked list for the next 90 days with tickers, odds and SEC filings. Updated weekly.",
            {"industries": ["Software", "Computer"], "maxResults": 10}),
    },
}


def latest(name):
    """This week's picks, so that no example goes live with nothing behind it. Never printed."""
    me = call("GET", "/users/me")["data"]["id"]
    sid = next(s["id"] for s in call("GET", "/key-value-stores?limit=1000")["data"]["items"] if s.get("name") == "xavier-forecast-history")
    prefix = "picks-" if name == FUNDING else "dilution-picks-"
    keys = [k["key"] for k in call("GET", f"/key-value-stores/{sid}/keys?limit=1000")["data"]["items"] if k["key"].startswith(prefix)]
    assert me and keys, "no archived picks"
    return call("GET", f"/key-value-stores/{sid}/records/{max(keys)}")["picks"]


def matches(picks, inp):
    words, states = [w.lower() for w in inp.get("industries", [])], inp.get("states", [])
    return sum((not words or any(w in (p.get("industry") or "").lower() for w in words)) and (not states or p.get("state") in states) for p in picks)


def publish(name):
    aid, picks = actor_id(name), latest(name)
    act = call("GET", f"/acts/{aid}")["data"]["id"]
    have = {t["name"]: t["id"] for t in call("GET", "/actor-tasks?limit=1000")["data"]["items"] if t["actId"] == act}
    for task, (title, first, seo, seo_text, inp) in EXAMPLES[name].items():
        n = matches(picks, inp)
        text = f"{first} {LINE[name]}"
        assert 3 <= len(title) <= 63 and len(text) <= 400 and len(seo) <= 60 and len(seo_text) <= 160, (task, len(title), len(text), len(seo), len(seo_text))
        if n < min(5, inp["maxResults"]):
            print("SKIPPED, too few companies this week:", task, n)
            continue
        if task not in have:
            have[task] = call("POST", "/actor-tasks", {"actId": act, "name": task, "options": {"build": "latest"}, "input": inp})["data"]["id"]
        d = call("PUT", f"/actor-tasks/{have[task]}", {
            "title": title, "description": text, "input": inp, "isPublic": True,
            "publicConfig": {"seoTitle": seo, "seoDescription": seo_text, "inputSchemaFields": list(inp), "datasetView": "picks",
                             "faq": [{"question": q, "answer": a} for q, a in FAQ[name]]}})["data"]
        print("public:", d.get("isPublic"), "| matches this week:", n, f"| https://apify.com/{aid.replace('~', '/')}/examples/{task}")


if __name__ == "__main__":
    publish(sys.argv[1])
