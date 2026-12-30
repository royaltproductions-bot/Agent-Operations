"""Five AI bosses set to testify to Congress on Feb 9, 2027, and what their companies are worth.
Run from the repo root: python3 xavier/ops/hearing_card.py <photos.jpg> (five Commons portraits side by side, 1568 wide)."""
import sys
exec(open('xavier/ops/news_cards.py').read().split('# A: table')[0])  # fonts, avatar, background
ROWS=[('Sundar Pichai','Alphabet, owner of Google',3.49),('Elon Musk','SpaceX, which also makes Grok',2.10),('Dario Amodei','Anthropic, makes Claude',2.01),('Mark Zuckerberg','Meta, owner of Facebook',1.85),('Sam Altman','OpenAI, makes ChatGPT',1.25)]
BOX=[(20,0,300,342),(366,18,581,280),(640,38,855,300),(970,0,1185,262),(1290,0,1505,262)]
total=sum(r[2] for r in ROWS); assert round(total,1)==10.7,total
W,H=1200,1500;INK=(4,14,30);BL=(165,178,225)
im=bg(W,H,(6,10,40),(3,4,22),[(1050,120,300,(110,10,30)),(80,420,300,(70,0,130)),(1100,1400,300,(0,90,80))]);d=ImageDraw.Draw(im)
av(im,60,44,76);d.text((154,82),'XAVIER · ARI Operations',font=f('Bold',30),fill=WH,anchor='lm')
d.text((1140,82),'FEBRUARY 9, 2027',font=f('Bold',28),fill=Y,anchor='rm')
d.text((600,186),'CONGRESS WANTS A WORD WITH',font=fd('Black',62),fill=WH,anchor='mm')
d.rounded_rectangle((60,240,1140,384),28,fill=Y);d.text((600,312),'$10.7 TRILLION',font=fd('Black',128),fill=INK,anchor='mm')
src=Image.open(sys.argv[1]).convert('RGB');pw,ph=208,254
for i,b in enumerate(BOX):
    x=60+i*218;p=src.crop(b).resize((pw,ph),Image.LANCZOS);m=Image.new('L',(pw*4,ph*4),0)
    ImageDraw.Draw(m).rounded_rectangle((0,0,pw*4-1,ph*4-1),88,fill=255);im.paste(p,(x,416),m.resize((pw,ph),Image.LANCZOS))
    d.rounded_rectangle((x,416,x+pw,416+ph),22,outline=Y,width=4)
y0,rh=702,122
d.rounded_rectangle((50,y0,1150,y0+64+rh*5+6),26,fill=(8,14,48),outline=Y,width=4)
d.rounded_rectangle((50,y0,1150,y0+62),26,fill=Y);d.rectangle((50,y0+36,1150,y0+62),fill=Y)
d.text((90,y0+32),'SET TO TESTIFY ON AI RULES',font=f('Black',26),fill=INK,anchor='lm');d.text((1115,y0+32),'COMPANY IS WORTH',font=f('Black',26),fill=INK,anchor='rm')
for i,(n,s,v) in enumerate(ROWS):
    y=y0+64+i*rh;c=y+rh//2
    if i%2:d.rectangle((54,y,1146,y+rh),fill=(14,22,66))
    d.text((90,c-19),n,font=f('Bold',44),fill=WH,anchor='lm');d.text((90,c+29),s,font=f('Medium',27),fill=BL,anchor='lm')
    d.text((1115,c),f'${v:.2f}T'+('*' if i==4 else ''),font=fd('Black',66),fill=G,anchor='rm')
for y,t in ((1408,'Stock market values, Dec 29, 2026 (Motley Fool). *OpenAI: its November funding deal (Bloomberg).'),(1438,'Hearing: House Energy and Commerce Committee, announcement of Dec 29, 2026.'),
 (1468,'Photos: YouTube CC BY 3.0; Debbie Rowe CC BY-SA 3.0; UK Prime Minister, Anthony Quintano, TechCrunch CC BY 2.0; cropped')):
    d.text((600,y),t,font=f('Medium',21 if y<1460 else 18),fill=BL,anchor='mm')
im.save(O+'2026-12-30-ai-hearing.png')
