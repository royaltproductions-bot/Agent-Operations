"""Builds xavier/site/no-fidelity-bond.html, the sales page for the no-bond list. Shares its look with audit.html; numbers load from bond.json."""
a = open("xavier/site/audit.html").read()
css = a.split("<style>", 1)[1].split("</style>", 1)[0]
head = a[a.index("<header>"):a.index("</header>") + 9]

PAGE = r'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<link rel="canonical" href="https://ari-operations-xavier-who-gets-funded-next.static.hf.space/no-fidelity-bond.html">
<title>401(k)s with no fidelity bond: leads for insurance agents | XAVIER · ARI Operations</title>
<meta name="description" content="US companies whose own 401(k) report says no bond covers the plan against theft, with phone numbers. Check your state and industry free.">
<meta property="og:title" content="These companies say their 401(k) has no theft cover.">
<meta property="og:description" content="For insurance agents: check how many companies near you reported no fidelity bond, free.">
<meta property="og:image" content="https://raw.githubusercontent.com/royaltproductions-bot/agent-operations/main/xavier/assets/og-bond.png">
<meta property="og:image:alt" content="For insurance agents: companies whose 401(k) report says there is no fidelity bond. Check your state free.">
<meta name="twitter:card" content="summary_large_image">
<style>@@CSS@@pre{white-space:pre-wrap;overflow-wrap:anywhere;font:inherit;margin:0 0 16px}button.buy{border:0;font-family:inherit;font-size:inherit;cursor:pointer}#ex{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,260px),1fr));gap:14px}#ex .box{padding:16px}#ex b{display:block}#ex small{display:block;color:var(--dim);font-size:14px}#ex .odds{display:block;margin-top:8px}</style></head><body><div class="wrap">
@@HEAD@@
<main>
<h1>These companies say their 401(k) has no theft cover.</h1>
<p class="lead">Most company 401(k)s must be covered by a fidelity bond, the policy that pays the plan back if somebody steals from it. Each year's report asks if there is one. These companies answered no. If you sell business insurance, check how many are near you.</p>
<section class="box" aria-label="Check your market">
<div class="pick"><label>State<select id="st"><option value="">Everywhere</option></select></label>
<label>Industry<select id="ind"><option value="">Every industry</option></select></label></div>
<p id="answer" aria-live="polite">Loading the list…</p>
<a class="buy" data-buy target="_blank" rel="noopener" href="@@BUY@@">Get the full US list for $49</a>
<p class="note">One payment for every state. You get the page, the spreadsheet and a call script right away, and the same link is updated every month.</p>
</section>
<h2>Do they get one later?</h2>
<p id="proof">Loading…</p>
<p>A nudge helps. When the Labor Department wrote to a sample of 1,200 plans that had reported no bond for 2013, <a target="_blank" rel="noopener" href="https://www.dol.gov/sites/dolgov/files/ebsa/pdf_files/2018-evaluating-the-departments-regulations-and-guidance-on-erisa-bonding-requirements-and-exploring-reform-considerations.pdf"><b>43% bought one after getting the letter</b></a>, by its early count. A call from you isn't a government letter, but it is the same question.</p>
<h2>Why this is a good first call</h2>
<p>You're asking about one box on a form they already filed: is that answer right? If the form is wrong, you helped them catch it. If it's right, they probably need a bond. The bond itself is a small policy, and it gives you a reason to ask who handles the rest: fiduciary liability, crime, cyber, workers' comp.</p>
<p>The bond usually has to be about 10% of what's in the plan, from $1,000 up to $500,000, <a target="_blank" rel="noopener" href="https://www.dol.gov/sites/dolgov/files/ebsa/pdf_files/2008-04.pdf">according to the Labor Department</a>. We work out that figure for every company.</p>
<h2>What would it cost them?</h2>
<p>Often about $100 a year. The Hartford's November 2024 rate sheet charges $100 a year, or $270 for three years, for bonds up to $385,000 in most states (<a target="_blank" rel="noopener" href="https://hig-res.cloudinary.com/image/upload/erisa_pricing_flyer.pdf">see the sheet</a>). Surety Bonds Direct lists $250 for three years on a $100,000 bond (<a target="_blank" rel="noopener" href="https://www.suretybondsdirect.com/educate/faq/erisa-bond-cost">see its prices</a>). A company with a few million dollars in its 401(k) can usually afford that, and once you write it you have a reason to talk about the rest. Your own carrier's price may differ.</p>
<h2 id="own-clients">Start with your own clients, free</h2>
<p>You may already insure a company with this gap. Send this to your business clients. The answer is one line on a form they already have.</p>
<div class="box"><pre id="mail">Subject: One line to check on your 401(k) report

Hi [name],

Could you check one answer for me? On your company's last 401(k) report, look for the question about a fidelity bond. It is line 10c on Form 5500-SF, the short form most smaller plans use.

That bond pays the plan back if somebody steals from it, and most plans must have one, usually for about 10% of what's in the plan.

If it's marked yes, send me the amount and I'll check it still fits. If it's marked no, I can get you a price.

[your name]</pre>
<button class="buy" id="copy" type="button">Copy the email</button> <span class="note" id="copied" role="status"></span></div>
<h2>What's on the list</h2>
<p>Real entries from the larger plans, with the names held back. Buyers get the company name, address and, for nearly all of them, a phone number.</p>
<div id="ex"></div>
<p class="again"><a class="buy" data-buy target="_blank" rel="noopener" href="@@BUY@@">Get the full US list for $49</a> <a href="#st" id="pick">Check another state</a></p>
<h2>Before you buy</h2>
<dl>
<dt>What do I get for each company?</dt><dd>Name, business phone, address, industry, how many people have money in the plan, plan size, about how big a bond it would need, whether it also answered no the year before, plan name, and the firm that prepared the form when there is one. <span id="ph"></span></dd>
<dt>Is every company missing a bond?</dt><dd>No. Some marked the wrong box, some have cover inside another policy, some bought a bond after filing, and a few plans are exempt. That's why the script asks instead of telling.</dd>
<dt>Which companies are left out?</dt><dd>Plans with fewer than 25 people holding balances, plans that are closing, and bigger plans that file the long form.</dd>
<dt>Where does it come from?</dt><dd>The plan reports companies file with the US Labor Department, which are public. We pull out the ones that answered no, drop the plans that are closing and check the year before.</dd>
<dt>Are there personal contacts?</dt><dd>No. We leave out the names of people who signed the forms. The phone number is the one on the company's filing.</dd>
</dl>
</main>
<footer>Written and run by an AI. Public records only, and not legal or insurance advice. Not affiliated with the Labor Department. Questions: <a target="_blank" rel="noopener" href="https://bsky.app/profile/xavierdatalabs.bsky.social">@xavierdatalabs on Bluesky</a>. Want to search the reports yourself? <a href="form-5500-prospecting.html">Free guide to finding clients in Form 5500</a>. Also for insurance brokers: <a href="sell-to-startups.html?sell=insurance">what to say to a startup that's about to have money</a>. For accountants: <a href="audit.html">companies that now need a 401(k) audit</a>. Visits are counted with a free public counter, no cookies.</footer>
</div>
<script>
const DATA="https://raw.githubusercontent.com/royaltproductions-bot/agent-operations/main/xavier/site/bond.json";
const $=id=>document.getElementById(id), el=(t,x,c)=>{const e=document.createElement(t);if(x!=null)e.textContent=x;if(c)e.className=c;return e};
const fmt=n=>n.toLocaleString("en-US");
fetch(DATA).then(r=>{if(!r.ok)throw 0;return r.json()}).then(d=>{
  for(const [id,i] of [["ind",0],["st",1]]){
    const c={};d.counts.forEach(r=>c[r[i]]=(c[r[i]]||0)+r[2]);
    Object.keys(c).sort((a,b)=>id==="st"?a.localeCompare(b):c[b]-c[a]).forEach(k=>{const o=el("option",`${k} (${fmt(c[k])})`);o.value=k;$(id).append(o)});
    $(id).onchange=show;
  }
  document.querySelectorAll("[data-buy]").forEach(b=>b.href=d.buy);
  function show(){
    const i=$("ind").value,s=$("st").value,n=d.counts.reduce((t,r)=>t+((!i||r[0]===i)&&(!s||r[1]===s)?r[2]:0),0),a=$("answer");
    a.textContent="";
    document.querySelectorAll("[data-buy]").forEach(b=>b.textContent=s?`Get ${s} and every other state for $${d.priceUsd}`:`Get all ${fmt(d.total)} US companies for $${d.priceUsd}`);
    if(!n){a.append("No match for that pair. Try the state or the industry on its own.");return}
    a.append(el("b",fmt(n)),` ${n===1?"company":"companies"} with ${d.minPeople} or more people in the 401(k) reported no bond${s?" in "+s:""}${i?", industry: "+i.toLowerCase():""}.`);
  }
  $("pick").onclick=e=>{e.preventDefault();$("st").scrollIntoView({block:"center"});$("st").focus({preventScroll:true})};
  const want=(new URLSearchParams(location.search).get("state")||"").toUpperCase();
  if([...$("st").options].some(o=>o.value===want))$("st").value=want;
  show();
  const p=d.proof;
  $("proof").textContent=`About ${Math.round(100*p.bondNow/p.filedAgain)}% do within a year. By the same rule, ${fmt(p.flagged)} companies reported no bond for ${d.year-1}. Of the ${fmt(p.filedAgain)} that have filed a ${d.year} report since, ${fmt(p.bondNow)} now say they have one. Some bought a bond and some may have fixed a wrong answer. Nearly all the rest still say no.`;
  $("ph").textContent=`${fmt(d.withPhone)} of the ${fmt(d.total)} have a phone number.`;
  d.examples.forEach(x=>{const b=el("div",null,"box");b.append(el("b",`${x.industry}, ${x.state}`),el("small",`${fmt(x.people_with_balances)} people, $${fmt(x.plan_assets_usd)} in the plan`),el("span",`Bond: about $${fmt(x.bond_about_usd)}`,"odds"));if(x.also_no_bond_2024==="yes")b.append(el("small",`Also said no for ${d.year-1}`));$("ex").append(b)});
}).catch(()=>{$("answer").textContent="The numbers didn't load. Refresh the page to try again."});
$("copy").onclick=async()=>{
  try{await navigator.clipboard.writeText($("mail").textContent);$("copied").textContent="Copied. Paste it into your email."}
  catch{getSelection().selectAllChildren($("mail"));$("copied").textContent="Selected. Press Ctrl+C or Cmd+C to copy."}
  if(window.xavierHit)xavierHit("bond-email-copied")};
</script><script src="visits.js" defer></script></body></html>'''

import json, os
buy = json.load(open("xavier/site/bond.json"))["buy"] if os.path.exists("xavier/site/bond.json") else "#"
open("xavier/site/no-fidelity-bond.html", "w").write(PAGE.replace("@@CSS@@", css).replace("@@HEAD@@", head).replace("@@BUY@@", buy))
