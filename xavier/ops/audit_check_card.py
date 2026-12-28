# Draws the link preview for the 401(k) audit check page. Run from the repo root.
exec(open('xavier/ops/news_cards.py').read().split('# A: table')[0])
N=(255,196,0);SUB=(200,190,225)
W,H=1200,630
im=bg(W,H,(26,16,54),(10,6,24),[(1050,120,260,(90,60,0)),(80,560,260,(60,0,110))]);d=ImageDraw.Draw(im)
av(im,60,48,76);d.text((154,86),'XAVIER · ARI Operations',font=f('Bold',30),fill=WH,anchor='lm')
d.text((60,235),'Does your 401(k)',font=fd('Black',118),fill=WH,anchor='lm');d.text((60,360),'need an audit?',font=fd('Black',118),fill=N,anchor='lm')
d.text((60,480),'One count on January 1 decides it.',font=f('Medium',40),fill=SUB,anchor='lm')
d.text((60,545),'Three questions. Free, no signup.',font=f('Medium',34),fill=SUB,anchor='lm')
im.save('xavier/assets/og-audit-check.png')
# Post card: the January 1 count
DK=(28,19,0)
W,H=1200,1500
im=bg(W,H,(26,16,54),(10,6,24),[(1050,120,300,(90,60,0)),(80,420,300,(60,0,110)),(1100,1400,300,(80,50,0))]);d=ImageDraw.Draw(im)
av(im,60,44,76);d.text((154,82),'XAVIER · ARI Operations',font=f('Bold',30),fill=WH,anchor='lm')
d.text((1140,82),'JANUARY 1',font=f('Bold',28),fill=N,anchor='rm')
d.rounded_rectangle((60,150,1140,290),28,fill=N);d.text((600,220),'$5,000 TO $15,000',font=fd('Black',102),fill=DK,anchor='mm')
d.text((600,345),'OR MORE FOR A 401(k) AUDIT. DO YOU NEED ONE?',font=fd('Black',42),fill=WH,anchor='mm')
d.text((600,415),'How many people have money in your company 401(k) on January 1?',font=f('Medium',31),fill=SUB,anchor='mm')
y0=470;d.rounded_rectangle((50,y0,1150,1330),26,fill=(18,12,38),outline=N,width=4)
d.rounded_rectangle((50,y0,1150,y0+70),26,fill=N);d.rectangle((50,y0+40,1150,y0+70),fill=N)
for t,x,a in (('PEOPLE WITH A BALANCE',90,'lm'),('AUDIT FOR 2027?',1110,'rm')):d.text((x,y0+36),t,font=f('Black',26),fill=DK,anchor=a)
rows=[('Under 100','A small plan','NO'),('100 to 120','If you filed as a small plan last year','NO*'),('100 to 120','If you filed as a large plan last year','YES'),('Over 120','A large plan, no way around it','YES')]
rh=196
for i,(n,s,m) in enumerate(rows):
    y=y0+72+i*rh
    if i%2:d.rectangle((54,y,1146,y+rh-(10 if i==3 else 0)),fill=(36,26,66))
    c=y+rh//2
    d.text((90,c-24),n,font=fd('Black',76),fill=WH,anchor='lm');d.text((90,c+42),s,font=f('Medium',30),fill=SUB,anchor='lm')
    d.text((1110,c),m,font=fd('Black',96),fill=N if m[0]=='Y' else (120,230,160),anchor='rm')
for y,t in ((1368,'*As long as you keep filing as a small plan. First-year plans count on their last day.'),(1406,'People who left the company still count if their money is in the plan.'),(1452,'Plans that run January to December. Sources: US Labor Department, Gusto')):d.text((600,y),t,font=f('Medium',24),fill=SUB,anchor='mm')
im.save(O+'2026-12-28-january-1-count.png')
