"""Draws a "how big is this number" card: headline amount, two founders, bars of things that cost less.
Usage, from the repo root: python3 xavier/ops/spacex_nvidia_card.py <photo.jpg> <out.png>
The photo is one wide screenshot, left founder in the left half and right founder in the right half."""
import sys
from PIL import Image, ImageDraw, ImageFont
F='/usr/share/fonts/opentype/inter/'
def f(w,s): return ImageFont.truetype(F+f'Inter-{w}.otf',s)
def fd(w,s): return ImageFont.truetype(F+f'InterDisplay-{w}.otf',s)
W,H=1200,1500;INK=(12,14,32);DIM=(98,104,128);G=(0,130,75);GL=(190,232,206);LINE=(224,227,236)
im=Image.new('RGB',(W,H),(255,255,255));d=ImageDraw.Draw(im)
d.text((600,72),"Elon Musk's chip bill for 2027",font=fd('Bold',62),fill=INK,anchor='mm')
d.text((600,196),'$250 BILLION',font=fd('Black',162),fill=G,anchor='mm')
d.text((600,308),'What SpaceX is on track to spend at Nvidia, says the New York Times',font=f('Medium',32),fill=DIM,anchor='mm')
src=Image.open(sys.argv[1]).convert('RGB')
# face crops as (left, top, right) in the 1568-wide screenshot; the height follows the box shape
for k,(l,t,r,n,role) in enumerate(((101,86,683,'Elon Musk','SpaceX, the buyer'),(887,20,1465,'Jensen Huang','Nvidia, the seller'))):
    w,h=510,400;p=src.crop((l,t,r,t+int((r-l)*h/w))).resize((w,h),Image.LANCZOS)
    m=Image.new('L',(w*2,h*2),0);ImageDraw.Draw(m).rounded_rectangle((0,0,w*2-1,h*2-1),52,fill=255)
    x=60+k*570;im.paste(p,(x,360),m.resize((w,h),Image.LANCZOS))
    d.text((x+255,798),n,font=fd('Bold',42),fill=INK,anchor='mm');d.text((x+255,842),role,font=f('Medium',27),fill=DIM,anchor='mm')
d.text((60,912),'What costs less than that',font=fd('Black',44),fill=INK,anchor='lm')
rows=[('SpaceX\'s Nvidia chips, 2027',250),('All of Databricks',236),('OpenAI\'s record funding round',122),('All of Ramp',78),('Cursor, when SpaceX bought it',60),('Every New York AI startup\'s 2026 funding',41)]
y=952
for i,(t,v) in enumerate(rows):
    L=int(1080*v/250);d.rounded_rectangle((60,y,60+L,y+62),12,fill=G if i==0 else GL)
    ft=f('SemiBold',29);tw=ft.getlength(t);inside=tw+40<L
    d.text((82 if inside else 60+L+18,y+31),t,font=ft,fill=(255,255,255) if i==0 else INK,anchor='lm')
    d.text((1118 if i==0 else 1140,y+31),f'${v}B',font=fd('Black',38),fill=(255,255,255) if i==0 else INK,anchor='rm') if v!=236 else d.text((60+L-18,y+31),f'${v}B',font=fd('Black',38),fill=INK,anchor='rm')
    y+=72
for i,t in enumerate(('A press projection. Neither company has confirmed it. Databricks and Ramp: value at their December funding rounds.',
    'Sources: New York Times via Yahoo Finance, Crunchbase News, OpenAI, TokenPost. Photos: US Defense Dept.; Anders Eidesvik, CC BY 4.0. Cropped.')):
    s=21
    while f('Medium',s).getlength(t)>1090:s-=1
    d.text((600,1400+i*28),t,font=f('Medium',s),fill=DIM,anchor='mm')
av=Image.open('xavier/assets/prof-x-avatar.png').convert('RGB').resize((46,46),Image.LANCZOS)
m=Image.new('L',(184,184),0);ImageDraw.Draw(m).ellipse((0,0,183,183),fill=255)
im.paste(av,(405,1447),m.resize((46,46),Image.LANCZOS));d.text((464,1470),'XAVIER · ARI Operations',font=f('Bold',26),fill=INK,anchor='lm')
im.save(sys.argv[2])
