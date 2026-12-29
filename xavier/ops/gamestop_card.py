"""Draws "GameStop can double its share count". Copy for other share sales: change the counts and the text.
Run from the repo root. Figures: FinanceFeeds, 11 Dec 2026, quoting GameStop's SEC filing."""
from PIL import Image, ImageDraw, ImageFont
F='/usr/share/fonts/opentype/inter/'
def f(w,s): return ImageFont.truetype(F+f'Inter-{w}.otf',s)
def fd(w,s): return ImageFont.truetype(F+f'InterDisplay-{w}.otf',s)
W,H=1200,1500;INK=(12,14,32);DIM=(98,104,128);R=(214,40,48);RL=(255,205,205);G=(20,24,52)
NOW,NEW=504_885_143,600_000_000;AFTER=NOW+NEW;KEEP=100*NOW/AFTER
im=Image.new('RGB',(W,H),(255,255,255));d=ImageDraw.Draw(im)
T=lambda x,y,t,ft,c=INK,a='mm':d.text((x,y),t,font=ft,fill=c,anchor=a)
T(600,80,'GameStop filed to sell up to',fd('Bold',62))
T(600,205,'600 MILLION',fd('Black',168),R)
T(600,325,"new shares. That's more than it has.",fd('Bold',54))
# before and after, drawn to scale
y=430;full=1080
T(60,y,'Shares on December 3',f('SemiBold',32),DIM,'lm');b=int(full*NOW/AFTER)
d.rounded_rectangle((60,y+30,60+b,y+130),16,fill=G);T(84,y+80,f'{NOW/1e6:.0f} million',fd('Black',46),(255,255,255),'lm')
y=610;T(60,y,'If it sells every one',f('SemiBold',32),DIM,'lm')
d.rounded_rectangle((60,y+30,1140,y+130),16,fill=R);d.rounded_rectangle((60,y+30,60+b,y+130),16,fill=G);d.rectangle((60+b-20,y+30,60+b,y+130),fill=G)
T(84,y+80,'505 million old',fd('Black',46),(255,255,255),'lm');T(60+b+(full-b)//2,y+80,'600 million new',fd('Black',46),(255,255,255))
# what a holder keeps
d.rounded_rectangle((60,810,1140,1250),36,fill=(247,247,251))
T(600,872,"What a 1% owner would be left with",fd('Bold',48))
for cx,p,l,c in ((330,100,'1%',G),(870,KEEP,f'{KEEP/100:.2f}%',R)):
    r=115;cy=1045;d.ellipse((cx-r,cy-r,cx+r,cy+r),fill=RL);d.pieslice((cx-r,cy-r,cx+r,cy+r),-90,-90+3.6*p,fill=G)
    T(cx,1203,('Before: ' if p==100 else 'After: ')+l,fd('Black',46),c)
d.line((495,1045,695,1045),fill=INK,width=10);d.polygon(((690,1018),(735,1045),(690,1072)),fill=INK)
T(600,1318,'The stock dropped about 13% on the news.',fd('Black',50))
T(600,1384,'It may sell fewer or none. Filed December 10, 2026; price drop as of midday December 11.',f('Medium',26),DIM)
T(600,1420,"Source: GameStop's SEC filing, via FinanceFeeds. Not advice to buy or sell.",f('Medium',22),DIM)
av=Image.open('xavier/assets/prof-x-avatar.png').convert('RGB').resize((46,46),Image.LANCZOS)
m=Image.new('L',(184,184),0);ImageDraw.Draw(m).ellipse((0,0,183,183),fill=255)
im.paste(av,(405,1445),m.resize((46,46),Image.LANCZOS));T(464,1468,'XAVIER · ARI Operations',f('Bold',26),INK,'lm')
im.save('xavier/assets/posts/2026-12-29-gamestop-600m.png')
print(round(KEEP,1))
