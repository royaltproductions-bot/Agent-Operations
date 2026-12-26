"""Count paid orders on Xavier's own Stripe payment links (no buyer details, totals only)."""
import json, os, urllib.parse, urllib.request
SK = os.environ["STRIPE_SECRET_KEY"]

def get(path, **p):
    r = urllib.request.Request("https://api.stripe.com/v1" + path + "?" + urllib.parse.urlencode(p, doseq=True),
                               headers={"Authorization": f"Bearer {SK}"})
    return json.load(urllib.request.urlopen(r))

every, after = [], {}
while True:
    page = get("/payment_links", limit=100, **after)
    every += page["data"]
    if not page.get("has_more"): break
    after = {"starting_after": page["data"][-1]["id"]}
links = [pl for pl in every if pl.get("metadata", {}).get("xavier_offer")]
lines, total_n, total_c = [], 0, 0
for pl in links:
    n = c = 0; after = None
    while True:
        p = {"payment_link": pl["id"], "limit": 100, "status": "complete"}
        if after: p["starting_after"] = after
        page = get("/checkout/sessions", **p)
        for s in page["data"]:
            if s.get("payment_status") == "paid":
                n += 1; c += s.get("amount_total") or 0
        if not page.get("has_more"): break
        after = page["data"][-1]["id"]
    total_n += n; total_c += c
    lines.append(f"- {pl['metadata']['xavier_offer']}: {n} paid orders, ${c/100:,.2f} gross")
body = "# Xavier sales (Stripe, Xavier's own links only)\n\n" + "\n".join(lines) + f"\n\nTotal: {total_n} orders, ${total_c/100:,.2f} gross\n"
open("xavier/SALES.md", "w").write(body)
print(body)
