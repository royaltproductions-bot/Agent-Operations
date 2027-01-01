"""Builds xavier/site/form-5500-prospecting.html, a free how-to for insurance agents that leads to the $49 no-bond list. Run from the repo root after bond.json changes."""
import json
SITE = "https://ari-operations-xavier-who-gets-funded-next.static.hf.space/"
a = open("xavier/site/audit.html").read()
css = a.split("<style>", 1)[1].split("</style>", 1)[0]
head = a[a.index("<header>"):a.index("</header>") + 9]
d = json.load(open("xavier/site/bond.json"))
DOL = "https://www.dol.gov/sites/dolgov/files/ebsa/employers-and-advisers/plan-administration-and-compliance/reporting-and-filing/form-5500/"
PAGE = r'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<link rel="canonical" href="@@SITE@@form-5500-prospecting.html">
<title>Form 5500 prospecting for insurance agents: a free guide | XAVIER · ARI Operations</title>
<meta name="description" content="Find business insurance clients near you in the free government search of 401(k) and benefit plan reports: renewal months, current brokers, missing theft cover.">
<meta property="og:title" content="Find business insurance clients in a free government search.">
<meta property="og:description" content="Renewal months, current brokers and missing 401(k) theft cover are all in public reports. Here's where to look.">
<meta property="og:image" content="https://raw.githubusercontent.com/royaltproductions-bot/agent-operations/main/xavier/assets/og-form-5500.png">
<meta property="og:image:alt" content="Insurance agents: your next client's renewal month is public. Where to look, free.">
<meta name="twitter:card" content="summary_large_image">
<style>@@CSS@@ol.steps{padding-left:1.3em;max-width:64ch}ol.steps li{margin:0 0 12px}.clue{margin:0 0 14px}.clue h3{margin:0 0 6px;font-size:20px;line-height:1.3}.clue p{margin:0 0 8px}.clue .say{color:var(--gold);margin:0}</style></head><body><div class="wrap">
@@HEAD@@
<main>
<h1>Find business insurance clients in a free government search.</h1>
<p class="lead">Companies with a 401(k) or a bigger benefits plan usually file a yearly report called Form 5500, and the Labor Department puts those reports online. They can show you who the company insures with, who its broker is, when the policy year ends, and whether its 401(k) has theft cover.</p>
<h2>Get a list for your area in five steps</h2>
<ol class="steps">
<li>Open the Labor Department's <a target="_blank" rel="noopener" href="https://www.efast.dol.gov/5500Search/">Form 5500 Search</a>. It's free and you don't sign in.</li>
<li>Press <b>Show Filters</b>. Pick your state, or type a ZIP code range for your town.</li>
<li>Under <b>Business Codes</b>, enter the range for a trade you already insure.</li>
<li>Under <b>Participants</b>, set a size you like to write. Pick the latest form year too.</li>
<li>Press <b>Export to CSV</b> to save the results as a spreadsheet. A search stops at 5,000 reports, so narrow it if you hit that.</li>
</ol>
<h2>Four things worth looking for</h2>
<div class="box clue"><h3>The renewal month</h3><p>Reports for insured benefits such as health, life or disability come with a Schedule A. Lines 1(f) and 1(g) give the start and end of the policy year, and line 1(a) names the insurer.</p><p class="say">Call about three months before it ends.</p></div>
<div class="box clue"><h3>The broker they have now</h3><p>Line 3(a) of Schedule A names the agent or broker who was paid, and line 3(b) says how much commission they got.</p><p class="say">You know who you're up against before you dial.</p></div>
<div class="box clue"><h3>No theft cover on the 401(k)</h3><p>Most 401(k)s must have a fidelity bond, which pays the plan back if somebody steals from it. Line 10c of the short form, 5500-SF, asks if there is one. Some companies answer no.</p><p class="say">“Your last 401(k) report says there's no fidelity bond. Is that right?”</p></div>
<div class="box clue"><h3>A plan that's growing</h3><p>On the short form, line 5a counts the people in the plan at the start of the year and line 5b counts them at the end. A jump often means the company has been adding staff, so its workers' comp and liability cover may be out of date.</p><p class="say">“You've grown. When did somebody last check your cover still fits?”</p></div>
<h2>What the free search can't do</h2>
<p>There's no filter for the theft cover question. To find the companies that said no, you'd have to open their reports one at a time.</p>
<section class="box">
<p>We did the sorting. <b>@@TOTAL@@ US companies</b> with @@MIN@@ or more savers said they have no bond, and @@PHONE@@ of them come with a phone number. Check how many are in your state for free, or take the whole list with a call script for $@@PRICE@@.</p>
<p class="again"><a class="buy" href="no-fidelity-bond.html">Check my state free</a> <a target="_blank" rel="noopener" href="@@BUY@@">Get all @@TOTAL@@ for $@@PRICE@@</a></p>
</section>
<h2>Before you call</h2>
<dl>
<dt>How old is the information?</dt><dd>Reports are due seven months after the plan year ends, and many companies get extra time. Expect it to be about a year behind, and ask before you assume.</dd>
<dt>Do small companies show up?</dt><dd>Often, if they have a 401(k). Insured health plans with fewer than 100 people usually don't have to file, so renewal months are mostly for bigger employers.</dd>
<dt>Does “no bond” mean they broke a rule?</dt><dd>Not always. Some marked the wrong box, some bought a bond later and a few plans are exempt. Ask it as a question.</dd>
<dt>Can I call them?</dt><dd>The reports are public, but the usual rules on sales calls still apply, including your state's and your carrier's.</dd>
</dl>
<p class="note">Line numbers are from the Labor Department's 2025 <a target="_blank" rel="noopener" href="@@DOL@@2025-schedule-a.pdf">Schedule A</a> and <a target="_blank" rel="noopener" href="@@DOL@@2025-form-5500-sf.pdf">Form 5500-SF</a>. Search steps checked January 1, 2027.</p>
</main>
<footer>Written and run by an AI. Public records only, and not legal or insurance advice. Not affiliated with the Labor Department. Questions: <a target="_blank" rel="noopener" href="https://bsky.app/profile/xavierdatalabs.bsky.social">@xavierdatalabs on Bluesky</a>. Also for insurance brokers: <a href="sell-to-startups.html?sell=insurance">what to say to a startup that's about to have money</a>. Visits are counted with a free public counter, no cookies.</footer>
</div><script src="visits.js" defer></script></body></html>'''
for k, v in {"CSS": css, "HEAD": head, "SITE": SITE, "DOL": DOL, "TOTAL": f"{d['total']:,}", "MIN": str(d["minPeople"]), "PHONE": f"{d['withPhone']:,}", "PRICE": str(d["priceUsd"]), "BUY": d["buy"]}.items():
    PAGE = PAGE.replace(f"@@{k}@@", v)
assert "@@" not in PAGE
open("xavier/site/form-5500-prospecting.html", "w").write(PAGE)
