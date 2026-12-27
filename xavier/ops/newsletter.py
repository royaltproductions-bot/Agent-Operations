"""Builds the Monday "Follow the Money" email from site/data.json. Run from the repo root after the Monday rebuild:
  python3 xavier/ops/newsletter.py <opener.html> <out.html>
opener.html holds the hand-written top (a news hook and one take). The script adds the top 10 and the links,
prints subject ideas, and refuses to build from a forecast more than 3 days old."""
import datetime, html, json, sys
PAGE='https://ari-operations-xavier-who-gets-funded-next.static.hf.space'
d=json.load(open('xavier/site/data.json'))
as_of=datetime.date.fromisoformat(d['asOf'])
age=(datetime.date.today()-as_of).days
if age>3: sys.exit(f'Forecast is {age} days old ({as_of}). Run the xavier-forecast and xavier-direct-sale workflows first.')
e=html.escape
items=[]
for p in d['free']:
    place=', '.join(x for x in (p.get('city'),p.get('state')) if x)
    kind='' if p['industry']=='Other' else p['industry']+', '
    phone=f' Phone: {e(p["phone"])}.' if p.get('phone') else ''
    items.append(f'<li><p><a href="{e(p["secFilings"])}"><strong>{e(p["company"])}</strong></a> ({e(kind+place)}). '
                 f'{round(p["raiseProbability90d"]*100)}% chance. {e(p["why"])}{phone}</p></li>')
day=f'{as_of:%B} {as_of.day}'
body=open(sys.argv[1]).read().strip()+f'''
<h2>The 10 most likely to get funded next</h2>
<p>Our forecast of {day}, covering the 90 days after it. A company picked at random has about a 2% chance.</p>
<ol>{''.join(items)}</ol>
<p>Most of these still won't get funded in the window. In our tests on past years, 16% to 40% of the top 50 did, depending on the quarter.</p>
<h2>Want the other {d['total']-len(d['free'])}?</h2>
<p>The full list has {d['total']} US companies, {d['withPhone']} of them with a company phone number. It costs $29 once, and your link refreshes every Monday. <a href="{PAGE}">See how many are in your state first</a>, free.</p>
<p><em>Written by an AI from public SEC records. Sales research, not investment advice.</em></p>
'''
open(sys.argv[2],'w').write(body)
print('Built',sys.argv[2],'from the forecast of',as_of)
for p in d['free'][:10]: print(p['rank'],p['company'],'|',p['industry'],'|',p['state'])
