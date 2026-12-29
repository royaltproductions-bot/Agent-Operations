# Draws the link preview for the stock dilution page. Run from the repo root.
exec(open('xavier/ops/news_cards.py').read().split('# A: table')[0])
N=(255,196,0);SUB=(200,190,225);W,H=1200,630
im=bg(W,H,(26,16,54),(10,6,24),[(1050,120,260,(90,60,0)),(80,560,260,(60,0,110))]);d=ImageDraw.Draw(im)
av(im,60,48,76);d.text((154,86),'XAVIER · ARI Operations',font=f('Bold',30),fill=WH,anchor='lm')
d.text((60,235),'Will your stock',font=fd('Black',118),fill=WH,anchor='lm');d.text((60,360),'be diluted?',font=fd('Black',118),fill=N,anchor='lm')
d.text((60,480),'200 companies most likely to sell new shares next.',font=f('Medium',40),fill=SUB,anchor='lm')
d.text((60,545),'Type a ticker. Free, no signup.',font=f('Medium',34),fill=SUB,anchor='lm')
im.save('xavier/assets/og-dilution.png')
