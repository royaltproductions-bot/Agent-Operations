"""Draws "AI startups that closed in 2026" with the money that went into each. Usage from the repo root: python3 xavier/ops/ai_closures_card.py <out.png>
Sources, read 29 Dec 2026: TechCrunch's list of closed AI projects and its Character.AI bankruptcy story (PitchBook total),
Analytics India Magazine, Fortune (Rocket, Anything), Unite.AI (sale price approved Dec 16)."""
import sys
from PIL import Image, ImageDraw, ImageFont
F='/usr/share/fonts/opentype/inter/'
def f(w,s): return ImageFont.truetype(F+f'Inter-{w}.otf',s)
def fd(w,s): return ImageFont.truetype(F+f'InterDisplay-{w}.otf',s)
W,H=1200,1500;BG=(12,12,16);WH=(255,255,255);DIM=(158,160,172);RED=(232,36,48);Y=(255,210,60)
rows=[('Character.AI','AI chat characters','Bankrupt in October',193),('ClimateAi','Climate forecasts for farms','Shut down in August',38),
('Yupp','Compares AI answers','Closed in March',33),('Kintsugi','Hears depression in your voice','Closed in February',30),
('Mem','AI note taking','Closes January 15',29),('Rocket','Builds apps for you','Closes December 31',25),
('Anything','Also builds apps for you','Goes offline January 4',11),('Sitch','AI matchmaker','Closing at year end',9)]
tot=sum(r[3] for r in rows);print(tot)
im=Image.new('RGB',(W,H),BG);d=ImageDraw.Draw(im)
T=lambda x,y,t,ft,c=WH,a='mm':d.text((x,y),t,font=ft,fill=c,anchor=a)
d.line((440,0,300,52),fill=DIM,width=5);d.line((760,0,900,52),fill=DIM,width=5)
d.rounded_rectangle((190,50,1010,232),26,fill=RED,outline=WH,width=8);T(600,142,'CLOSING TIME',fd('Black',104))
T(600,322,f'${tot} MILLION',fd('Black',128),Y)
T(600,412,'went into 8 AI startups now closed, closing or bankrupt',fd('Bold',40))
y=466;h=99
for n,what,end,m in rows:
    d.rounded_rectangle((50,y,1150,y+h-9),18,fill=(30,31,40));c=y+(h-9)//2
    T(80,c-17,n,fd('Bold',40),WH,'lm');T(80,c+22,what,f('Medium',24),DIM,'lm')
    T(500,c,end,f('SemiBold',31),(255,150,150),'lm');T(1122,c,f'${m}M',fd('Black',50),Y,'rm')
    assert 80+d.textlength(what,font=f('Medium',24))<485 and 500+d.textlength(end,font=f('SemiBold',31))<985,n
    y+=h
T(600,1290,'Character.AI: once valued at $1 billion, app now selling for $24.7M.',fd('Bold',34))
for i,t in enumerate(("Reported money from investors, rounded. Character.AI's app sale is approved, not yet closed.",
'Sources: TechCrunch, PitchBook, Analytics India Magazine, Fortune, Unite.AI.')): T(600,1348+i*31,t,f('Medium',23),DIM)
av=Image.open('xavier/assets/prof-x-avatar.png').convert('RGB').resize((46,46),Image.LANCZOS)
m=Image.new('L',(184,184),0);ImageDraw.Draw(m).ellipse((0,0,183,183),fill=255)
im.paste(av,(405,1421),m.resize((46,46),Image.LANCZOS));T(464,1444,'XAVIER · ARI Operations',f('Bold',26),WH,'lm')
im.save(sys.argv[1])
