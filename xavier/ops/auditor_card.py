# Draws the 401(k) auditor ranking post card and the page's link preview from site/auditors-2025.json.
# Run from the repo root: python3 xavier/ops/auditor_card.py
import json, re
exec(open('xavier/ops/news_cards.py').read().split('# A: table')[0])  # fonts, avatar, background
D = json.load(open('xavier/site/auditors-2025.json'))
BLUE = (165, 178, 225); INK = (20, 12, 30)
short = lambda s: re.sub(r",? (LLP|LLC|PLLC|PC|P\.C\.|LTD\.?)$", "", s)
BIG4 = [f for f in D['list'] if re.match(r'(Deloitte|Ernst|Pricewaterhouse|KPMG)', f[0]) and f[1] > 50]


def fit(d, xy, t, weight, size, width, fill, anchor='mm'):
    while d.textlength(t, font=fd(weight, size)) > width:
        size -= 2
    d.text(xy, t, font=fd(weight, size), fill=fill, anchor=anchor)


W, H = 1200, 1500
im = bg(W, H, (6, 10, 40), (3, 4, 22), [(1050, 120, 300, (0, 70, 130)), (80, 420, 300, (90, 0, 110)), (1100, 1400, 300, (0, 80, 50))]); d = ImageDraw.Draw(im)
av(im, 60, 44, 76); d.text((154, 82), 'XAVIER · ARI Operations', font=f('Bold', 30), fill=WH, anchor='lm')
d.text((1140, 82), '2025 PLAN YEAR', font=f('Bold', 28), fill=Y, anchor='rm')
fit(d, (600, 190), 'WHO AUDITS THE MOST 401(k)s?', 'Black', 76, 1080, WH)
d.rounded_rectangle((60, 250, 1140, 350), 26, fill=Y); fit(d, (600, 301), "NOBODY FROM THE BIG FOUR MAKES THE TOP 25", 'Black', 50, 1020, INK)
assert len(BIG4) == 4 and min(f[2] for f in BIG4) > 25
y0, rh = 390, 80; end = y0 + 66 + rh * 10 + 6
d.rounded_rectangle((50, y0, 1150, end), 26, fill=(8, 14, 48), outline=G, width=4)
d.rounded_rectangle((50, y0, 1150, y0 + 64), 26, fill=G); d.rectangle((50, y0 + 36, 1150, y0 + 64), fill=G)
for t, x, a in (('ACCOUNTING FIRM', 150, 'lm'), ('401(k) PLANS AUDITED', 1115, 'rm')):
    d.text((x, y0 + 33), t, font=f('Black', 26), fill=(4, 14, 30), anchor=a)
for i, r in enumerate(D['list'][:10]):
    y = y0 + 66 + i * rh; m = y + rh // 2
    if i % 2: d.rectangle((54, y, 1146, y + rh - (8 if i == 9 else 0)), fill=(14, 22, 66))
    d.text((98, m), str(r[2]), font=fd('Black', 42), fill=Y if i < 3 else (150, 165, 215), anchor='mm')
    fit(d, (150, m), short(r[0]), 'Bold', 40, 700, WH, 'lm')
    d.text((1115, m), f'{r[1]:,}', font=fd('Black', 48), fill=G, anchor='rm')
names = {'Deloitte': 'Deloitte', 'Ernst': 'EY', 'Pricewaterhouse': 'PwC', 'KPMG': 'KPMG'}
line = '   '.join(f"{next(v for k, v in names.items() if f_[0].startswith(k))} #{f_[2]}" for f_ in BIG4)
fit(d, (600, end + 60), 'Big Four:   ' + line, 'Bold', 44, 1060, Y)
d.text((600, 1412), f"{D['plans']:,} plans, {D['firms']:,} firms. A bigger count means more plans, not better work.", font=f('Medium', 25), fill=BLUE, anchor='mm')
d.text((600, 1450), 'Source: company 401(k) reports filed with the US Labor Department', font=f('Medium', 25), fill=BLUE, anchor='mm')
im.save(O + '2026-12-28-top-auditors.png')

W, H = 1200, 630
im = bg(W, H, (6, 10, 40), (3, 4, 22), [(1050, 80, 260, (0, 70, 130)), (80, 500, 260, (90, 0, 110))]); d = ImageDraw.Draw(im)
av(im, 60, 40, 70); d.text((146, 75), 'XAVIER · ARI Operations', font=f('Bold', 30), fill=WH, anchor='lm')
fit(d, (600, 210), 'WHO AUDITS THE MOST', 'Black', 88, 1080, WH)
fit(d, (600, 305), '401(k)s IN YOUR STATE?', 'Black', 88, 1080, WH)
d.rounded_rectangle((60, 385, 1140, 505), 26, fill=Y); fit(d, (600, 446), "LOOK UP ANY FIRM'S RANK, FREE", 'Black', 62, 1010, INK)
d.text((600, 565), 'Accounting firms ranked by 401(k) plans audited, all 50 states', font=f('Medium', 30), fill=BLUE, anchor='mm')
im.save('xavier/assets/og-auditors.png')
