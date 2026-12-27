# Draws the "big biotech money of 2026" table and the biotech page's link preview. Run from the repo root.
exec(open('xavier/ops/news_cards.py').read().split('# A: table')[0])
N=(70,230,255);DK=(2,16,28);SUB=(170,205,220)
W,H=1200,1500
im=bg(W,H,(4,20,34),(3,6,18),[(1050,120,300,(0,90,120)),(80,420,300,(60,0,110)),(1100,1400,300,(0,80,70))]);d=ImageDraw.Draw(im)
av(im,60,44,76);d.text((154,82),'XAVIER · ARI Operations',font=f('Bold',30),fill=WH,anchor='lm')
d.text((1140,82),'2026 IN MONEY',font=f('Bold',28),fill=Y,anchor='rm')
rows=[('Isomorphic Labs','Google\'s sister company, AI drugs · two rounds','$7.1B'),('Earendil Labs','Antibody drugs found with AI','$787M'),('NewLimit','Making old cells act young','$435M'),('Chai Discovery','AI that designs molecules','$400M'),('Science','Brain and eye implants','$400M'),('Dren Bio','Rare blood cancers','$350M'),('Ollin Biosciences','Eye disease','$330M'),('AdvanCell','Radiation drugs for cancer','$315M'),('Enveda','Drugs from plants, found with AI','$311M'),('OMass Therapeutics','Hormone disorders','$310M')]
d.rounded_rectangle((60,150,1140,290),28,fill=N);d.text((600,220),'$7.1 BILLION',font=fd('Black',128),fill=DK,anchor='mm')
d.text((600,345),'AND NO HUMAN TRIAL ANNOUNCED YET',font=fd('Black',52),fill=WH,anchor='mm')
y0=400;d.rounded_rectangle((50,y0,1150,1392),26,fill=(6,18,30),outline=N,width=4)
d.rounded_rectangle((50,y0,1150,y0+64),26,fill=N);d.rectangle((50,y0+36,1150,y0+64),fill=N)
for t,x,a in (('10 BIG BIOTECH FUNDINGS OF 2026',90,'lm'),('NEW MONEY',1115,'rm')):d.text((x,y0+33),t,font=f('Black',26),fill=DK,anchor=a)
rh=92
for i,(n,s,m) in enumerate(rows):
    y=y0+66+i*rh
    if i%2:d.rectangle((54,y,1146,y+rh-(8 if i==9 else 0)),fill=(14,36,52))
    c=y+rh//2
    d.text((90,c-15),n,font=f('Bold',38),fill=Y if i<1 else WH,anchor='lm');d.text((90,c+24),s,font=f('Medium',24),fill=SUB,anchor='lm')
    d.text((1115,c),m,font=fd('Black',52),fill=N,anchor='rm')
for y,t in ((1428,'Private funding announced in 2026. Not every large round is shown.'),(1462,'Sources: Crunchbase News, Labiotech, Tech Times, Bio Tech Circle')):d.text((600,y),t,font=f('Medium',22),fill=SUB,anchor='mm')
im.save(O+'2026-12-27-biotech-money.png')
W,H=1200,630
im=bg(W,H,(4,20,34),(3,6,18),[(1050,120,260,(0,90,120)),(80,560,260,(60,0,110))]);d=ImageDraw.Draw(im)
av(im,60,48,76);d.text((154,86),'XAVIER · ARI Operations',font=f('Bold',30),fill=WH,anchor='lm')
d.text((60,235),'Which biotechs get',font=fd('Black',104),fill=WH,anchor='lm');d.text((60,350),'new money next?',font=fd('Black',104),fill=N,anchor='lm')
d.text((60,475),'Free names and 90-day odds, every Monday.',font=f('Medium',38),fill=SUB,anchor='lm')
d.text((60,540),'Biotech, drug and health care companies in the US.',font=f('Medium',32),fill=SUB,anchor='lm')
im.save('xavier/assets/og-biotech.png')
