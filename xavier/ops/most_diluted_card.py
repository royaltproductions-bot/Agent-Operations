# Draws the link preview for the most diluted stocks of 2026 page. Run from the repo root.
exec(open('xavier/ops/news_cards.py').read().split('# A: table')[0])
N=(255,196,0);SUB=(200,190,225);W,H=1200,630
im=bg(W,H,(26,16,54),(10,6,24),[(1050,120,260,(90,60,0)),(80,560,260,(60,0,110))]);d=ImageDraw.Draw(im)
av(im,60,48,76);d.text((154,86),'XAVIER · ARI Operations',font=f('Bold',30),fill=WH,anchor='lm')
d.text((60,235),'Most diluted',font=fd('Black',118),fill=WH,anchor='lm');d.text((60,360),'stocks of 2026',font=fd('Black',118),fill=N,anchor='lm')
d.text((60,480),'The 50 biggest share count jumps on Nasdaq and NYSE.',font=f('Medium',40),fill=SUB,anchor='lm')
d.text((60,545),'Type a ticker. Free, no signup.',font=f('Medium',34),fill=SUB,anchor='lm')
im.save('xavier/assets/og-most-diluted.png')
