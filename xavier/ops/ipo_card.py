# Draws "what $1,000 at the IPO price is worth now". Update the closing prices and the date, then run from the repo root.
exec(open('xavier/ops/news_cards.py').read().split('# A: table')[0])
CLOSE='Dec 24, 2026';R=(255,92,92);DK=(4,14,30)
# company, line under it, IPO price, last close (Yahoo Finance)
rows=[('Anthropic','Makes Claude · November',83,157.05),('Bending Spoons','Owns AOL and Vimeo · July',29,41.30),('SpaceX','Elon Musk · June',135,155.15),('Quantinuum','Quantum computers · June',60,64.02),('SK hynix','Memory chips, US listing · July',149,124.43),('Cerebras','AI chips · May',185,131.31)]
rows=sorted(((n,s,round(1000*c/p)) for n,s,p,c in rows),key=lambda r:-r[2])
W,H=1200,1500
im=bg(W,H,(6,12,40),(3,5,20),[(1050,120,300,(0,110,80)),(80,420,300,(60,0,120)),(1100,1400,300,(110,10,30))]);d=ImageDraw.Draw(im)
av(im,60,44,76);d.text((154,82),'XAVIER · ARI Operations',font=f('Bold',30),fill=WH,anchor='lm')
d.text((1140,82),'2026 IN MONEY',font=f('Bold',28),fill=Y,anchor='rm')
d.rounded_rectangle((60,150,1140,290),28,fill=G);d.text((600,220),'$1,000 IN EACH',font=fd('Black',122),fill=DK,anchor='mm')
d.text((600,345),'AT THEIR 2026 IPO PRICE',font=fd('Black',64),fill=WH,anchor='mm')
y0=400;rh=154;y1=y0+66+rh*6
d.rounded_rectangle((50,y0,1150,y1),26,fill=(8,14,44),outline=G,width=4)
d.rounded_rectangle((50,y0,1150,y0+64),26,fill=G);d.rectangle((50,y0+36,1150,y0+64),fill=G)
d.text((90,y0+33),'BIG 2026 IPOS',font=f('Black',26),fill=DK,anchor='lm');d.text((1115,y0+33),'WORTH NOW',font=f('Black',26),fill=DK,anchor='rm')
for i,(n,s,v) in enumerate(rows):
    y=y0+66+i*rh;c=y+rh//2;k=G if v>=1000 else R
    if i%2:d.rectangle((54,y,1146,y+rh-(8 if i==5 else 0)),fill=(16,24,64))
    d.text((90,c-22),n,font=fd('Black',56),fill=WH,anchor='lm');d.text((90,c+34),s,font=f('Medium',28),fill=(175,188,230),anchor='lm')
    d.text((1115,c),f'${v:,}',font=fd('Black',88),fill=k,anchor='rm')
for y,t in ((1424,f'Prices at the close on {CLOSE}, before fees and taxes. Not investment advice.'),(1460,'Sources: Renaissance Capital, Yahoo Finance, FourWeekMBA')):d.text((600,y),t,font=f('Medium',24),fill=(175,188,230),anchor='mm')
im.save(O+'2026-12-28-ipo-1000.png');print(rows,y1)
