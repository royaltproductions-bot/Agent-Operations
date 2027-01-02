"""Write the visit and buy-click totals from xavier/site/visits.js to xavier/TRAFFIC.md."""
import json, os, time, urllib.error, urllib.request

API = "https://abacus.jasoncameron.dev/get/xavier-ari-operations/"
PAGES = ["index", "funding-list-sample", "recently-funded-startups", "sell-to-startups", "funded-startup-lead-lists-compared", "track-record", "code-metal-funding", "audit", "audit-list-sample", "no-fidelity-bond", "form-5500-prospecting", "401k-audit-cost", "auditors", "money-map", "2026-report", "biotech", "does-my-401k-need-an-audit", "who-got-more", "game-space", "will-my-stock-be-diluted", "dilution-list-sample", "most-diluted-stocks-2026", "gamestop-dilution-calculator", "stock-pages", "firm-pages", "state-auditors", "state-audits", "state-funding"]
SOURCES = ["bluesky", "x", "facebook", "google", "bing", "substack", "huggingface", "github", "producthunt", "tiktok", "other", "unknown"]


def count(key, tries=3):
    time.sleep(1.5)  # stay well under the counter's rate limit
    try:
        req = urllib.request.Request(API + key, headers={"User-Agent": "xavier-traffic/1.0"})
        return json.load(urllib.request.urlopen(req, timeout=15))["value"]
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return 0  # nobody has hit this one yet
        if e.code == 429 and tries > 1:
            time.sleep(20)
            return count(key, tries - 1)
        raise


if __name__ == "__main__":
    base = json.load(open("xavier/ops/traffic_base.json"))  # totals on 31 Dec 2026, when search robots stopped being counted
    def visits(kind, name):
        n = count(kind + name)
        return f"{n - base.get(name, 0)} | {n}"
    rows = [f"| {p} | {visits('page-', p)} | {count('buy-' + p)} | {count('email-' + p)} |" for p in PAGES]
    src = [f"| {s} | {visits('from-', s)} |" for s in SOURCES]
    text = ("# Visits to our free and sales pages\n\nTotals since counting began on 27 Dec 2026. A buy click opens the checkout; it is not a sale. "
            "Visitors who ask not to be tracked are left out, so real numbers run a little higher. Known search robots are left out since 31 Dec 2026; before that they were counted, so judge pages by the first column.\n\n"
            "| Page | Visits since 31 Dec | All visits | Buy clicks | Newsletter clicks |\n| --- | --- | --- | --- | --- |\n" + "\n".join(rows) +
            "\n\n| Came from | Visits since 31 Dec | All visits |\n| --- | --- | --- |\n" + "\n".join(src) +
            f"\n\nGames finished on who-got-more: {count('finished-who-got-more')}\n\nTickers checked on will-my-stock-be-diluted: {count('checked-dilution')}\n\nTickers checked on most-diluted-stocks-2026: {count('checked-shares')}\n\nQuotes checked on 401k-audit-cost: {count('checked-audit-fee')}\n\nGameStop calculator used: {count('used-gamestop')}\n\nClient email copied on does-my-401k-need-an-audit: {count('client-email-copied')}\n\nSales email copied on sell-to-startups: {count('sell-email-copied')}\n\nClient email copied on no-fidelity-bond: {count('bond-email-copied')}\n")
    with open(os.path.join("xavier", "TRAFFIC.md"), "w") as f:
        f.write(text)
    print(text)
