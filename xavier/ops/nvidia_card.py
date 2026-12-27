# Draws the Nvidia $70B investments table. Run from the repo root; sources are on the card.
exec(open('xavier/ops/news_cards.py').read().split('# A: table')[0])
W,H=1200,1500;N=(140,230,20)
im=bg(W,H,(8,16,14),(3,6,10),[(1050,120,300,(40,100,0)),(80,420,300,(0,70,60)),(1100,1400,300,(50,90,0))]);d=ImageDraw.Draw(im)
av(im,60,44,76);d.text((154,82),'XAVIER · ARI Operations',font=f('Bold',30),fill=WH,anchor='lm')
d.text((1140,82),'2026 SO FAR',font=f('Bold',28),fill=Y,anchor='rm')
d.rounded_rectangle((60,150,1140,290),28,fill=N);d.text((600,220),'$70 BILLION',font=fd('Black',132),fill=(4,14,10),anchor='mm')
d.text((600,345),'IS WHAT NVIDIA PUT IN OTHER COMPANIES',font=fd('Black',46),fill=WH,anchor='mm')
rows=[('OpenAI','Makes ChatGPT','$30B'),('Anthropic','Makes Claude','$10B'),('Meta','Facebook and Instagram','$3B'),('CoreWeave','Rents out AI computers','$2B'),('Nebius','Rents out AI computers','$2B'),('Marvell','Chips','$2B'),('Lumentum','Lasers for data centers','$2B'),('Coherent','Lasers for data centers','$2B'),('SB Energy','Power, owned by SoftBank','$1.5B'),('Nscale','AI data centers','$1.5B')]
y0=400;d.rounded_rectangle((50,y0,1150,1392),26,fill=(8,20,18),outline=N,width=4)
d.rounded_rectangle((50,y0,1150,y0+64),26,fill=N);d.rectangle((50,y0+36,1150,y0+64),fill=N)
for t,x,a in (('10 OF THE BETS WE CAN SEE',90,'lm'),('NVIDIA PUT IN',1115,'rm')):d.text((x,y0+33),t,font=f('Black',26),fill=(4,14,10),anchor=a)
rh=92
for i,(n,s,m) in enumerate(rows):
    y=y0+66+i*rh
    if i%2:d.rectangle((54,y,1146,y+rh-(8 if i==9 else 0)),fill=(16,36,30))
    c=y+rh//2
    d.text((90,c-15),n,font=f('Bold',38),fill=Y if i<2 else WH,anchor='lm');d.text((90,c+24),s,font=f('Medium',24),fill=(170,195,185),anchor='lm')
    d.text((1115,c),m,font=fd('Black',52),fill=N,anchor='rm')
for y,t in ((1428,'Announced amounts, rounded. Some may not be paid yet. $70B is a tally of company filings.'),(1462,'Sources: CNBC tally via Stock Analysis, mlq.ai, BigGo Finance, Dec 2026')):d.text((600,y),t,font=f('Medium',22),fill=(170,195,185),anchor='mm')
im.save(O+'2026-12-27-nvidia-70b.png')
