# "Who won 2026?" card: how nine tech fortunes changed over the year. Run from the repo root.
# Figures: Forbes estimates for Jan 1 and Dec 22, 2026, as listed by IBT on Yahoo Finance.
exec(open('xavier/ops/news_cards.py').read().split('# A: table')[0])  # fonts, avatar, background
ROWS = [('Elon Musk', 'SpaceX, Tesla', 726, 952.5), ('Jeff Bezos', 'Amazon, Blue Origin', 242, 387), ('Michael Dell', 'Dell', 139, 214.2),
        ('Mark Zuckerberg', 'Meta', 226, 247.8), ('Steve Ballmer', 'Microsoft', 147, 145.7), ('Sergey Brin', 'Google', 237, 220.7),
        ('Larry Page', 'Google', 257, 239.7), ('Jensen Huang', 'Nvidia', 162, 123.7), ('Larry Ellison', 'Oracle', 245, 161.7)]
r0 = lambda v: int(v + .5)  # 226.5 reads 227, like the headline
RED = (255, 92, 108); BLUE = (165, 178, 225); INK = (4, 14, 30)
net = sum(b - a for _, _, a, b in ROWS); assert round(net) == 312, net
W, H = 1200, 1500
im = bg(W, H, (6, 10, 40), (3, 4, 22), [(1050, 120, 300, (0, 110, 90)), (80, 420, 300, (70, 0, 130)), (1100, 1400, 300, (110, 10, 30))]); d = ImageDraw.Draw(im)
av(im, 60, 44, 76); d.text((154, 82), 'XAVIER · ARI Operations', font=f('Bold', 30), fill=WH, anchor='lm')
d.text((1140, 82), '2026', font=f('Bold', 32), fill=Y, anchor='rm')
d.text((600, 190), 'WHO WON 2026?', font=fd('Black', 118), fill=WH, anchor='mm')
d.rounded_rectangle((60, 268, 590, 378), 24, fill=G); d.text((325, 324), 'MUSK +$227B', font=fd('Black', 66), fill=INK, anchor='mm')
d.rounded_rectangle((610, 268, 1140, 378), 24, fill=RED); d.text((875, 324), 'ELLISON -$83B', font=fd('Black', 64), fill=INK, anchor='mm')
y0, rh = 415, 106
d.rounded_rectangle((50, y0, 1150, y0 + 66 + rh * 9 + 6), 26, fill=(8, 14, 48), outline=Y, width=4)
d.rounded_rectangle((50, y0, 1150, y0 + 64), 26, fill=Y); d.rectangle((50, y0 + 36, 1150, y0 + 64), fill=Y)
for t, x, a in (('WHO', 90, 'lm'), ('CHANGE IN 2026', 810, 'rm'), ('NOW WORTH', 1115, 'rm')):
    d.text((x, y0 + 33), t, font=f('Black', 26), fill=INK, anchor=a)
for i, (n, s, a, b) in enumerate(ROWS):
    y = y0 + 65 + i * rh; m = y + rh // 2; c = b - a
    if i % 2: d.rectangle((54, y, 1146, y + rh), fill=(14, 22, 66))
    d.text((90, m - 17), n, font=f('Bold', 40), fill=WH, anchor='lm'); d.text((90, m + 27), s, font=f('Medium', 25), fill=BLUE, anchor='lm')
    t = f'${r0(round(abs(c), 1))}B'; col = G if c > 0 else RED
    d.text((810, m), t, font=fd('Black', 56), fill=col, anchor='rm')
    x = 810 - d.textlength(t, font=fd('Black', 56)) - 40
    d.polygon([(x - 20, m + 15), (x + 20, m + 15), (x, m - 17)] if c > 0 else [(x - 20, m - 15), (x + 20, m - 15), (x, m + 17)], fill=col)
    d.text((1115, m), f'${r0(b)}B', font=f('Bold', 42), fill=WH, anchor='rm')
d.text((600, 1463), 'Forbes estimates, Jan 1 to Dec 22, 2026, via IBT and Yahoo Finance.', font=f('Medium', 24), fill=BLUE, anchor='mm')
im.save(O + '2026-12-28-who-won-2026.png')
