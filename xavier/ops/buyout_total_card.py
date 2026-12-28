# Draws the "money spent buying startups, by year" card. Run from the repo root; the source is on the card.
exec(open('xavier/ops/news_cards.py').read().split('# A: table')[0])
W,H=1200,1500;N=(255,120,90);DK=(26,6,4);MU=(215,190,190)
im=bg(W,H,(26,8,14),(8,4,12),[(1050,120,300,(110,30,20)),(80,420,300,(70,0,90)),(1100,1400,300,(90,30,0))]);d=ImageDraw.Draw(im)
av(im,60,44,76);d.text((154,82),'XAVIER · ARI Operations',font=f('Bold',30),fill=WH,anchor='lm')
d.text((1140,82),'2026 IN MONEY',font=f('Bold',28),fill=Y,anchor='rm')
d.rounded_rectangle((60,150,1140,290),28,fill=N);d.text((600,220),'$320 BILLION',font=fd('Black',126),fill=DK,anchor='mm')
d.text((600,345),'SPENT BUYING STARTUPS THIS YEAR',font=fd('Black',52),fill=WH,anchor='mm')
rows=[('2024',113.1,'$113B','2,290'),('2025',228,'$228B','2,631'),('2026',320,'$320B+','2,509')]
base=1090;top=500
for i,(yr,v,t,n) in enumerate(rows):
    x=250+i*350;h=int((base-top)*v/320);hot=i==2
    d.rounded_rectangle((x-90,base-h,x+90,base),12,fill=N if hot else (150,92,92));d.rectangle((x-90,base-14,x+90,base),fill=N if hot else (150,92,92))
    d.text((x,base-h-40),t,font=fd('Black',64),fill=WH,anchor='mm')
    d.text((x,base+44),yr,font=fd('Black',48),fill=Y if hot else WH,anchor='mm')
    d.text((x,base+92),n+' startups bought',font=f('Medium',25),fill=MU,anchor='mm')
d.line((90,base,1110,base),fill=(150,120,120),width=2)
d.rounded_rectangle((60,1225,1140,1385),26,fill=(18,12,14),outline=N,width=4)
d.text((600,1278),'Almost $1 in every $5 was one deal:',font=f('Bold',38),fill=WH,anchor='mm')
d.text((600,1334),'SpaceX buying Cursor for $60 billion',font=f('Bold',42),fill=Y,anchor='mm')
for y,t in ((1424,'Money: startup buyouts with a public price. 2026 runs through mid-December.'),(1460,'Source: Crunchbase News, Dec 21, 2026')):d.text((600,y),t,font=f('Medium',24),fill=MU,anchor='mm')
im.save(O+'2026-12-28-startup-buyouts-by-year.png')
