"""Draws "we listed them first": past funding picks that later filed, from xavier/early-hits.json.
Usage from the repo root: python3 xavier/ops/called_it_card.py <out.png>"""
import json, sys
from datetime import date
from PIL import Image, ImageDraw, ImageFont
F='/usr/share/fonts/opentype/inter/'
f=lambda w,s: ImageFont.truetype(F+f'Inter-{w}.otf',s)
fd=lambda w,s: ImageFont.truetype(F+f'InterDisplay-{w}.otf',s)
d=json.load(open('xavier/early-hits.json')); L=sorted((l for l in d['lists'] if l['form']=='D'),key=lambda l:l['asOf'])[0]
WHAT={'Code Metal':'AI that translates and checks code','ProStar Holdings':'Maps buried pipes and cables','Jaguar Health':'Stomach drugs from a rainforest tree','Cycle Labs':'Software testing'}
NAME={'PROSTAR HOLDINGS INC. /BC':'ProStar Holdings'}
rows=sorted(L['companies'],key=lambda c:-float(c['sold'] or 0))
W,H=1200,1500;BG=(8,20,48);WH=(255,255,255);DIM=(160,176,214);G=(60,240,140);Y=(255,206,40)
im=Image.new('RGB',(W,H),BG);x=ImageDraw.Draw(im)
T=lambda a,b,t,ft,c=WH,an='mm':x.text((a,b),t,font=ft,fill=c,anchor=an)
day=lambda s:date.fromisoformat(s).strftime('%b ')+str(int(s[-2:]))
T(60,60,'XAVIER · ARI Operations',f('Bold',30),WH,'lm');T(1140,60,'OUR DEC 19 LIST',f('Bold',28),Y,'rm')
T(600,170,'WE LISTED IT DECEMBER 19.',fd('Black',72));T(600,262,'TWO DAYS LATER:',fd('Black',72))
T(600,400,'$64.7 MILLION',fd('Black',146),G)
T(600,506,'showed up in Code Metal\'s SEC filing.',fd('Bold',42))
T(70,592,'PICK',f('Bold',24),DIM,'lm');T(800,592,'FILED',f('Bold',24),DIM,'rm');T(1130,592,'MONEY SO FAR',f('Bold',24),DIM,'rm')
y=622;h=140
for i,c in enumerate(rows):
    n=NAME.get(c['company'],c['company'].replace(', Inc.',''));v=float(c['sold'])
    x.rounded_rectangle((50,y,1150,y+h-12),18,fill=(20,60,60) if i==0 else (20,36,76),outline=G if i==0 else None,width=4);m=y+(h-12)//2
    T(80,m-22,n,fd('Bold',44),WH,'lm');T(80,m+27,f'{WHAT[n]} · ranked {c["rank"]}',f('Medium',25),DIM,'lm')
    T(800,m,day(c['filed']),f('Bold',36),WH,'rm');T(1122,m,f'${v/1e6:.1f}M',fd('Black',56),G,'rm');y+=h
T(600,1226,f'{L["hits"]} of {L["picks"]} picks filed in the first {L["days"]} days, over the holidays.',fd('Bold',38))
T(600,1280,'The other 196 have until March 19.',fd('Bold',38),Y)
for i,t in enumerate(('Some of this money came in before the filing: companies report it afterward.',
  'Source: SEC Form D filings, Dec 21 to 29, 2026. Not investment advice.')):T(600,1366+i*36,t,f('Medium',25),DIM)
im.save(sys.argv[1])
