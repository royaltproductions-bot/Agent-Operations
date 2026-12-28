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
 title='$5 billion each. Who built it better?', sub='MrBeast sells chocolate and videos. Kim Kardashian sells shapewear.',
 left=('MrBeast','Beast Industries founder'), right=('Kim Kardashian','Skims co-founder'), names=('Beast Industries','Skims'),
 # (label, left value, right value, winner 0/1/None)
 rows=[('Value','$5.3B','$5B',0),('2025 sales forecast','$900M','$1B+',1),
       ('Makes a profit','Due 2026*','Since 2023',1),('Started','2012','2019',None)],
 foot=["*What its CEO expects. 2012 is the first video channel. Beast value: MrBeast in court, Dec 2026. Skims value: Nov 2025.",
       'Sources: PiQ, TIME, Bloomberg, Fortune, Fox Business. Photos: Fidias (2022), Ashley Graham (2018), CC BY 3.0, cropped'])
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
