"""Draws "Startups got $800 billion+ in 2026" with the year's records. Run from the repo root.
Figures: Crunchbase News, Dec 2026 (seed to growth rounds so far this year); Anthropic share sale: Stock Analysis."""
from PIL import Image, ImageDraw, ImageFont
F='/usr/share/fonts/opentype/inter/'
def f(w,s): return ImageFont.truetype(F+f'Inter-{w}.otf',s)
def fd(w,s): return ImageFont.truetype(F+f'InterDisplay-{w}.otf',s)
W,H=1200,1500;BG=(9,11,24);WH=(255,255,255);DIM=(150,158,186);G=(57,255,136);Y=(255,214,64)
im=Image.new('RGB',(W,H),BG);d=ImageDraw.Draw(im)
T=lambda x,y,t,ft,c=WH,a='mm':d.text((x,y),t,font=ft,fill=c,anchor=a)
T(600,82,'Startups worldwide got',fd('Bold',58))
T(600,205,'$800 BILLION+',fd('Black',150),G)
T(600,318,'in 2026. The most in any year, ever.',fd('Bold',54))
T(60,408,"THE YEAR'S OTHER ALL-TIME RECORDS",f('Bold',28),Y,'lm')
ROWS=[('$1.77T','SpaceX','Biggest starting value on the stock market'),
('$122B','OpenAI','Biggest single funding round'),
('$93.5B','Anthropic','Biggest first sale of stock to the public'),
('$60B','Cursor','Biggest startup buyout (by SpaceX)'),
('$39B+','Defense startups','More than triple their old record'),
('$435B+','California startups','More than all US startups in any earlier year')]
y=440
for i,(amt,who,what) in enumerate(ROWS):
    d.rounded_rectangle((50,y,1150,y+136),22,fill=(20,24,46) if i<5 else (18,58,42))
    T(80,y+68,amt,fd('Black',72),G,'lm')
    T(400,y+46,who,fd('Bold',44),WH,'lm');T(400,y+97,what,f('Medium',30),(205,211,230),'lm')
    assert 400+d.textlength(what,font=f('Medium',30))<1135 and 80+d.textlength(amt,font=fd('Black',72))<385,(amt,what)
    y+=148
T(600,1366,'Seed to growth rounds so far this year. Sources: Crunchbase News, Stock Analysis.',f('Medium',26),DIM)
av=Image.open('xavier/assets/prof-x-avatar.png').convert('RGB').resize((46,46),Image.LANCZOS)
m=Image.new('L',(184,184),0);ImageDraw.Draw(m).ellipse((0,0,183,183),fill=255)
im.paste(av,(405,1415),m.resize((46,46),Image.LANCZOS));T(464,1438,'XAVIER · ARI Operations',f('Bold',26),WH,'lm')
im.save('xavier/assets/posts/2026-12-29-records.png')
