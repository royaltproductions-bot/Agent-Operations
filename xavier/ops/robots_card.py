"""Draws "the 10 biggest robot funding deals of 2026". Usage from the repo root: python3 xavier/ops/robots_card.py <out.png>
Source, read 30 Dec 2026: The Robot Report, 10 robotics funding deals worth more than $1B in 2026 (Dec 29, 2026)."""
import sys
from PIL import Image, ImageDraw, ImageFont
F='/usr/share/fonts/opentype/inter/'
def f(w,s): return ImageFont.truetype(F+f'Inter-{w}.otf',s)
def fd(w,s): return ImageFont.truetype(F+f'InterDisplay-{w}.otf',s)
W,H=1200,1500;BG=(6,14,24);WH=(255,255,255);DIM=(150,170,190);C=(0,229,255);G=(170,255,60)
rows=[('Waymo','Robotaxis, owned mostly by Google\'s parent',16),('Shield AI','Drones that fly themselves for the military',2),
('Saronic','Ships with no crew',1.75),('Atoms','Robots from Uber co-founder Travis Kalanick',1.7),
('Physical Intelligence','One AI brain for many robots',1.5),('Zipline','Delivery drones',1.5),
('Neura Robotics','Humanoids, backed by Nvidia and Amazon',1.4),('Skild AI','Robot brains, backed by Jeff Bezos',1.4),
('Skydio','Drones, money from Taser maker Axon',1.2),('Wayve','Self-driving software from London',1.2)]
tot=sum(r[2] for r in rows);print(tot)
im=Image.new('RGB',(W,H),BG);d=ImageDraw.Draw(im)
T=lambda x,y,t,ft,c=WH,a='mm':d.text((x,y),t,font=ft,fill=c,anchor=a)
d.rectangle((0,0,W,14),fill=C)
T(600,74,'THE ROBOT MONEY LIST · 2026',fd('Black',46),C)
T(600,186,'NEARLY $30 BILLION',fd('Black',108),G)
T(600,290,'went to just 10 robot companies this year',fd('Bold',44))
y=340;h=99
for i,(n,what,m) in enumerate(rows):
    d.rounded_rectangle((50,y,1150,y+h-9),18,fill=(16,30,46),outline=C if i==0 else None,width=4);c=y+(h-9)//2
    T(100,c,str(i+1),fd('Black',44),C)
    T(152,c-17,n,fd('Bold',40),WH,'lm');T(152,c+22,what,f('Medium',25),DIM,'lm')
    v=f'${m:g}B';T(1122,c,v,fd('Black',54),G,'rm')
    assert 152+d.textlength(what,font=f('Medium',25))<1122-d.textlength(v,font=fd('Black',54))-20,n
    y+=h
T(600,1366,'Announced deals; amounts rounded. Shield AI includes $500M in preferred shares.',f('Medium',24),DIM)
T(600,1398,'Source: The Robot Report, December 29, 2026.',f('Medium',24),DIM)
av=Image.open('xavier/assets/prof-x-avatar.png').convert('RGB').resize((46,46),Image.LANCZOS)
m=Image.new('L',(184,184),0);ImageDraw.Draw(m).ellipse((0,0,183,183),fill=255)
im.paste(av,(405,1428),m.resize((46,46),Image.LANCZOS));T(464,1451,'XAVIER · ARI Operations',f('Bold',26),WH,'lm')
im.save(sys.argv[1])
