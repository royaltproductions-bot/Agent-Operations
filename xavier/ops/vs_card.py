"""Draws a head-to-head card: two founders, two companies, one stats table. Run from the repo root.
Usage: python3 xavier/ops/vs_card.py <photo.jpg> <out.png>
The photo is one wide image with the left founder in the left half and the right founder in the right half
(open both Wikimedia Commons photos side by side in Chrome and take a screenshot). Edit CARD for a new match-up."""
import sys
from PIL import Image, ImageDraw, ImageFont
F='/usr/share/fonts/opentype/inter/'
def f(w,s): return ImageFont.truetype(F+f'Inter-{w}.otf',s)
def fd(w,s): return ImageFont.truetype(F+f'InterDisplay-{w}.otf',s)
CARD=dict(
 title='Same idea. $25 billion apart.', sub='People trade on what happens next at both: elections, sports, the weather',
 left=('Tarek Mansour','Kalshi co-founder'), right=('Shayne Coplan','Polymarket founder'), names=('Kalshi','Polymarket'),
 # (label, left value, right value, winner 0/1/None)
 rows=[('Value','$40B','$15B*',0),('Traded in November','$125B','$22B',0),
       ('New money','$1B, October','Seeking $1B',None),('Started','2018','2020',None)],
 foot=['*April 2026. In December it was reported to be seeking $1B at a $21B value; not closed. Kalshi value: October 2026.',
       'Sources: FinanceFeeds, CNBC. Photos: Web Summit (2021), CC BY 2.0; Asalover2004 (2026), CC BY-SA 4.0, cropped'])
W,H=1200,1500
INK=(12,14,32);DIM=(98,104,128);GR=(214,243,224);GD=(8,92,52)
im=Image.new('RGB',(W,H),(255,255,255));d=ImageDraw.Draw(im)
def fit(t,w,font,size,maxw):
    while font(w,size).getlength(t)>maxw: size-=2
    return font(w,size)
d.text((600,88),CARD['title'],font=fit(CARD['title'],'Black',fd,76,1090),fill=INK,anchor='mm')
d.text((600,154),CARD['sub'],font=f('Medium',31),fill=DIM,anchor='mm')
src=Image.open(sys.argv[1]).convert('RGB');w,h=src.size
for k in (0,1):
    half=src.crop((k*w//2,0,(k+1)*w//2,h));s=min(half.size);x=(half.width-s)//2
    p=half.crop((x,0,x+s,s)).crop((0,0,s,int(s*.86))).resize((510,439),Image.LANCZOS)
    m=Image.new('L',(1020,878),0);ImageDraw.Draw(m).rounded_rectangle((0,0,1019,877),52,fill=255)
    px=60+k*570;im.paste(p,(px,200),m.resize((510,439),Image.LANCZOS))
    n,r=CARD['left'] if k==0 else CARD['right']
    d.text((px+255,682),n,font=fd('Bold',46),fill=INK,anchor='mm');d.text((px+255,730),r,font=f('Medium',28),fill=DIM,anchor='mm')
    d.text((px+255 if k==0 else px+255,810),CARD['names'][k],font=fit(CARD['names'][k],'Black',fd,66,500),fill=INK,anchor='mm')
y=870
for i,(lab,a,b,win) in enumerate(CARD['rows']):
    hh=132 if i<2 else 100;c=y+hh//2;ft=fd('Black',84 if i<2 else 56)
    d.line((60,y,1140,y),fill=(224,227,236),width=2)
    for k,v in enumerate((a,b)):
        x=250 if k==0 else 950;l=ft.getlength(v)/2+26
        if win==k:d.rounded_rectangle((x-l,y+12,x+l,y+hh-12),20,fill=GR)
        d.text((x,c),v,font=ft,fill=GD if win==k else INK,anchor='mm')
    d.text((600,c),lab,font=f('SemiBold',30),fill=DIM,anchor='mm')
    y+=hh
d.line((60,y,1140,y),fill=(224,227,236),width=2)
for i,t in enumerate(CARD['foot']): d.text((600,y+28+i*30),t,font=fit(t,'Medium',f,21,1090),fill=DIM,anchor='mm')
av=Image.open('xavier/assets/prof-x-avatar.png').convert('RGB').resize((52,52),Image.LANCZOS)
m=Image.new('L',(208,208),0);ImageDraw.Draw(m).ellipse((0,0,207,207),fill=255)
im.paste(av,(395,1424),m.resize((52,52),Image.LANCZOS));d.text((460,1450),'XAVIER · ARI Operations',font=f('Bold',27),fill=INK,anchor='lm')
im.save(sys.argv[2])
