# Draws the picture for the "before its funding makes the news" article from site/report-2026.json.
# Run from the repo root: python3 xavier/ops/before_news_card.py
import json
exec(open('xavier/ops/news_cards.py').read().split('# A: table')[0])  # fonts, avatar, background
D = json.load(open('xavier/site/report-2026.json')); s = D['sizes']
BLUE = (165, 178, 225); INK = (20, 12, 30)
through = 'Through ' + __import__('datetime').date.fromisoformat(D['asOf']).strftime('%b %-d, %Y')


def fit(d, xy, t, weight, size, width, fill):
    while d.textlength(t, font=fd(weight, size)) > width:
        size -= 2
    d.text(xy, t, font=fd(weight, size), fill=fill, anchor='mm')


W, H = 1200, 675
im = bg(W, H, (6, 10, 40), (3, 4, 22), [(1050, 80, 260, (0, 70, 130)), (80, 560, 260, (90, 0, 110))]); d = ImageDraw.Draw(im)
av(im, 50, 30, 64); d.text((130, 62), 'XAVIER · ARI Operations', font=f('Bold', 28), fill=WH, anchor='lm')
fit(d, (600, 150), f"{D['companies']:,} COMPANIES GOT FUNDED IN 2026", 'Black', 64, 1090, WH)
for x, n, a, b, c in ((50, s[4]['companies'], 'got $100M or more', 'You read about these', BLUE),
                      (620, sum(z['companies'] for z in s[:3]), 'got under $25M', 'Hardly anyone calls these', Y)):
    d.rounded_rectangle((x, 220, x + 530, 580), 28, fill=(8, 14, 48), outline=c, width=5)
    fit(d, (x + 265, 330), f'{n:,}', 'Black', 170, 480, c)
    fit(d, (x + 265, 448), a, 'Black', 48, 480, WH)
    fit(d, (x + 265, 522), b, 'Bold', 36, 480, G if c == Y else BLUE)
d.text((600, 628), f'New private funding reported by US companies. {through}. Source: SEC filings.', font=f('Medium', 25), fill=BLUE, anchor='mm')
im.save(O + '2026-12-30-before-the-news.png')
