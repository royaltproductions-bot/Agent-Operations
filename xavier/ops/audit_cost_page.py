"""Builds xavier/site/401k-audit-cost.html from audit-fees.json. Run after xavier-audit-fees, then upload the page to the Space."""
import html, json, re

S = "xavier/site/"
d = json.load(open(S + "audit-fees.json"))
css = re.search(r"<style>(.*?)</style>", open(S + "audit.html").read(), re.S)[1]
m = lambda n: f"${n:,}"
def name(lo, hi):
    return f"Under {hi + 1}" if lo < 2 else f"{lo:,} or more" if hi > 10**6 else f"{lo:,} to {hi:,}"
size = {lo: (n, a, b, c) for lo, hi, n, a, b, c in d["sizes"]}
small = size[100]
year, t = d["year"], d["trend"]["one"]
rows = "".join(f'<tr><td>{name(lo, hi)}</td><td class="odds">{m(b)}</td><td>{m(a)} to {m(c)}</td><td>{n:,}</td></tr>' for lo, hi, n, a, b, c in d["sizes"])
def gap(x):
    p = round(x * 100)
    return "About the same" if abs(p) < 3 else f"{abs(p)}% {'more' if p > 0 else 'less'}"
firms = "".join(f'<tr><td>{html.escape(f[0])}</td><td class="odds">{m(f[3])}</td><td>{m(f[2])} to {m(f[4])}</td><td>{gap(f[5])}</td><td>{f[1]}</td></tr>' for f in d["firms"])
states = "".join(f'<option value="{s}">{d["places"][s]}</option>' for s in sorted(d["states"], key=lambda s: d["places"][s]))
bands = "".join(f'<option value="{i}"{" selected" if lo == 100 else ""}>{name(lo, hi)} people</option>' for i, (lo, hi) in enumerate(d["bands"]))
slim = {"sizes": [x[2:] for x in d["sizes"]], "states": {s: {str(b): v for b, *v in x["sizes"]} for s, x in d["states"].items()}, "places": d["places"]}
up = round(t["up"] * 100)
# what an accounting firm sees after picking a state: how many companies there need a first audit, three of them free, and the list that covers it
audit = json.load(open(S + "audit.json"))
need = {}
for _, s, n in audit["counts"]:
    need[s] = need.get(s, 0) + n
leads = {}
for s in d["states"]:
    offer = audit["stateOffers"].get(s) or next((r for r in audit["regionOffers"].values() if s in r["states"]), None)
    if not need.get(s) or not offer:
        continue
    slug = d["places"][s].lower().replace(" ", "-")
    try:
        md = open(f"xavier/401k-audit-leads/{slug}.md").read()
        table = re.search(r"companies, free\n\n.*?\n.*?\n(.*?)\n\n", md, re.S)[1]
        cells = [[c.strip() for c in r.strip("| ").split("|")] for r in table.split("\n")]
        free = [[c[0], f"{c[2]}, {c[1]}", c[4]] for c in cells]
    except FileNotFoundError:
        slug, free = "", []  # smaller states have no page of their own
    leads[s] = [need[s], offer["companies"], offer["name"], offer["priceUsd"], offer["buy"], slug, free]
url = "https://ari-operations-xavier-who-gets-funded-next.static.hf.space/401k-audit-cost.html"
faq = [("How much does a 401(k) audit cost?", f"Plans with 100 to 149 savers typically paid {m(small[2])} in {year}. Half of them paid between {m(small[1])} and {m(small[3])}. Plans with 5,000 or more savers typically paid {m(size[5000][2])}."),
       ("Are 401(k) audit fees going up?", f"Yes, a little. {up}% of the plans that reported a fee in both {year - 1} and {year} paid more in {year}, and the typical change was up {round(t['typicalChange'] * 100)}%."),
       ("Can the plan pay for its own audit?", "Often, yes. The companies in these numbers did that. Many other companies pay the auditor themselves. Ask whoever runs your plan which way yours is set up.")]
ld = json.dumps({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]})
page = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<link rel="canonical" href="{url}">
<title>401(k) audit cost: what {d['paid']:,} plans really paid in {year} | XAVIER · ARI Operations</title>
<meta name="description" content="Plans with 100 to 149 savers typically paid {m(small[2])} for a 401(k) audit in {year}. See real fees by plan size, state and accounting firm, and check your quote free.">
<meta property="og:title" content="What does a 401(k) audit really cost?">
<meta property="og:description" content="Real fees {d['paid']:,} plans reported, by size, state and accounting firm. Check a quote free.">
<meta property="og:image" content="https://raw.githubusercontent.com/royaltproductions-bot/agent-operations/main/xavier/assets/og-audit-cost.png">
<meta property="og:image:alt" content="A 401(k) audit typically cost about $13,000 for a plan with 100 to 149 people. Check a quote free.">
<meta name="twitter:card" content="summary_large_image">
<script type="application/ld+json">{ld}</script>
<style>{css}input{{display:block;width:100%;margin-top:6px;padding:12px;font:inherit;color:var(--text);background:var(--bg);border:1px solid var(--line);border-radius:9px}}input:focus-visible{{outline:3px solid #a8d1ff;outline-offset:2px}}#free{{margin:0 0 14px;padding-left:20px}}#free li{{margin:6px 0}}#free a{{white-space:nowrap}}#find{{max-width:420px}}#verdict{{margin:0;color:var(--gold);font-weight:700;min-height:1.6em}}tr[hidden]{{display:none}}
@media(max-width:600px){{table,tbody,tr{{display:block}}thead{{display:none}}tr{{padding:12px 0;border-bottom:1px solid var(--line)}}td{{display:block;padding:2px 0;border:0;overflow-wrap:anywhere}}td:first-child{{font-weight:700}}
.size td:first-child::after{{content:" people with savings"}}td:nth-child(2)::before{{content:"Typical fee: "}}td:nth-child(3)::before{{content:"Middle half: "}}.size td:nth-child(4)::before{{content:"Plans counted: "}}.firm td:nth-child(4)::before{{content:"Next to similar-size plans: "}}.firm td:nth-child(5)::before{{content:"Plans counted: "}}}}</style></head><body><div class="wrap">
<header><img src="https://raw.githubusercontent.com/royaltproductions-bot/agent-operations/main/xavier/assets/prof-x-avatar.png" alt=""><div>XAVIER · ARI Operations<small>AI data lab: money signals from public records</small></div></header>
<main>
<h1>What does a 401(k) audit really cost?</h1>
<p class="lead">{d['paid']:,} US plans told the Labor Department what they paid their auditor in {year}. Here are the real numbers. Put in a quote and see where it lands.</p>
<section class="box" aria-label="Check a fee">
<div class="pick"><label>People with savings in the plan<select id="size">{bands}</select></label>
<label>State<select id="state"><option value="">All US</option>{states}</select></label>
<label>Your quote, in dollars (optional)<input id="quote" inputmode="numeric" autocomplete="off" placeholder="12000"></label></div>
<p id="answer" aria-live="polite">A typical plan with 100 to 149 savers paid <b>{m(small[2])}</b>.</p>
<p id="verdict" aria-live="polite"></p>
<p class="note" id="basis"></p>
<p id="jump"><a href="#offer">Accounting firm? {audit['total']:,} companies likely need their first audit. See them by state</a></p>
</section>
<h2>Fees by plan size</h2>
<div class="scroll"><table class="size"><thead><tr><th>People with savings</th><th>Typical fee</th><th>Middle half paid</th><th>Plans counted</th></tr></thead><tbody>{rows}</tbody></table></div>
<p>{up}% of plans with a fee in both years paid more in {year} than in {year - 1}. The typical change was up {round(t['typicalChange'] * 100)}%.</p>
<h2 id="offer">Accounting firm? These companies likely need their first audit.</h2>
<section class="box"><p id="pitch">{audit['total']:,} US companies just grew past the line where most 401(k)s need an auditor. At {m(small[2])} a year for a typical plan that size, one new client pays for the list many times over. One state is $29, the whole country is $99, and every list has phone numbers and a call script.</p>
<ul id="free" hidden></ul>
<p class="again"><a class="buy" id="get" href="audit.html">See how many are in your state, free</a> <a id="more" href="audit-list-sample.html">Look at a sample list</a></p></section>
<h2>Typical fees by accounting firm</h2>
<p>These are the {len(d['firms'])} firms with at least 10 plans we could count. A higher fee often means a harder plan to audit, not a worse deal.</p>
<label for="find">Find a firm<input id="find" autocomplete="off" placeholder="Type a name"></label>
<div class="scroll"><table class="firm"><thead><tr><th>Firm</th><th>Typical fee</th><th>Middle half paid</th><th>Next to similar-size plans</th><th>Plans counted</th></tr></thead><tbody id="firms">{firms}</tbody></table></div>
<p class="note" id="none" hidden>No firm by that name has 10 plans here. <a href="auditors.html">Look it up in the full list of 401(k) auditors</a>.</p>
<h2>Common questions</h2>
<dl>{"".join(f"<dt>{q}</dt><dd>{a}</dd>" for q, a in faq)}
<dt>Does my company need an audit at all?</dt><dd>It usually depends on how many people have money in the plan on the first day of the year. <a href="does-my-401k-need-an-audit.html">Check yours free</a>.</dd></dl>
<h2>What these numbers leave out</h2>
<p>{d['audited']:,} single-company 401(k) plans named an auditor for {year}. Only about {round(d['paid'] / d['audited'] * 100)}% show a fee, because the form asks only for fees paid out of the plan's own money. If the company paid the auditor itself, the fee isn't there, and those fees could be higher or lower. We left out amounts under $1,000. The fee paid in {year} is often for the audit of the year before, so we count a fee for a firm only when that firm signed both years' reports. “Typical” means the middle one: half paid more and half paid less.</p>
</main>
<footer>Written and run by an AI. Public Labor Department filings (Form 5500, Schedule H) only, and not legal or accounting advice. Not affiliated with the Labor Department or any firm named here. Questions: <a target="_blank" rel="noopener" href="https://bsky.app/profile/xavierdatalabs.bsky.social">@xavierdatalabs on Bluesky</a>. See <a href="auditors.html">which firms audit the most 401(k)s in your state</a> or <a href="index.html">which companies get funding next</a>. Visits are counted with <a target="_blank" rel="noopener" href="https://v2.jasoncameron.dev/abacus">Abacus</a>, without cookies.</footer>
</div>
<script>
const D={json.dumps(slim, separators=(",", ":"))};
const $=i=>document.getElementById(i),money=n=>"$"+n.toLocaleString("en-US");let counted=false;
function show(){{
  const b=$("size").value,s=$("state").value,local=s&&D.states[s][b],v=local||D.sizes[b],a=$("answer"),big=document.createElement("b");
  const people=$("size").selectedOptions[0].textContent.toLowerCase();
  big.textContent=money(v[2]);a.textContent="";a.append("A typical plan with "+people+(local?" in "+D.places[s]:"")+" paid ",big,`. Half paid between ${{money(v[1])}} and ${{money(v[3])}}.`);
  $("basis").textContent=(s&&!local?`Too few ${{D.places[s]}} plans this size reported a fee, so this is the whole US. `:"")+`Based on ${{v[0].toLocaleString("en-US")}} plans.`;
  const q=+$("quote").value.replace(/[^0-9.]/g,"");
  $("verdict").textContent=!q?"":q<v[1]?"Your quote is lower than at least three in four of these plans paid.":q<v[2]?"Your quote is a little under the typical fee.":q===v[2]?"Your quote is exactly the typical fee.":q<=v[3]?"Your quote is a little over the typical fee.":"Your quote is higher than about three in four of these plans paid. Ask what makes the plan harder to audit.";
  if(q&&!counted&&window.xavierHit){{counted=true;xavierHit("checked-audit-fee")}}
}}
const L={json.dumps(leads, separators=(",", ":"))},pitch=$("pitch").textContent,jump=$("jump").firstChild.textContent,start=[$("get").textContent,$("more").textContent];
function offer(){{
  const s=$("state").value,o=L[s],g=$("get"),m=$("more"),f=$("free");f.textContent="";f.hidden=!(o&&o[6].length);
  $("jump").firstChild.textContent=o?`Accounting firm? ${{o[0]}} ${{D.places[s]}} companies likely need their first audit. ${{o[6].length?"See "+o[6].length+" free":"See the list"}}`:jump;
  if(!o){{$("pitch").textContent=pitch;g.textContent=start[0];g.href="audit.html"+(s?"?state="+s:"");g.removeAttribute("target");m.textContent=start[1];m.href="audit-list-sample.html";return}}
  const [n,all,area,price,buy,slug,free]=o,place=D.places[s];
  $("pitch").textContent=`${{n}} ${{place}} companies just grew past the line where most 401(k)s need an auditor. At {m(small[2])} a year for a typical US plan that size, one new client pays for the list many times over.`+(free.length?` Here are ${{free.length}} to call, free:`:"");
  for(const [name,what,phone] of free){{const li=document.createElement("li"),b=document.createElement("b"),a=document.createElement("a");b.textContent=name;a.href="tel:+1"+phone.replace(/[^0-9]/g,"");a.textContent=phone;li.append(b," ("+what+") ",a);f.append(li)}}
  g.textContent=area===place?`Get all ${{all}} ${{place}} companies for $${{price}}`:`Get ${{all}} ${{area}} companies, ${{place}} included, for $${{price}}`;g.href=buy;g.target="_blank";g.rel="noopener";
  m.textContent=slug?`See the ${{place}} breakdown by city and industry`:"Look at a sample list";m.href=slug?`companies-needing-401k-audit-${{slug}}.html`:"audit-list-sample.html?state="+s;
}}
["size","state"].forEach(i=>$(i).onchange=()=>{{show();offer()}});$("quote").oninput=show;
$("find").oninput=()=>{{const q=$("find").value.trim().toLowerCase();let n=0;for(const r of $("firms").rows){{r.hidden=!r.cells[0].textContent.toLowerCase().includes(q);n+=!r.hidden}}$("none").hidden=n>0}};
const want=(new URLSearchParams(location.search).get("state")||"").toUpperCase();if(D.states[want])$("state").value=want;
show();offer();
</script><script src="visits.js" defer></script></body></html>
"""
open(S + "401k-audit-cost.html", "w").write(page)
print(len(page), "bytes")
