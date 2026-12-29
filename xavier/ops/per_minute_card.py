"""Draws the "what one minute of their year was worth" card: founder photo, huge $ per minute, everyday comparisons.
Usage, from the repo root: python3 xavier/ops/per_minute_card.py <photo screenshot> <out.png>. Change the inputs for a new person."""
import sys
exec(open('xavier/ops/news_cards.py').read().split('# A: table')[0])
GAIN=952.5e9-726e9; DAYS=355          # Forbes estimates, Jan 1 to Dec 22, 2026, via IBT
HOUSE=409_400; INCOME=87_460          # NAR, Nov 2026 median; Census, 2025 median household
MIN=GAIN/DAYS/1440; SEC=MIN/60; DAY=MIN*1440
print(MIN,SEC,DAY,INCOME/SEC,HOUSE/SEC,DAY/HOUSE)
assert round(MIN,-3)==443_000 and round(INCOME/SEC)==12 and MIN>HOUSE and DAY/HOUSE>1500
W,H=1200,1500;BG=(8,10,22);DIM=(165,172,196);BOX=(24,28,46)
im=Image.new('RGB',(W,H),BG);d=ImageDraw.Draw(im)
p=Image.open(sys.argv[1]).convert('RGB').crop((0,0,1060,600)).resize((1200,679),Image.LANCZOS);im.paste(p,(0,0))
fade=Image.new('L',(1,679));[fade.putpixel((0,y),max(0,min(255,int((y-430)/235*255)))) for y in range(679)]
im.paste(Image.new('RGB',(W,679),BG),(0,0),fade.resize((W,679)))
d.rounded_rectangle((60,48,372,112),14,fill=G);d.text((216,80),'2026 IN MONEY',font=f('Black',32),fill=BG,anchor='mm')
d.text((600,648),"Elon Musk's fortune grew by about",font=fd('Bold',58),fill=WH,anchor='mm')
d.text((600,794),'$443,000',font=fd('Black',208),fill=G,anchor='mm')
d.text((600,925),'every minute of 2026, asleep or awake',font=fd('Bold',50),fill=WH,anchor='mm')
rows=[('12 seconds','What a typical US household earns in a year','$87,460'),
      ('56 seconds','The price of a typical US home','$409,400'),
      ('1 day','Enough for about 1,550 of those homes','$638M')]
assert 55<HOUSE/SEC<56 and 1550<DAY/HOUSE<1560
for i,(a,b,c) in enumerate(rows):
    y=985+i*122;d.rounded_rectangle((60,y,1140,y+108),20,fill=BOX)
    d.text((90,y+36),a,font=fd('Black',42),fill=G,anchor='lm');d.text((90,y+79),b,font=f('Medium',28),fill=DIM,anchor='lm')
    d.text((1112,y+54),c,font=fd('Black',56),fill=WH,anchor='rm')
for i,t in enumerate(('Paper wealth, not pay. Forbes estimates, Jan 1 to Dec 22: $726B to $952.5B, averaged over 355 days.',
  'Sources: Forbes via IBT, Census Bureau, National Association of Realtors. Photo: Gage Skidmore, CC BY-SA 4.0, cropped.')):
    d.text((600,1372+i*30),t,font=f('Medium',20),fill=DIM,anchor='mm')
av(im,405,1432,46);d.text((464,1455),'XAVIER · ARI Operations',font=f('Bold',26),fill=WH,anchor='lm')
im.save(sys.argv[2])
