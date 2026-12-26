# Draws the "top money winner by state" table from the Money Map data. Run from the repo root.
# Pick the states and the output name below; everything else comes from the data file.
import json
exec(open('xavier/ops/news_cards.py').read().split('# A: table')[0])  # fonts, avatar, background
D = json.load(open('xavier/site/money-map-2026.json'))
OUT = '2026-12-29-state-winners.png'
NAMES = {'X.AI Holdings Corp.': 'xAI (Elon Musk)', 'TBC - The Boring Co': 'The Boring Co. (Elon Musk)', 'Ramp Business Corp': 'Ramp', 'Crusoe Inc.': 'Crusoe',
         'Stoke Space Technologies, Inc.': 'Stoke Space', 'Vulcan Elements Holdings Corp.': 'Vulcan Elements', 'Lovable Labs Inc': 'Lovable',
         'Curaleaf Holdings, Inc.': 'Curaleaf', 'Send Cut Send, Inc.': 'SendCutSend', 'Pathos AI, Inc.': 'Pathos AI'}
WHAT = {'CA': ('California', 'AI'), 'CO': ('Colorado', 'AI data centers'), 'TX': ('Texas', 'Tunnels'), 'NY': ('New York', 'Company cards'), 'WA': ('Washington', 'Rockets'),
        'NC': ('North Carolina', 'Rare earth magnets'), 'MA': ('Massachusetts', 'AI app builder'), 'CT': ('Connecticut', 'Cannabis'), 'NV': ('Nevada', 'Custom metal parts'), 'IL': ('Illinois', 'AI for cancer drugs')}
usd = lambda v: f'${v/1e9:.1f}B' if v >= 1e9 else f'${v/1e6:.0f}M'
rows = sorted(((s, D['states'][s]['top'][0]) for s in WHAT), key=lambda r: -r[1]['total'])
W, H = 1200, 1500
im = bg(W, H, (6, 10, 40), (3, 4, 22), [(1050, 120, 300, (0, 70, 130)), (80, 420, 300, (90, 0, 110)), (1100, 1400, 300, (0, 80, 50))]); d = ImageDraw.Draw(im)
av(im, 60, 44, 76); d.text((154, 82), 'XAVIER · ARI Operations', font=f('Bold', 30), fill=WH, anchor='lm')
d.text((1140, 82), '2026', font=f('Bold', 32), fill=G, anchor='rm')
d.text((600, 190), 'WHO GOT THE MOST MONEY', font=fd('Black', 74), fill=WH, anchor='mm')
d.rounded_rectangle((60, 245, 1140, 355), 26, fill=Y); d.text((600, 301), 'IN YOUR STATE?', font=fd('Black', 92), fill=(20, 12, 30), anchor='mm')
y0 = 395; d.rounded_rectangle((50, y0, 1150, 1392), 26, fill=(8, 14, 48), outline=Y, width=4)
d.rounded_rectangle((50, y0, 1150, y0 + 64), 26, fill=Y); d.rectangle((50, y0 + 36, 1150, y0 + 64), fill=Y)
for t, x, a in (('STATE', 90, 'lm'), ('BIGGEST WINNER', 430, 'lm'), ('NEW MONEY', 1115, 'rm')): d.text((x, y0 + 33), t, font=f('Black', 26), fill=(20, 12, 30), anchor=a)
rh = 93
for i, (s, c) in enumerate(rows):
    y = y0 + 65 + i * rh
    if i % 2: d.rectangle((54, y, 1146, y + rh - (8 if i == 9 else 0)), fill=(14, 22, 66))
    m = y + rh // 2
    d.text((90, m), WHAT[s][0], font=f('Bold', 36), fill=WH, anchor='lm')
    d.text((430, m - 15), NAMES[c['company']], font=f('Bold', 36), fill=Y if i < 3 else WH, anchor='lm'); d.text((430, m + 23), WHAT[s][1], font=f('Medium', 23), fill=(165, 178, 225), anchor='lm')
    d.text((1115, m), usd(c['total']), font=fd('Black', 50), fill=G, anchor='rm')
d.text((600, 1428), 'Money reported as sold in new private funding filings, through Dec 26, 2026. 10 states shown.', font=f('Medium', 22), fill=(165, 178, 225), anchor='mm')
d.text((600, 1462), 'Source: company filings with the SEC. Some totals include converted notes.', font=f('Medium', 22), fill=(165, 178, 225), anchor='mm')
im.save(O + OUT)
