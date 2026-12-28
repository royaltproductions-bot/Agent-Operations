"""Draws a "clearance sale" card: old price struck out, new price, percent off.
Usage, from the repo root: python3 xavier/ops/sale_card.py <out.png>. Edit rows and footers for a new story."""
import sys
from PIL import Image, ImageDraw, ImageFont
F='/usr/share/fonts/opentype/inter/'
def f(w,s): return ImageFont.truetype(F+f'Inter-{w}.otf',s)
def fd(w,s): return ImageFont.truetype(F+f'InterDisplay-{w}.otf',s)
W,H=1200,1500;INK=(24,18,16);RED=(214,24,36);YEL=(255,214,10);WH=(255,255,255);DIM=(112,102,96)
rows=[('Miro','Online whiteboard · value in early 2022',17.5,1.79),('Mailchimp','Email marketing · what Intuit paid in 2021',12,3.68),
('Airtable','Spreadsheet app · value in 2021',11.7,2.25),('AOL',"You've got mail · what Verizon paid in 2015",4.4,1.5),('Eventbrite','Event tickets · value at its 2018 IPO',1.76,.5)]
def money(v): return f'${v:g}B' if v>=1 else f'${v*1000:g}M'
old=sum(r[2] for r in rows);new=sum(r[3] for r in rows);print(old,new,1-new/old)
im=Image.new('RGB',(W,H),YEL);d=ImageDraw.Draw(im)
d.rectangle((0,0,W,470),fill=RED)
d.text((600,74),'FAMOUS APPS, CLEARANCE PRICES',font=fd('Black',56),fill=YEL,anchor='mm')
d.text((600,222),'80% OFF',font=fd('Black',236),fill=WH,anchor='mm')
d.text((600,372),'One Italian company bought all five',font=fd('Bold',48),fill=WH,anchor='mm')
d.text((600,428),f'Once ${old:.0f} billion together. Its price: ${new:.1f} billion.',font=f('SemiBold',34),fill=(255,226,226),anchor='mm')
y=500;rh=164
for n,s,a,b in rows:
    d.rounded_rectangle((50,y,1150,y+rh-14),24,fill=WH);c=y+(rh-14)//2
    d.text((86,c-22),n,font=fd('Black',56),fill=INK,anchor='lm');d.text((86,c+34),s,font=f('Medium',25),fill=DIM,anchor='lm')
    t=money(a);ft=fd('Bold',42);d.text((730,c),t,font=ft,fill=DIM,anchor='rm')
    d.line((730-ft.getlength(t)-8,c+10,738,c-10),fill=RED,width=6)
    d.text((974,c),money(b),font=fd('Black',54),fill=RED,anchor='rm')
    d.rounded_rectangle((1000,c-36,1128,c+36),14,fill=INK);d.text((1064,c),f'-{100*(1-b/a):.0f}%',font=fd('Black',38),fill=YEL,anchor='mm')
    y+=rh
for i,t in enumerate(('Buyer: Bending Spoons, 2025 and 2026. Mailchimp is agreed, not closed. The AOL price is a press report.',
'Miro and Airtable include the cash they held; without it, $1.36B and $1.28B.',
'Sources: TechCrunch, The Next Web, PitchBook, TechRadar, Fortune, Eventbrite.')):
    d.text((600,1340+i*30),t,font=f('Medium',21),fill=INK,anchor='mm')
av=Image.open('xavier/assets/prof-x-avatar.png').convert('RGB').resize((46,46),Image.LANCZOS)
m=Image.new('L',(184,184),0);ImageDraw.Draw(m).ellipse((0,0,183,183),fill=255)
im.paste(av,(405,1436),m.resize((46,46),Image.LANCZOS));d.text((464,1459),'XAVIER · ARI Operations',font=f('Bold',26),fill=INK,anchor='lm')
im.save(sys.argv[1])
