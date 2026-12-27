# Draws the "10 biggest-name funding rounds of 2026" table. Run from the repo root; sources are on the card.
exec(open('xavier/ops/news_cards.py').read().split('# A: table')[0])
W,H=1200,1500;N=(0,225,255);DK=(2,12,20)
im=bg(W,H,(6,12,26),(3,4,12),[(1050,120,300,(0,70,110)),(80,420,300,(70,0,90)),(1100,1400,300,(0,60,100))]);d=ImageDraw.Draw(im)
av(im,60,44,76);d.text((154,82),'XAVIER · ARI Operations',font=f('Bold',30),fill=WH,anchor='lm')
d.text((1140,82),'2026 IN MONEY',font=f('Bold',28),fill=Y,anchor='rm')
rows=[('OpenAI','Makes ChatGPT · March',122),('Anthropic','Makes Claude · May',65),('xAI','Elon Musk\'s AI company · January',20),('Waymo','Driverless taxis · February',16),('Prometheus','Jeff Bezos\' AI startup · June',12),('Blue Origin','Jeff Bezos\' rockets · December',10),('DeepSeek','China\'s AI lab · June',7.4),('Anduril','Military drones · May',5),('Isomorphic Labs','AI for new drugs · November',5),('Databricks','Business data and AI · August',5)]
total=sum(r[2] for r in rows)
d.rounded_rectangle((60,150,1140,290),28,fill=N);d.text((600,220),f'${total:.0f} BILLION',font=fd('Black',126),fill=DK,anchor='mm')
d.text((600,345),'WENT TO THESE 10 COMPANIES IN 2026',font=fd('Black',48),fill=WH,anchor='mm')
y0=400;d.rounded_rectangle((50,y0,1150,1392),26,fill=(8,14,30),outline=N,width=4)
d.rounded_rectangle((50,y0,1150,y0+64),26,fill=N);d.rectangle((50,y0+36,1150,y0+64),fill=N)
for t,x,a in (('WHO GOT IT','90','lm'),('ONE FUNDING ROUND','1115','rm')):d.text((int(x),y0+33),t,font=f('Black',26),fill=DK,anchor=a)
rh=92
for i,(n,s,m) in enumerate(rows):
    y=y0+66+i*rh
    if i%2:d.rectangle((54,y,1146,y+rh-(8 if i==9 else 0)),fill=(18,28,52))
    c=y+rh//2
    d.text((90,c-15),n,font=f('Bold',38),fill=Y if i<2 else WH,anchor='lm');d.text((90,c+24),s,font=f('Medium',24),fill=(170,185,210),anchor='lm')
    d.text((1115,c),f'${m:g}B',font=fd('Black',52),fill=N,anchor='rm')
for y,t in ((1428,'One round per company, announced amounts. Some got more in other rounds, and some is not paid yet.'),(1462,'Sources: OpenAI, Anthropic, Forge, Intellizence, SiliconANGLE, HPCwire, Dec 2026')):d.text((600,y),t,font=f('Medium',22),fill=(170,185,210),anchor='mm')
im.save(O+'2026-12-27-biggest-rounds.png');print(total)
