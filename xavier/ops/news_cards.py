# Draws the ranked table, news card and who-is-next card. Copy and change the rows; run from the repo root.
# The news card needs a photo: save a Chrome zoom of a Wikimedia Commons image and set its path below.
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import glob
F='/usr/share/fonts/opentype/inter/'
def f(w,s): return ImageFont.truetype(F+f'Inter-{w}.otf',s)
def fd(w,s): return ImageFont.truetype(F+f'InterDisplay-{w}.otf',s)
O='xavier/assets/posts/'
AV=Image.open('xavier/assets/prof-x-avatar.png').convert('RGB')
def av(im,x,y,s):
    a=AV.resize((s,s),Image.LANCZOS); m=Image.new('L',(s*4,s*4),0); ImageDraw.Draw(m).ellipse((0,0,s*4-1,s*4-1),fill=255)
    im.paste(a,(x,y),m.resize((s,s),Image.LANCZOS))
def bg(W,H,top,bot,glows):
    g=Image.new('RGB',(1,H)); 
    for y in range(H): g.putpixel((0,y),tuple(int(a+(b-a)*y/H) for a,b in zip(top,bot)))
    im=g.resize((W,H)); q=Image.new('RGB',(W//4,H//4)); d=ImageDraw.Draw(q)
    for x,y,r,c in glows: d.ellipse(((x-r)//4,(y-r)//4,(x+r)//4,(y+r)//4),fill=c)
    q=q.filter(ImageFilter.GaussianBlur(45)).resize((W,H))
    from PIL import ImageChops
    return ImageChops.add(im,q)
G=(60,255,150);Y=(255,214,64);WH=(255,255,255)
# A: table
W,H=1200,1500
im=bg(W,H,(6,10,40),(3,4,22),[(1050,120,300,(0,110,90)),(80,420,300,(70,0,130)),(1100,1400,300,(80,60,0))]); d=ImageDraw.Draw(im)
av(im,60,44,76); d.text((154,82),'XAVIER · ARI Operations',font=f('Bold',30),fill=WH,anchor='lm')
d.text((1140,82),'DEC 12–18, 2026',font=f('Bold',28),fill=Y,anchor='rm')
d.rounded_rectangle((60,150,1140,290),28,fill=G); d.text((600,220),'$11.6 BILLION',font=fd('Black',128),fill=(4,14,30),anchor='mm')
d.text((600,345),'WENT TO 10 COMPANIES IN ONE WEEK',font=fd('Black',55),fill=WH,anchor='mm')
rows=[('Databricks','AI and data','$4B','$236B'),('Ramp','Company cards','$3B','$78B'),('Physical Intelligence','Robot brains','$1.5B','$20.6B'),('Cyera','Data security','$1B','$20B'),('ClickHouse','Databases for AI','$500M','$25B'),('Antares','Nuclear power','$465M*','$4B'),('Teamworks','Sports software','$390M','$2.1B'),('Shine Technologies','Fusion','$300M+*','Not shared'),('Airfield Bio','Biotech','$285M','Not shared'),('Goodfire','AI research','$200M','Not shared')]
y0=400;d.rounded_rectangle((50,y0,1150,1392),26,fill=(8,14,48),outline=G,width=4)
d.rounded_rectangle((50,y0,1150,y0+64),26,fill=G);d.rectangle((50,y0+36,1150,y0+64),fill=G)
for t,x,a in (('COMPANY',150,'lm'),('NEW MONEY',850,'rm'),('NOW WORTH',1115,'rm')): d.text((x,y0+33),t,font=f('Black',26),fill=(4,14,30),anchor=a)
rh=92
for i,(n,s,m,v) in enumerate(rows):
    y=y0+66+i*rh
    if i%2: d.rectangle((54,y,1146,y+rh-(8 if i==9 else 0)),fill=(14,22,66))
    c=y+rh//2
    d.text((98,c),str(i+1),font=fd('Black',44),fill=Y if i<3 else (150,165,215),anchor='mm')
    d.text((150,c-15),n,font=f('Bold',36),fill=WH,anchor='lm'); d.text((150,c+23),s,font=f('Medium',23),fill=(165,178,225),anchor='lm')
    d.text((850,c),m,font=fd('Black',48),fill=G,anchor='rm')
    d.text((1115,c),v,font=f('Bold',38 if v[0]=='$' else 25),fill=WH if v[0]=='$' else (140,152,200),anchor='rm')
d.text((600,1428),'*Includes debt. Company values as reported.',font=f('Medium',22),fill=(165,178,225),anchor='mm')
d.text((600,1462),'Source: Crunchbase News, Dec 18, 2026',font=f('Medium',22),fill=(165,178,225),anchor='mm')
im.save(O+'2026-12-26-top-10-money.png')
# B: news
W,H=1200,1500
im=Image.new('RGB',(W,H),(238,243,255));d=ImageDraw.Draw(im)
for i in range(22):
    for j in range(16):
        r=max(0,4-(i+j)*.13)
        if r>.5:d.ellipse((24+i*22-r,24+j*22-r,24+i*22+r,24+j*22+r),fill=(150,165,215))
av(im,413,40,56);d.text((482,68),'XAVIER · ARI Operations',font=f('Bold',26),fill=(20,24,50),anchor='lm')
d.text((600,170),'Databricks Is Now Worth',font=fd('Bold',68),fill=(10,12,30),anchor='mm')
d.text((600,300),'$236 BILLION',font=fd('Black',150),fill=(0,130,75),anchor='mm')
d.text((600,415),'It was $62 billion two years ago',font=fd('Bold',58),fill=(10,12,30),anchor='mm')
p=Image.open(sorted(glob.glob('/tmp/claude-tool-results/*/*762d4604.png'))[0]).convert('RGB').crop((0,0,931,733))
p=p.resize((1296,1020),Image.LANCZOS).crop((48,0,1248,1020));im.paste(p,(0,480))
ov=Image.new('L',(1,340));[ov.putpixel((0,k),int(240*min(1,k/90))) for k in range(340)]
im.paste(Image.new('RGB',(W,370),(4,10,26)),(0,1130),ov.resize((W,370)));d=ImageDraw.Draw(im)
pts=[('Dec 2024','$62B'),('Feb 2026','$134B'),('Jul 2026','$188B'),('Dec 2026','$236B')]
for k,(a,b) in enumerate(pts):
    x=300+k*250 if 0 else 165+k*290
    d.text((x,1330),b,font=fd('Black',68 if k==3 else 60),fill=G if k==3 else WH,anchor='mm');d.text((x,1388),a,font=f('SemiBold',28),fill=(200,212,240),anchor='mm')
    if k<3:
        q=x+(145 if k<2 else 132);d.polygon([(q-12,1312),(q+12,1330),(q-12,1348)],fill=G)
d.rounded_rectangle((44,1172,262,1262),18,fill=(225,30,50));d.text((153,1217),'NEWS',font=fd('Black',62),fill=WH,anchor='mm')
d.text((285,1217),'Ali Ghodsi, co-founder and CEO',font=f('SemiBold',32),fill=WH,anchor='lm')
d.text((600,1452),'Sources: TechCrunch, The Next Web. Photo: Databricks Comms, CC BY-SA 4.0, cropped, via Wikimedia Commons',font=f('Medium',20),fill=(175,190,225),anchor='mm')
im.save(O+'2026-12-27-databricks-236b.png')
# C: Wonder
W,H=1200,1200
im=bg(W,H,(40,8,20),(14,4,12),[(1050,150,320,(130,40,0)),(100,1050,320,(90,0,60))]);d=ImageDraw.Draw(im)
O2=(255,150,60)
av(im,60,48,76);d.text((154,86),'XAVIER · ARI Operations',font=f('Bold',30),fill=WH,anchor='lm')
d.rounded_rectangle((900,52,1140,120),16,fill=O2);d.text((1020,86),'WHO IS NEXT?',font=f('Black',26),fill=(30,8,10),anchor='mm')
d.text((60,215),'The company that owns Grubhub',font=fd('Bold',62),fill=WH,anchor='lm')
d.text((60,290),'could be back for more money',font=fd('Bold',62),fill=WH,anchor='lm')
for k,(a,b,c) in enumerate([('$650M','new money in July 2026','at a $9 billion value before the new cash'),('13','funding filings with the SEC','from Wonder Group, run by Marc Lore'),('37%','our odds of another within 90 days','#6 of the 200 US companies we rank')]):
    y=365+k*232;d.rounded_rectangle((60,y,1140,y+210),24,fill=(54,16,34),outline=O2,width=3)
    d.text((95,y+105),a,font=fd('Black',104),fill=O2 if k<2 else G,anchor='lm')
    x=540;d.text((x,y+80),b,font=f('Bold',33),fill=WH,anchor='lm');d.text((x,y+132),c,font=f('Medium',28),fill=(232,196,205),anchor='lm')
d.text((600,1092),'A forecast, not a guarantee. Not investment advice.',font=f('SemiBold',26),fill=(232,196,205),anchor='mm')
d.text((600,1134),'Sources: Wonder press release, SEC filings, Xavier forecast of Dec 26, 2026',font=f('Medium',22),fill=(200,160,172),anchor='mm')
im.save(O+'2026-12-28-wonder-next.png')
s=Image.new('RGB',(1800,800))
for k,n in enumerate(['2026-12-26-top-10-money','2026-12-27-databricks-236b','2026-12-28-wonder-next']):
    t=Image.open(O+n+'.png');t.thumbnail((600,800),Image.LANCZOS);s.paste(t,(k*600,0))
s.save('/tmp/xavier-sheet.png')
