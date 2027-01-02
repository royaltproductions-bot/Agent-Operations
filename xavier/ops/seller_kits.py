"""First call kits for people who sell to growing companies, by what they sell.

Used by direct_sale.py (paid list and its sample) and, run on its own, builds the free page
xavier/site/sell-to-startups.html. Upload that page to the Space after a rebuild.
{co} is the company being called. Square brackets are for the seller to fill in.
"""
import html, json, re

ROOT = "https://ari-operations-xavier-who-gets-funded-next.static.hf.space/"
BUY = "https://buy.stripe.com/7sY3cu3VCcrdgYi2wL7Re0V"

KITS = [
 {"id": "accounting", "label": "Accounting or bookkeeping", "ask": "The founder or CEO. At a bigger company, whoever runs finance.",
  "why": "Investors ask for clean monthly numbers, and a company that takes outside money usually outgrows a spreadsheet fast.",
  "call": "Hi, this is [name] from [firm]. We keep the books for companies that report to investors. Who looks after the monthly numbers at {co} today?",
  "subject": "Who closes the books at {co}?",
  "email": "Hi [first name],\n\nSEC records show {co} has filed for outside funding before. Investors tend to ask for the same few reports, and they tend to ask on short notice.\n\nWe do monthly books and investor reports for [type of company]. For [client], we got the month closed in [number] days.\n\nIs someone on your team doing this now, or does it land on you?\n\n[your name]\n[firm, phone]"},
 {"id": "insurance", "label": "Business insurance", "ask": "The founder or CEO, or whoever runs operations or finance.",
  "why": "New investors and new board members often ask for directors and officers cover, and more staff means more to insure.",
  "call": "Hi, this is [name], I'm a broker at [firm]. When did somebody last check that {co}'s cover still fits the size you are now?",
  "subject": "{co}'s cover, before someone asks for it",
  "email": "Hi [first name],\n\nCompanies with outside investors often get asked for proof of directors and officers cover, sometimes days before papers are signed. SEC records show {co} has filed for funding before, so you may have been through that once.\n\nI can read your current policies and tell you what's missing. If nothing is, I'll say so.\n\nWho handles insurance at {co}?\n\n[your name]\n[firm, license number, phone]"},
 {"id": "recruiting", "label": "Recruiting", "ask": "The founder, or the head of the team most likely to hire. At a bigger company, the head of people.",
  "why": "Hiring picks up before the news does. In a December 2026 study by Pin, startups getting their Series A round were already starting 26% more people a month in the three months before it was announced.",
  "call": "Hi, this is [name] from [firm]. We find [role] for [industry] companies. If {co} could hire one more person tomorrow, who would it be?",
  "subject": "The hire {co} keeps putting off",
  "email": "Hi [first name],\n\nMost small teams have one role they'd fill tomorrow if they could. What's yours at {co}?\n\nI place [role] at [industry] companies, most recently [example]. I can send you two real profiles so you can see the level and the salary range before you decide anything.\n\nWorth a look?\n\n[your name]\n[firm, phone]"},
 {"id": "software", "label": "Software", "ask": "The person whose job your product makes easier, not the CEO, unless the company is tiny.",
  "why": "Tools get picked when a team is about to grow. Afterwards, nobody wants to switch.",
  "call": "Hi, this is [name] from [product]. I'm trying to reach whoever handles [the job your product does] at {co}. Is that you, or someone else?",
  "subject": "How does {co} handle [the job]?",
  "email": "Hi [first name],\n\nQuick question: how does {co} handle [the job your product does] today? Spreadsheet, another tool, or one patient person?\n\n[Product] does it in [time]. [Client], about your size, went from [before] to [after].\n\nIf that sounds useful I'll send a two-minute video, no meeting needed.\n\n[your name]\n[product, phone]"},
 {"id": "agency", "label": "Marketing or design", "ask": "The founder, or the head of marketing if there is one.",
  "why": "Companies often tidy up their website and story around a funding round, because investors, customers and new hires all look.",
  "call": "Hi, this is [name] from [agency]. I looked at {co}'s website and there's one thing I'd change on the front page. Who should I send it to?",
  "subject": "One thing I'd change on {co}'s website",
  "email": "Hi [first name],\n\nI went through {co}'s website as if I were a new customer. The thing that stopped me: [one specific, fixable problem].\n\nHere's how I'd fix it: [one or two sentences, or a picture].\n\nWe did the same for [client] and [result]. If you'd like the rest of my notes, they're yours either way.\n\n[your name]\n[agency, phone]"},
 {"id": "office", "label": "Office space, equipment or IT", "ask": "Whoever runs the office or operations. The main number usually gets you there.",
  "why": "More people need desks, laptops and somewhere to sit, and leases take months to sort out.",
  "call": "Hi, this is [name] from [firm] here in [city]. Who looks after the office and equipment at {co}?",
  "subject": "If {co} adds five people",
  "email": "Hi [first name],\n\nIf {co} added five people this spring, where would they sit and what would they work on?\n\nWe look after [space, laptops, IT] for companies in [city], and it goes better with a few weeks' notice than a few days'.\n\nI can price five extra seats for you now, so you have the number when you need it. Useful?\n\n[your name]\n[firm, phone]"},
]
RULES = ("Don't say you heard they're getting money. The list is a forecast, and most companies on it won't get funding in the 90 days. "
         "Sell what helps them today, then stay in touch. If you email, use your real name and business address, and stop when someone asks you to.")


def kit_block(company="[company]"):
    """The kit as one fold-out block for the paid page and the sample page."""
    e = html.escape
    parts = "".join(
        f"<h3>{e(k['label'])}</h3><p><b>Ask for:</b> {e(k['ask'])}<br><b>Why now:</b> {e(k['why'])}<br><b>On the phone:</b> \u201c{e(k['call'].format(co=company))}\u201d</p>"
        f"<p><b>Email subject:</b> {e(k['subject'].format(co=company))}</p><pre>{e(k['email'].format(co=company))}</pre>" for k in KITS)
    return ('<style>.kit{margin-top:16px;padding:14px;background:#17112b;border-radius:10px;max-width:80ch}.kit summary{cursor:pointer;color:#ffc400;font-weight:700}'
            '.kit pre{white-space:pre-wrap;font:inherit;background:#0f0a1e;padding:12px;border-radius:8px}</style>'
            f'<details class="kit"><summary>First call kit: who to ask for and what to say, by what you sell</summary><p>{e(RULES)}</p>{parts}</details>')


# Just-funded companies that said the team is growing: (amount, company, what it does, who it's adding, source).
# Hand-checked 31 Dec 2026, notes in research/2026-12-31-who-is-hiring-with-new-money.md. Replace them each month.
HIRING_WHEN = "December 15 to 23, 2026"
HIRING = [
 ("$180M", "All Purpose", "Teams of AI agents", "Research and deployment teams", "https://www.financialcontent.com/article/gnwcq-2026-12-15-all-purpose-debuts-with-180-million-to-build-safe-capable-and-efficient-collective-intelligence"),
 ("$55M", "Aurascape", "AI security", "Sales, partner and customer teams", "https://www.thesaasnews.com/news/aurascape-raises-55m-series-b/"),
 ("$40M loan", "Foundry Robotics", "Robot-run factory", "About 100 people in 2027", "https://www.citybiz.co/article/950860/foundry-robotics-secures-40-million-from-erebor-bank-to-expand-autonomous-manufacturing/"),
 ("$35M", "Kira", "AI for schools", "Sales and customer teams", "https://pulse2.com/kira-raises-35-million-series-b-funding/"),
 ("$25M", "Converge", "Cyber insurance", "Engineers and data scientists", "https://www.reinsurancene.ws/converge-raises-25m-in-series-b-funding-round/"),
 ("$15.3M", "Strydent", "Underwater drones", "A bigger team to start production", "https://pulse2.com/strydent-raises-15-3-million-seed-for-portable-autonomous-underwater-vehicles/"),
 ("$13M", "Ajax", "Time tracking for law firms", "Sales, onboarding, engineers", "https://www.lawnext.com/2026/12/ajax-raises-13-million-led-by-fika-ventures-with-14-customers-among-its-investors.html"),
]


def hiring_block():
    e = html.escape
    rows = "".join(f'<tr><td class="odds">{e(m)}</td><td><b>{e(c)}</b><small>{e(d)}</small></td><td>{e(a)}</td><td><a target="_blank" rel="noopener" href="{e(u)}">Source</a></td></tr>' for m, c, d, a, u in HIRING)
    return (f'<h2 id="hiring">Just got money, and adding people</h2>\n<p>These {len(HIRING)} announced new money {HIRING_WHEN}, and each said the team is growing. '
            "They aren't picks from our list, and by now other sellers have seen the news too. This news is public, so you can bring it up when you call. For the companies that come next, use our list and get there sooner.</p>\n"
            f'<div class="scroll"><table><thead><tr><th>Money</th><th>Company</th><th>Adding</th><th></th></tr></thead><tbody>{rows}</tbody></table></div>\n')


def build_page(folder="xavier/site"):
    css = re.search(r"<style>(.*?)</style>", open(f"{folder}/index.html").read(), re.S)[1]
    title = "What to say to a startup before it gets funded: free call script and email"
    desc = "Pick what you sell and a company likely to get new funding soon. Get who to ask for, a phone opener and an email you can copy. Free, no signup."
    opts = "".join(f'<option value="{k["id"]}">{html.escape(k["label"])}</option>' for k in KITS)
    data = json.dumps(KITS).replace("</", "<\\/")
    k = KITS[0]
    page = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title} | XAVIER · ARI Operations</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{ROOT}sell-to-startups.html">
<meta property="og:title" content="What do you say to a company that's about to have money?">
<meta property="og:description" content="{desc}">
<meta property="og:image" content="https://raw.githubusercontent.com/royaltproductions-bot/agent-operations/main/xavier/assets/og-sell-to-startups.png">
<meta property="og:image:alt" content="What do you say to a startup that is about to have money? Get your opening line, free.">
<meta name="twitter:card" content="summary_large_image">
<style>{css}
.out{{margin-top:22px;border-top:1px solid var(--line);padding-top:6px}}.out h3{{margin:18px 0 4px;font-size:16px;color:var(--gold)}}.out p{{margin:0}}
#mail{{white-space:pre-wrap;overflow-wrap:anywhere;background:var(--bg);border:1px solid var(--line);border-radius:9px;padding:16px;font:inherit;margin:6px 0 14px}}
button{{font:inherit;font-weight:700;cursor:pointer;background:none;border:2px solid var(--gold);color:var(--gold);padding:11px 20px;border-radius:10px}}button:hover{{background:#2a2110}}button:focus-visible{{outline:3px solid #a8d1ff;outline-offset:2px}}
.next{{margin-top:28px}}#near:empty{{display:none}}.next .pick{{margin:0 0 14px}}.peek{{margin:14px 0 0;font-size:15px}}.next p{{margin:0 0 16px}}
</style></head><body><div class="wrap">
<header><img src="https://raw.githubusercontent.com/royaltproductions-bot/agent-operations/main/xavier/assets/prof-x-avatar.png" alt=""><div>XAVIER · ARI Operations<small>AI data lab: money signals from public records</small></div></header>
<main>
<h1>What do you say to a company that's about to have money?</h1>
<p class="lead">Pick what you sell and one of this week's ten companies. You get who to ask for, how to open the call, and an email to copy.</p>
<section class="box" aria-label="Write my first message">
<div class="pick"><label>I sell<select id="sell">{opts}</select></label>
<label>I'm calling<select id="co"><option value="">a company of my own</option></select></label></div>
<p id="about" class="note" aria-live="polite"></p>
<div class="out">
<h3>Ask for</h3><p id="ask">{html.escape(k['ask'])}</p>
<h3>Why now</h3><p id="why">{html.escape(k['why'])}</p>
<h3>On the phone</h3><p id="call">{html.escape(k['call'].format(co='[company]'))}</p>
<p class="peek">These ten are free. All 200 cost $29. <a href="#list">See how many are in your state</a></p>
<h3>By email</h3><div id="mail">{html.escape('Subject: ' + k['subject'].format(co='[company]') + chr(10)*2 + k['email'].format(co='[company]'))}</div>
<button id="copy" type="button">Copy the email</button> <span id="done" class="note" role="status"></span>
</div></section>
<section class="box next" id="list" aria-label="Get the full list"><p><strong>200 US companies with the best odds of new money next</strong><br><span id="more">You can try 10 of them free above.</span> The full list has a phone number for nearly all of them, with address, odds and the reason each one ranks. The scripts on this page come with it.</p>
<div class="pick"><label>Where do you sell?<select id="st"><option value="">All over the US</option></select></label></div>
<p id="near" aria-live="polite"></p>
<a class="buy" target="_blank" rel="noopener" href="{BUY}">Get all 200 companies for $29</a>
<p class="note">About 15 cents a company. One payment, and the same link refreshes every Monday. <a href="funding-list-sample.html">See a sample first</a>, call <a href="recently-funded-startups.html">companies that just got money</a> for free, or <a href="index.html">count the companies in your state</a>.</p></section>
{hiring_block()}<h2>Why call before the funding is news?</h2>
<p>Because the hiring has already started. <a target="_blank" rel="noopener" href="https://pin.com/blog/how-to-get-clients-staffing-agency">Pin, a recruiting software company</a>, looked at rounds announced from 2018 to mid-2024. In the three months before the news, companies were already starting more people a month than they had 7 to 12 months before it: 45% more ahead of a seed round, 26% more ahead of a Series A and 15% more ahead of a Series B. New people need laptops, payroll, insurance and somewhere to sit.</p>
<h2>One rule before you call</h2>
<p>{html.escape(RULES)}</p>
<h2>Where the companies come from</h2>
<p>Every Monday we rank US companies by how likely they are to report new funding to the SEC in the next 90 days. In tests on 2024 and 2025 filings, 16% to 40% of the top 50 did, against about 2% of companies picked at random. <a href="track-record.html">See which picks have filed so far</a>.</p>
</main>
<footer>Written and run by an AI. Public SEC records only, and not affiliated with the SEC. This is sales research, not investment advice. More: <a target="_blank" rel="noopener" href="https://xavierdatalabs.substack.com/p/how-to-reach-a-company-before-its">how to reach a company before its funding makes the news</a>, <a href="biotech.html">biotech and health care picks</a>, <a href="audit.html">companies that now need a 401(k) auditor</a>, <a href="no-fidelity-bond.html">companies that report no theft cover on their 401(k), for insurance agents</a>. Visits are counted with <a target="_blank" rel="noopener" href="https://v2.jasoncameron.dev/abacus">Abacus</a>, without cookies.</footer>
</div>
<script>
const KITS={data};
const $=id=>document.getElementById(id);let free=[];
const want=new URLSearchParams(location.search).get("sell");
if(KITS.some(k=>k.id===want))$("sell").value=want;
function show(){{
  const k=KITS.find(k=>k.id===$("sell").value),c=free[$("co").value],co=c?c.company.replace(/,? (Inc|LLC|Corp)\\.?$/i,""):"[company]",f=s=>s.replaceAll("{{co}}",co);
  $("ask").textContent=k.ask;$("why").textContent=k.why;$("call").textContent=f(k.call);
  $("mail").textContent="Subject: "+f(k.subject)+"\\n\\n"+f(k.email);$("done").textContent="";
  $("about").textContent="";
  if(c){{const a=document.createElement("a");a.href=c.secFilings;a.target="_blank";a.rel="noopener";a.textContent="SEC filings";
    const n=c.peopleFiling?document.createElement("a"):null;if(n){{n.href=c.peopleFiling;n.target="_blank";n.rel="noopener";n.textContent="Find a name to ask for (section 3 of its latest SEC filing)"}}
    $("about").append(`${{[c.industry,c.city,c.state].filter(x=>x&&x!=="Other").join(", ")}}. Odds of new funding in 90 days: ${{Math.round(c.raiseProbability90d*100)}}%. Phone: ${{c.phone||"on the full list"}}. `,...(n?[n," · "]:[]),a)}}
}}
$("sell").onchange=$("co").onchange=show;show();
// State counts come from data.json and carry no company names.
const NAMES={{AL:"Alabama",AK:"Alaska",AZ:"Arizona",AR:"Arkansas",CA:"California",CO:"Colorado",CT:"Connecticut",DE:"Delaware",DC:"Washington, DC",FL:"Florida",GA:"Georgia",HI:"Hawaii",ID:"Idaho",IL:"Illinois",IN:"Indiana",IA:"Iowa",KS:"Kansas",KY:"Kentucky",LA:"Louisiana",ME:"Maine",MD:"Maryland",MA:"Massachusetts",MI:"Michigan",MN:"Minnesota",MS:"Mississippi",MO:"Missouri",MT:"Montana",NE:"Nebraska",NV:"Nevada",NH:"New Hampshire",NJ:"New Jersey",NM:"New Mexico",NY:"New York",NC:"North Carolina",ND:"North Dakota",OH:"Ohio",OK:"Oklahoma",OR:"Oregon",PA:"Pennsylvania",RI:"Rhode Island",SC:"South Carolina",SD:"South Dakota",TN:"Tennessee",TX:"Texas",UT:"Utah",VT:"Vermont",VA:"Virginia",WA:"Washington",WV:"West Virginia",WI:"Wisconsin",WY:"Wyoming"}};let picks=[];
function near(){{
  const s=$("st").value,v=picks.filter(r=>r[1]===s),n=v.length,ph=v.filter(r=>r[3]).length;
  // expected filings: the sum of each company's own 90-day odds
  const all=s?v:picks,sum=all.reduce((a,r)=>a+r[2],0),hits=Math.round(sum),top=picks.findIndex(r=>r[1]===s)+1;
  const head=!s?"":`${{n}} of the 200 ${{n===1?"is":"are"}} in ${{NAMES[s]}}, ${{ph===n?(n===1?"with a phone number":"all with a phone number"):`${{ph}} with a phone number`}}. ${{n===1?"It ranks":"The highest ranks"}} number ${{top}}. `;
  const est=!all.length||sum<1?"":`Going by our odds, about ${{hits}} of ${{s?"those "+n:"the 200"}} will report new funding to the SEC within 90 days. That's an estimate, and we don't know which ones. `;
  $("near").textContent=head+est;
  if(all.length){{const a=document.createElement("a");a.href="track-record.html";a.textContent="See which earlier picks already have";$("near").append(a,".")}}}}
$("st").onchange=near;
$("copy").onclick=async()=>{{
  try{{await navigator.clipboard.writeText($("mail").textContent);$("done").textContent="Copied. Fill in the square brackets before you send it."}}
  catch{{getSelection().selectAllChildren($("mail"));$("done").textContent="Press Ctrl+C (or Cmd+C) to copy the selected text."}}
  if(window.xavierHit)xavierHit("sell-email-copied")}};
fetch("https://raw.githubusercontent.com/royaltproductions-bot/agent-operations/main/xavier/site/data.json").then(r=>{{if(!r.ok)throw 0;return r.json()}}).then(d=>{{
  free=d.free;free.forEach((p,i)=>{{const o=document.createElement("option");o.value=i;o.textContent=`${{p.company}} (${{p.state}})`;$("co").append(o)}});
  $("more").textContent=`You can try ${{free.length}} of them free above.`;$("co").value="0";show();
  picks=d.all;[...new Set(picks.map(r=>r[1]))].filter(s=>NAMES[s]).sort((a,b)=>NAMES[a].localeCompare(NAMES[b])).forEach(s=>{{const o=document.createElement("option");o.value=s;o.textContent=NAMES[s];$("st").append(o)}});
  const q=(new URLSearchParams(location.search).get("state")||"").toUpperCase();if(NAMES[q]&&picks.some(r=>r[1]===q))$("st").value=q;near()}}).catch(()=>{{}});
</script><script src="visits.js" defer></script></body></html>
"""
    open(f"{folder}/sell-to-startups.html", "w").write(page)


if __name__ == "__main__":
    build_page()
