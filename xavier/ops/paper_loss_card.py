"""Draws a dark "paper loss" news card: founder photo, huge red amount, what it cost vs what it's worth.
Usage, from the repo root: python3 xavier/ops/paper_loss_card.py <photo screenshot> <out.png>. Edit the text and CROP for a new story."""
import sys
from PIL import Image, ImageDraw, ImageFont
F='/usr/share/fonts/opentype/inter/'
def f(w,s): return ImageFont.truetype(F+f'Inter-{w}.otf',s)
def fd(w,s): return ImageFont.truetype(F+f'InterDisplay-{w}.otf',s)
W,H=1200,1500;BG=(13,14,20);WH=(255,255,255);DIM=(160,165,182);RED=(255,72,66);OR=(247,147,26);BOX=(28,30,41)
CROP=(504,4,1064,374)
im=Image.new('RGB',(W,H),BG);d=ImageDraw.Draw(im)
p=Image.open(sys.argv[1]).convert('RGB').crop(CROP);h=int(W*p.height/p.width);p=p.resize((W,h),Image.LANCZOS)
p=p.crop((0,30,W,670));im.paste(p,(0,0))
fade=Image.new('L',(1,640));[fade.putpixel((0,y),max(0,min(255,int((y-400)/215*255)))) for y in range(640)]
im.paste(Image.new('RGB',(W,640),BG),(0,0),fade.resize((W,640)))
d.rounded_rectangle((60,48,330,112),14,fill=RED);d.text((195,80),'BITCOIN NEWS',font=f('Bold',31),fill=WH,anchor='mm')
d.text((600,628),"Michael Saylor's bitcoin bet is down",font=fd('Bold',62),fill=WH,anchor='mm')
d.text((600,752),'$23 BILLION',font=fd('Black',178),fill=RED,anchor='mm')
d.text((600,868),'on paper. Last week his company stopped buying.',font=f('Medium',38),fill=DIM,anchor='mm')
for y,l,v,c,w in ((925,'What his company paid','$64.4B',(86,90,112),1080),(1035,"What it's worth now",'$41.5B',OR,int(1080*41.5/64.4))):
    d.rounded_rectangle((60,y,60+w,y+94),16,fill=c)
    ink=WH if c!=OR else BG
    d.text((88,y+47),l,font=f('SemiBold',34),fill=ink,anchor='lm');d.text((60+w-26,y+47),v,font=fd('Black',56),fill=ink,anchor='rm')
for i,(v,l) in enumerate((('855,000','bitcoins owned'),('1 in 25','of all there will ever be'),('+55%','needed to break even'))):
    x=60+i*365;d.rounded_rectangle((x,1155,x+350,1325),20,fill=BOX)
    d.text((x+175,1218),v,font=fd('Black',62),fill=WH,anchor='mm');d.text((x+175,1284),l,font=f('Medium',26),fill=DIM,anchor='mm')
for i,t in enumerate(('Strategy, the company he co-founded. Bitcoin at about $48,500 on Dec 28, 2026; average price paid $75,340.',
  'Sources: The Block, CryptoSlate. Photo: MicroStrategy (2016), CC BY 4.0, cropped.')):
    d.text((600,1360+i*30),t,font=f('Medium',21),fill=DIM,anchor='mm')
av=Image.open('xavier/assets/prof-x-avatar.png').convert('RGB').resize((46,46),Image.LANCZOS)
m=Image.new('L',(184,184),0);ImageDraw.Draw(m).ellipse((0,0,183,183),fill=255)
im.paste(av,(405,1430),m.resize((46,46),Image.LANCZOS));d.text((464,1453),'XAVIER · ARI Operations',font=f('Bold',26),fill=WH,anchor='lm')
im.save(sys.argv[2])
