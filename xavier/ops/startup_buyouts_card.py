# Draws the "who bought which startup in 2026" table. Run from the repo root; sources are on the card.
exec(open('xavier/ops/news_cards.py').read().split('# A: table')[0])
W,H=1200,1500;N=(255,170,40);DK=(20,10,0)
im=bg(W,H,(24,12,8),(8,4,10),[(1050,120,300,(110,50,0)),(80,420,300,(90,0,50)),(1100,1400,300,(100,40,0))]);d=ImageDraw.Draw(im)
av(im,60,44,76);d.text((154,82),'XAVIER · ARI Operations',font=f('Bold',30),fill=WH,anchor='lm')
d.text((1140,82),'2026 IN MONEY',font=f('Bold',28),fill=Y,anchor='rm')
rows=[('Cursor','Bought by Elon Musk\'s SpaceX · June','60'),('Hugging Face','Bought by Nvidia · September','12.9'),('World Labs','Bought by AMD · September','8.2'),('OpenRouter','Bought by Stripe · August','7.5'),('Decart\'s AI tech','Bought by Amazon · November','7.5'),('Kelonia','Bought by Eli Lilly · April · up to','7'),('Echodyne','Bought by Shield AI · November','5.3'),('Brex','Bought by Capital One · January','5.15'),('Applied Compute','Bought by Palo Alto Networks · November','4.5'),('Modular','Bought by Qualcomm · June','3.9')]
d.rounded_rectangle((60,150,1140,290),28,fill=N);d.text((600,220),'$60 BILLION',font=fd('Black',126),fill=DK,anchor='mm')
d.text((600,345),'FOR AN APP THAT HELPS WRITE CODE',font=fd('Black',48),fill=WH,anchor='mm')
y0=400;d.rounded_rectangle((50,y0,1150,1392),26,fill=(18,12,14),outline=N,width=4)
d.rounded_rectangle((50,y0,1150,y0+64),26,fill=N);d.rectangle((50,y0+36,1150,y0+64),fill=N)
for t,x,a in (('BIG STARTUP BUYOUTS OF 2026','90','lm'),('PRICE','1115','rm')):d.text((int(x),y0+33),t,font=f('Black',26),fill=DK,anchor=a)
rh=92
for i,(n,s,m) in enumerate(rows):
    y=y0+66+i*rh
    if i%2:d.rectangle((54,y,1146,y+rh-(8 if i==9 else 0)),fill=(42,28,26))
    c=y+rh//2
    d.text((90,c-15),n,font=f('Bold',38),fill=Y if i<1 else WH,anchor='lm');d.text((90,c+24),s,font=f('Medium',24),fill=(215,190,170),anchor='lm')
    d.text((1115,c),f'${m}B',font=fd('Black',52),fill=N,anchor='rm')
for y,t in ((1428,'Deals announced in 2026. Stripe and Amazon prices are press reports. Some deals may not be final.'),(1462,'Sources: Crunchbase News, TechCrunch, SiliconANGLE, GeekWire, Breaking Defense, Bloomberg')):d.text((600,y),t,font=f('Medium',22),fill=(215,190,170),anchor='mm')
im.save(O+'2026-12-27-startup-buyouts.png')
