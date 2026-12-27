# Draws the "2026 in numbers" post card and the page's link preview from site/report-2026.json.
# Run from the repo root: python3 xavier/ops/report_card.py
import json
exec(open('xavier/ops/news_cards.py').read().split('# A: table')[0])  # fonts, avatar, background
D = json.load(open('xavier/site/report-2026.json'))
BLUE = (165, 178, 225); INK = (20, 12, 30)
usd = lambda v: f'${v/1e9:.1f} BILLION' if v >= 999.5e6 else f'${v/1e6:.3g} MILLION' if v >= 999500 else f'${round(v, -3):,.0f}'
pc = lambda x: 'under 1%' if 0 < x < .01 else f'{x*100:.0f}%'
name = lambda s: 'Under $1M' if not s['low'] else '$100M or more' if s['high'] > 1e12 else f"${s['low']/1e6:.0f}M to ${s['high']/1e6:.0f}M"
through = 'Through ' + __import__('datetime').date.fromisoformat(D['asOf']).strftime('%b %-d, %Y')


def fit(d, xy, t, weight, size, width, fill):
    while d.textlength(t, font=fd(weight, size)) > width:
        size -= 2
    d.text(xy, t, font=fd(weight, size), fill=fill, anchor='mm')


W, H = 1200, 1500
im = bg(W, H, (6, 10, 40), (3, 4, 22), [(1050, 120, 300, (0, 70, 130)), (80, 420, 300, (90, 0, 110)), (1100, 1400, 300, (0, 80, 50))]); d = ImageDraw.Draw(im)
av(im, 60, 44, 76); d.text((154, 82), 'XAVIER · ARI Operations', font=f('Bold', 30), fill=WH, anchor='lm')
d.text((1140, 82), '2026', font=f('Bold', 32), fill=G, anchor='rm')
fit(d, (600, 185), 'HALF THE COMPANIES THAT GOT', 'Black', 66, 1080, WH)
fit(d, (600, 258), 'FUNDED IN 2026 GOT THIS OR LESS', 'Black', 66, 1080, WH)
d.rounded_rectangle((60, 312, 1140, 462), 28, fill=Y); fit(d, (600, 388), usd(D['median']), 'Black', 130, 1020, INK)
y0 = 510; rh = 146; end = y0 + 66 + rh * 5 + 6
d.rounded_rectangle((50, y0, 1150, end), 26, fill=(8, 14, 48), outline=Y, width=4)
d.rounded_rectangle((50, y0, 1150, y0 + 64), 26, fill=Y); d.rectangle((50, y0 + 36, 1150, y0 + 64), fill=Y)
for t, x, a in (('THEY GOT', 90, 'lm'), ('COMPANIES', 790, 'rm'), ('OF ALL THE MONEY', 1115, 'rm')):
    d.text((x, y0 + 33), t, font=f('Black', 26), fill=INK, anchor=a)
for i, s in enumerate(D['sizes']):
    y = y0 + 65 + i * rh; m = y + rh // 2
    if i % 2: d.rectangle((54, y, 1146, y + rh), fill=(14, 22, 66))
    d.text((90, m), name(s), font=f('Bold', 44), fill=WH, anchor='lm')
    d.text((790, m), f"{s['companies']:,}", font=fd('Black', 54), fill=WH, anchor='rm')
    d.text((1115, m), pc(s['total'] / D['total']), font=fd('Black', 60 if s['total'] / D['total'] >= .01 else 44), fill=G, anchor='rm')
d.text((600, 1402), f"{D['companies']:,} US companies that reported new private funding. {through}.", font=f('Medium', 25), fill=BLUE, anchor='mm')
d.text((600, 1440), 'Source: company filings with the SEC. Some totals include converted notes.', font=f('Medium', 25), fill=BLUE, anchor='mm')
im.save(O + '2026-12-27-year-in-money.png')

W, H = 1200, 630
im = bg(W, H, (6, 10, 40), (3, 4, 22), [(1050, 80, 260, (0, 70, 130)), (80, 500, 260, (90, 0, 110))]); d = ImageDraw.Draw(im)
av(im, 60, 40, 70); d.text((146, 75), 'XAVIER · ARI Operations', font=f('Bold', 30), fill=WH, anchor='lm')
fit(d, (600, 210), 'HOW MUCH MONEY DO', 'Black', 88, 1080, WH)
fit(d, (600, 305), 'COMPANIES REALLY GET?', 'Black', 88, 1080, WH)
d.rounded_rectangle((60, 385, 1140, 505), 26, fill=Y); fit(d, (600, 446), 'SEE HOW YOURS COMPARES, FREE', 'Black', 62, 1010, INK)
d.text((600, 565), f"{D['companies']:,} US companies funded in 2026, by state and industry", font=f('Medium', 30), fill=BLUE, anchor='mm')
im.save('xavier/assets/og-report.png')
