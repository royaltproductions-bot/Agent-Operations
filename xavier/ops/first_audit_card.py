# Draws the header image for the "first 401(k) audit" article from site/audit.json. Run from the repo root.
import json
from collections import Counter
exec(open('xavier/ops/news_cards.py').read().split('# A: table')[0])
D=json.load(open('xavier/site/audit.json'));C=Counter()
for ind,st,n in D['counts']:C[ind]+=n
N=(255,196,0);SUB=(200,190,225);W,H=1200,800
im=bg(W,H,(26,16,54),(10,6,24),[(1050,120,260,(90,60,0)),(80,700,260,(60,0,110))]);d=ImageDraw.Draw(im)
av(im,60,40,70);d.text((146,75),'XAVIER · ARI Operations',font=f('Bold',30),fill=WH,anchor='lm')
d.text((60,185),f"{D['total']:,} companies",font=fd('Black',104),fill=N,anchor='lm')
d.text((60,280),'just outgrew the no-audit rule',font=fd('Black',66),fill=WH,anchor='lm')
top=C.most_common(5);x0,x1=470,1040
for i,(k,n) in enumerate(top):
    y=385+i*72
    d.text((60,y),k,font=f('Bold',34),fill=WH,anchor='lm')
    d.rounded_rectangle((x0,y-22,x0+int((x1-x0)*n/top[0][1]),y+22),8,fill=N)
    d.text((1140,y),str(n),font=fd('Black',42),fill=WH,anchor='rm')
d.text((60,755),'401(k) plans past 120 people with balances. Source: reports filed with the US Labor Department',font=f('Medium',23),fill=SUB,anchor='lm')
im.save(O+'2026-12-30-first-401k-audit.png')
