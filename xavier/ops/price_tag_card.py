"""Draws "same startup, same year, new price tag": startups whose value jumped most between two 2026 funding rounds.
Usage from the repo root: python3 xavier/ops/price_tag_card.py <out.png>
Hand-picked from press reports, not a complete ranking. Sources: Bloomberg and Dealroom (Baseten), AI Weekly/TechCrunch (Exa),
GCN (Cognition), SiliconANGLE and GlobeNewswire (Nominal), Temporal and The Next Web, TechCrunch (Mach), FourWeekMBA (Ramp)."""
import sys
from PIL import Image, ImageDraw, ImageFont
F='/usr/share/fonts/opentype/inter/'
f=lambda w,s: ImageFont.truetype(F+f'Inter-{w}.otf',s)
fd=lambda w,s: ImageFont.truetype(F+f'InterDisplay-{w}.otf',s)
ROWS=[('Baseten','Runs AI for other companies','$5B','Jan','$30B*','Dec',6.0),
('Exa','Web search built for AI agents','$2.2B','May','$7B','Dec',7/2.2),
('Cognition','Makes Devin, the AI coder','$26B','May','$78B','Dec',3.0),
('Nominal','Tests rockets, drones and cars','$1B','Mar','$3B','Nov',3.0),
('Temporal','Keeps AI agents from crashing','$5B','Feb','$12.6B','Sep',12.55/5),
('Mach Industries','Military drones and weapons','$1.8B','Jun','$3.7B','Sep',3.7/1.8),
('Ramp','Company cards and expenses','$44B','Jun','$78B','Dec',78/44)]
W,H=1200,1500;BG=(6,10,40);WH=(255,255,255);DIM=(165,178,225);G=(60,255,150);Y=(255,214,64)
im=Image.new('RGB',(W,H),BG);x=ImageDraw.Draw(im)
def T(a,b,t,w,s,c=WH,an='mm',d=False,mx=1100):
    ft=(fd if d else f)(w,s)
    while x.textlength(t,font=ft)>mx: s-=1;ft=(fd if d else f)(w,s)
    x.text((a,b),t,font=ft,fill=c,anchor=an)
T(60,58,'XAVIER · ARI Operations','Bold',30,an='lm');T(1140,58,'STARTUP PRICES, 2026','Bold',28,Y,'rm')
T(600,170,'$5 BILLION IN JANUARY.','Black',86,d=True)
T(600,284,'$30 BILLION BY DECEMBER.','Black',86,G,d=True)
T(600,378,'Seven startups whose price tag took off this year','Bold',40)
y=430;h=136
for n,what,a,am,b,bm,m in ROWS:
    x.rounded_rectangle((50,y,1150,y+h-12),18,fill=(16,24,72));c=y+(h-12)//2
    T(80,c-20,n,'Bold',42,an='lm',d=True,mx=400);T(80,c+28,what,'Medium',25,DIM,'lm',mx=410)
    T(580,c-14,a,'Bold',44,DIM,d=True,mx=130);T(580,c+32,am,'Medium',24,DIM)
    x.line((665,c-14,722,c-14),fill=Y,width=6);x.polygon([(722,c-28),(746,c-14),(722,c)],fill=Y)
    T(845,c-14,b,'Black',54,WH,d=True,mx=175);T(845,c+32,bm,'Medium',24,DIM)
    T(1125,c,f'{m:.1f}x'.replace('.0x','x'),'Black',66,G,'rm',d=True,mx=170);y+=h
T(600,1412,'*Baseten sold shares at $26B and $30B in the same round. Picked from press reports; not a full list.','Medium',24,DIM)
T(600,1450,'Sources: Bloomberg, TechCrunch, Dealroom, GCN, SiliconANGLE, The Next Web, FourWeekMBA.','Medium',24,DIM)
im.save(sys.argv[1])
