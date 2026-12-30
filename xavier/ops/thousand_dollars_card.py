# Draws "What $1,000 from January 1 is worth now" (stocks, gold, crypto). Run from the repo root.
exec(open('xavier/ops/news_cards.py').read().split('# A: table')[0])  # fonts, avatar, background
BLUE = (165, 178, 225); RED = (255, 92, 104)
rows = [('Nasdaq 100 fund', 'QQQ', 1093, G), ('S&P 500 fund', 'SPY', 1070, G),
        ('Cash in a shoebox', 'Did nothing. Beat six of these.', 1000, Y),
        ('Gold fund', 'GLD', 828, RED), ('Bitcoin', 'BTC', 535, RED), ('Ethereum', 'ETH', 506, RED),
        ('Dogecoin', 'DOGE', 415, RED), ('XRP', 'XRP', 414, RED), ('Trump coin*', 'TRUMP', 158, RED)]
W, H = 1200, 1500
im = bg(W, H, (6, 10, 40), (3, 4, 22), [(1050, 120, 300, (0, 90, 90)), (80, 520, 300, (80, 0, 110)), (1100, 1400, 300, (110, 10, 30))]); d = ImageDraw.Draw(im)
av(im, 60, 44, 76); d.text((154, 82), 'XAVIER · ARI Operations', font=f('Bold', 30), fill=WH, anchor='lm')
d.text((1140, 82), '2026 SCOREBOARD', font=f('Bold', 28), fill=Y, anchor='rm')
d.rounded_rectangle((60, 150, 1140, 290), 28, fill=Y)
d.text((600, 220), '$1,000 ON JANUARY 1', font=fd('Black', 90), fill=(20, 12, 30), anchor='mm')
d.text((600, 345), 'HERE IS WHAT IT IS WORTH NOW', font=fd('Black', 58), fill=WH, anchor='mm')
y0, rh = 400, 107
d.rounded_rectangle((50, y0, 1150, y0 + 9 * rh + 14), 26, fill=(8, 14, 48), outline=Y, width=4)
for i, (n, s, v, c) in enumerate(rows):
    y = y0 + 7 + i * rh; m = y + rh // 2
    if v == 1000: d.rectangle((54, y, 1146, y + rh), fill=(58, 48, 14))
    elif i % 2: d.rectangle((54, y, 1146, y + rh), fill=(14, 22, 66))
    d.text((90, m - 16), n, font=f('Bold', 38), fill=WH, anchor='lm')
    d.text((90, m + 25), s, font=f('Medium', 23), fill=BLUE if v != 1000 else Y, anchor='lm')
    d.rounded_rectangle((560, m - 24, 560 + round(330 * v / 1093), m + 24), 10, fill=c)
    d.text((1115, m), f'${v:,}', font=fd('Black', 60), fill=c, anchor='rm')
d.text((600, 1413), 'From the Dec 31, 2025 close to Dec 23, 2026. *Trump coin as of Dec 29.', font=f('Medium', 24), fill=BLUE, anchor='mm')
d.text((600, 1450), 'Sources: Benzinga Pro, 24/7 Wall St. Before fees and dividends. Not advice.', font=f('Medium', 24), fill=BLUE, anchor='mm')
im.save(O + '2026-12-30-thousand-dollars.png')
