"""Draws the "OpenAI's computer bill" card: founder photo, huge $ figure, what it works out to.
Usage, from the repo root: python3 xavier/ops/compute_bill_card.py <photo screenshot> <out.png>."""
import sys
exec(open('xavier/ops/news_cards.py').read().split('# A: table')[0])
BILL=90e9; SALES=105e9      # 2027: The Information's estimate; revenue as reported via Dealroom and TNW
SEC=BILL/365/86400; DAY=BILL/365
assert round(SEC,-1)==2850 and round(DAY/1e6)==247 and round(BILL/SALES*100)==86
W,H=1200,1500;BG=(8,10,22);DIM=(165,172,196);BOX=(24,28,46)
im=Image.new('RGB',(W,H),BG);d=ImageDraw.Draw(im)
q=Image.open(sys.argv[1]).convert('RGB').crop((424,4,1144,490))
p=q.resize((1200,678),Image.LANCZOS).filter(ImageFilter.GaussianBlur(30))   # soft backdrop so the whole face fits
r=q.resize((1004,678),Image.LANCZOS);k=Image.new('L',(1004,1),255)
for x in range(110): k.putpixel((x,0),x*255//110);k.putpixel((1003-x,0),x*255//110)
p.paste(r,(98,0),k.resize((1004,678)));im.paste(p,(0,0))
fade=Image.new('L',(1,678));[fade.putpixel((0,y),max(0,min(255,int((y-520)/150*255)))) for y in range(678)]
im.paste(Image.new('RGB',(W,678),BG),(0,0),fade.resize((W,678)))
d.rounded_rectangle((60,48,330,112),14,fill=G);d.text((195,80),'AI MONEY',font=f('Black',34),fill=BG,anchor='mm')
d.text((600,690),"What OpenAI's computers could cost in 2027",font=fd('Bold',52),fill=WH,anchor='mm')
d.text((600,828),'$90 BILLION',font=fd('Black',176),fill=G,anchor='mm')
rows=[('Every second','Including while you read this','$2,850'),
      ('Every day','Weekends too','$247M'),
      ('Out of each $1 in sales','If it sells the $105B it reportedly expects','86¢')]
for i,(a,b,c) in enumerate(rows):
    y=950+i*132;d.rounded_rectangle((60,y,1140,y+116),20,fill=BOX)
    d.text((90,y+40),a,font=fd('Black',42),fill=WH,anchor='lm');d.text((90,y+84),b,font=f('Medium',28),fill=DIM,anchor='lm')
    d.text((1112,y+58),c,font=fd('Black',66),fill=G,anchor='rm')
for i,t in enumerate(("An estimate by The Information (at least $90B), not a figure OpenAI has confirmed.",
  'Sources: The Information via The Next Web and Dealroom, Dec 24, 2026. Photo: TechCrunch, CC BY 2.0, cropped.')):
    d.text((600,1370+i*30),t,font=f('Medium',20),fill=DIM,anchor='mm')
av(im,405,1432,46);d.text((464,1455),'XAVIER · ARI Operations',font=f('Bold',26),fill=WH,anchor='lm')
im.save(sys.argv[2])
