"""Draws the post card and link preview for the "Who got more money?" game. Run from the repo root.
PAIRS uses the names in xavier/site/who-got-more.html; amounts come from the Money Map file."""
import json, re
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
F='/usr/share/fonts/opentype/inter/'
def f(w,s): return ImageFont.truetype(F+f'Inter-{w}.otf',s)
def fd(w,s): return ImageFont.truetype(F+f'InterDisplay-{w}.otf',s)
PAIRS=[('The Boring Company','Kalshi'),('Whatnot','Harvey'),('Curaleaf','Precision Neuroscience'),('SendCutSend','Lovable'),('Unrivaled','AMP')]
CO={n:(int(k),w) for k,n,w in re.findall(r'(\d+):\["([^"]+)","([^"]+)"\]',open('xavier/site/who-got-more.html').read())}
D=json.load(open('xavier/site/money-map-2026.json'));T={c['cik']:c['total'] for s in [D,*D['states'].values()] for c in s['top']+s.get('more',[])}
total=sum(T[CO[n][0]] for p in PAIRS for n in p);print([(n,round(T[CO[n][0]]/1e6)) for p in PAIRS for n in p],total)
WH=(255,255,255);N=(255,196,0);DK=(28,19,0);SUB=(190,178,222)
AV=Image.open('xavier/assets/prof-x-avatar.png').convert('RGB')
def av(im,x,y,s):
    m=Image.new('L',(s*4,s*4),0);ImageDraw.Draw(m).ellipse((0,0,s*4-1,s*4-1),fill=255);im.paste(AV.resize((s,s),Image.LANCZOS),(x,y),m.resize((s,s),Image.LANCZOS))
def bg(W,H,glows):
    im=Image.new('RGB',(W,H),(14,9,30));q=Image.new('RGB',(W//4,H//4));d=ImageDraw.Draw(q)
    for x,y,r,c in glows:d.ellipse(((x-r)//4,(y-r)//4,(x+r)//4,(y+r)//4),fill=c)
    return ImageChops.add(im,q.filter(ImageFilter.GaussianBlur(45)).resize((W,H)))
def fit(t,mk,w,s,mx):
    while mk(w,s).getlength(t)>mx:s-=2
    return mk(w,s)
W,H=1200,1500
im=bg(W,H,[(1050,120,300,(90,60,0)),(80,420,300,(60,0,110)),(1100,1400,300,(80,50,0))]);d=ImageDraw.Draw(im)
av(im,60,44,76);d.text((154,82),'XAVIER · ARI Operations',font=f('Bold',30),fill=WH,anchor='lm');d.text((1140,82),'2026',font=f('Bold',28),fill=N,anchor='rm')
h=f'${total/1e9:.0f} BILLION. 5 MATCH-UPS.'
d.rounded_rectangle((60,150,1140,290),28,fill=N);d.text((600,220),h,font=fit(h,fd,'Black',110,1030),fill=DK,anchor='mm')
d.text((600,350),'WHO GOT MORE MONEY?',font=fd('Black',74),fill=WH,anchor='mm')
rh=190;y=420
for a,b in PAIRS:
    for x0,x1,n in ((50,560,a),(640,1150,b)):
        d.rounded_rectangle((x0,y,x1,y+rh-22),24,fill=(30,22,58),outline=(78,62,124),width=3);c=(x0+x1)//2
        d.text((c,y+66),n,font=fit(n,fd,'Black',52,460),fill=WH,anchor='mm');d.text((c,y+120),CO[n][1],font=fit(CO[n][1],f,'Medium',29,460),fill=SUB,anchor='mm')
    d.text((600,y+84),'or',font=fd('Black',40),fill=N,anchor='mm');y+=rh
d.text((600,1412),'New private funding each company reported to the SEC in 2026',font=f('Medium',28),fill=SUB,anchor='mm')
d.text((600,1452),'Ten new match-ups every day, free',font=f('Bold',28),fill=N,anchor='mm')
im.save('xavier/assets/posts/2026-12-28-who-got-more.png')
W,H=1200,630
im=bg(W,H,[(1100,60,260,(90,60,0)),(60,560,260,(60,0,110))]);d=ImageDraw.Draw(im)
av(im,60,44,76);d.text((154,82),'XAVIER · ARI Operations',font=f('Bold',30),fill=WH,anchor='lm')
d.text((60,205),'Who got more money?',font=fd('Black',100),fill=WH,anchor='lm')
for x0,x1,n in ((60,560,'The Boring Company'),(640,1140,'Kalshi')):
    d.rounded_rectangle((x0,295,x1,480),24,fill=(30,22,58),outline=N,width=4);c=(x0+x1)//2
    d.text((c,365),n,font=fit(n,fd,'Black',52,450),fill=WH,anchor='mm');d.text((c,422),CO[n][1],font=f('Medium',28),fill=SUB,anchor='mm')
d.text((600,388),'or',font=fd('Black',42),fill=N,anchor='mm')
d.text((60,555),'Ten real match-ups a day. Free, no signup.',font=f('Medium',36),fill=SUB,anchor='lm')
im.save('xavier/assets/og-who-got-more.png')
