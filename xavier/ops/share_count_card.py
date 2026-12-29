"""Draws "These stocks multiplied their shares in 2026" from site/share-counts-2026.json. Run from the repo root."""
import json
from PIL import Image, ImageDraw, ImageFont
F='/usr/share/fonts/opentype/inter/'
f=lambda w,s: ImageFont.truetype(F+f'Inter-{w}.otf',s)
fd=lambda w,s: ImageFont.truetype(F+f'InterDisplay-{w}.otf',s)
D=json.load(open('xavier/site/share-counts-2026.json'))
W,H=1200,1500;BG=(8,10,18);WH=(255,255,255);DIM=(150,158,182);R=(255,72,72);Y=(255,214,0);LINE=(34,40,60)
im=Image.new('RGB',(W,H),BG);d=ImageDraw.Draw(im)
T=lambda x,y,t,ft,c=WH,a='mm':d.text((x,y),t,font=ft,fill=c,anchor=a)
T(600,78,'If you owned 1% on January 1,',fd('Bold',58))
T(600,168,'YOU OWN THIS NOW',fd('Black',104),Y)
T(600,248,'US stocks whose share count multiplied the most, as of Sep 30',f('SemiBold',33),DIM)
T(60,318,'STOCK',f('Bold',24),DIM,'lm');T(700,318,'SHARE COUNT',f('Bold',24),DIM,'mm');T(1140,318,'YOUR 1% BECAME',f('Bold',24),DIM,'rm')
y=346
for i,r in enumerate(D['top'][:10]):
    d.rounded_rectangle((40,y,1160,y+92),16,fill=(18,22,38) if i%2==0 else (13,16,28))
    T(64,y+46,str(i+1),fd('Black',40),DIM,'lm')
    T(130,y+31,'$'+r['ticker'],fd('Black',38),WH,'lm')
    n=r['company'];ft=f('Medium',22)
    while d.textlength(n,font=ft)>400: n=n[:-2].rstrip()+'…'
    T(130,y+69,n,ft,DIM,'lm')
    T(700,y+46,f"{r['after']/r['before']:.0f}x",fd('Black',50),R)
    s=r['before']/r['after'];T(1136,y+46,f"{s:.3f}%",fd('Black',46),WH,'rm')
    y+=100
T(600,1376,f"{D['doubled']} companies at least doubled their share count in nine months.",f('Bold',32))
T(600,1418,'Dec 31, 2025 to Sep 30, 2026, adjusted for splits. Includes shares issued for mergers and debt.',f('Medium',21),DIM)
T(600,1446,f"Source: each company's SEC report. {D['compared']:,} Nasdaq and NYSE companies compared. Not advice to buy or sell.",f('Medium',19),DIM)
T(600,1478,'XAVIER · ARI Operations',f('Bold',22))
im.save('xavier/assets/posts/2026-12-29-most-diluted.png')
