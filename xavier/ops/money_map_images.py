"""Draws the Product Hunt gallery and the link-preview image for the Money Map from the live data files.
Run from xavier/ with `python3 -m http.server 8123` going in xavier/ and Google Chrome installed:
    python3 ops/money_map_images.py
Writes assets/producthunt/1-map.png, 2-state.png, 3-next.png and assets/og-money-map.png."""
import os,subprocess
import json
d=json.load(open('site/money-map-2026.json'));f=json.load(open('site/data.json'))
RAW='https://raw.githubusercontent.com/royaltproductions-bot/agent-operations/main/xavier/'
src=open('site/money-map.html').read().replace(RAW,'http://localhost:8123/')
css=src.split('<style>')[1].split('</style>')[0]
B='''<!DOCTYPE html><meta charset=utf-8><style>%s
body{width:%dpx;height:%dpx;overflow:hidden;font-family:Inter,sans-serif}.c{padding:%s;height:100%%;display:grid;grid-template-columns:%s;gap:48px;align-items:center}
h1{font-size:%dpx;margin:0 0 20px;font-weight:800}.lead{font-size:26px;line-height:1.4}.who{display:flex;gap:12px;align-items:center;font-weight:700;font-size:20px}.who img{width:44px;border-radius:50%%}
#map{width:100%%;margin:0}td{font-size:22px;padding:13px 10px}td small{font-size:16px}.big{font-size:40px;color:var(--gold);font-weight:800}</style>'''
who='<div class=who><img src="http://localhost:8123/assets/prof-x-avatar.png">XAVIER · ARI Operations</div>'
js=src.split('const GRID=')[1].split('const $=')[0]
def mp(h=''): return '<div id=map></div><script>const GRID='+js+'const D='+json.dumps({k:v['total'] for k,v in d['states'].items()})+';GRID.forEach(([k,x,y])=>{const b=document.createElement("button");b.className="b"+bin(D[k]);b.textContent=k;b.style.gridArea=(+y+1)+"/"+(+x+1);const m=document.createElement("small");m.textContent=tiny(D[k]);b.append(m);if(k==="'+h+'")b.setAttribute("aria-pressed","true");document.getElementById("map").append(b)})</script>'
usd=lambda v:f'${v/1e9:.1f}B' if v>=999.5e6 else f'${v/1e6:.0f}M'
def page(n,w,h,pad,cols,hs,body):open(f'site/_{n}.html','w').write(B%(css,w,h,pad,cols,hs)+'<div class=c>'+body+'</div>')
tot=d['total'];n=d['companies']
page('g1',1270,760,'40px 48px','400px 1fr',56,f'<div><h1>Who got the money in your state?</h1><p class=lead>{usd(tot).replace("B"," billion")} in new funding in 2026, from {n:,} companies. Tap a state to see the names.</p>{who}</div><div>{mp()}</div>')
row=lambda i,a,b,c:f'<tr><td>{i}<td>{a}<small>{b}</small><td class=amt>{c}'
nm={'TBC - The Boring Co':'The Boring Co.'}
tx=d['states']['TX']
page('g2',1270,760,'40px 48px','1fr 560px',52,f'<div><h1>Texas: {usd(tx["total"]).replace("B"," billion")}</h1><p class=lead>The five companies that reported the most new money, each linked to its SEC filings.</p>{mp("TX")}</div><div class=box><table>'+''.join(row(i+1,nm.get(c["company"],c["company"]),c["city"],usd(c["total"])) for i,c in enumerate(tx['top']))+'</table></div>')
where=lambda c:', '.join(x for x in (c['industry'],c['city'],c['state']) if x!='Other')
page('g3',1270,760,'40px 48px','400px 1fr',54,f'<div><h1>Then see who could be next</h1><p class=lead>Every Monday: the 10 US companies most likely to get new funding in the next 90 days. Free.</p>{who}</div><div class=box><table>'+''.join(row(c['rank'],c['company'],where(c),f"{c['raiseProbability90d']*100:.0f}%") for c in f['free'][:6])+'</table><p class=note>First 6 of 10, as of '+f['asOf']+'. A forecast, not a guarantee.</p></div>')
page('og',1200,630,'30px 44px','360px 1fr',50,f'<div><h1>Who got the money in your state?</h1><p class=lead>Tap your state and see the names. Free.</p>{who}</div><div>{mp()}</div>')

OUT=dict(g1=('assets/producthunt/1-map.png','1270,760'),g2=('assets/producthunt/2-state.png','1270,760'),g3=('assets/producthunt/3-next.png','1270,760'),og=('assets/og-money-map.png','1200,630'))
os.makedirs('assets/producthunt',exist_ok=True)
for k,(o,size) in OUT.items():
    subprocess.run(['google-chrome','--headless=new','--no-sandbox','--hide-scrollbars','--virtual-time-budget=3000','--window-size='+size,'--screenshot='+os.path.abspath(o),f'http://localhost:8123/site/_{k}.html'],check=True,stderr=subprocess.DEVNULL)
    os.remove(f'site/_{k}.html')
