"""Draws "new money, and what they said they'll spend it on": just-funded startups for people who sell to startups.
Edit ROWS by hand from each company's announcement. Usage from the repo root: python3 xavier/ops/spend_plans_card.py <out.png>
Sources (Dec 14-21, 2026): thenextweb.com (Antares), citybiz.co (Apkudo), netboxlabs.com (NetBox Labs), thesaasnews.com
(Ellipsis Health, Aurascape, Launchpoint, Coinflow), utahbusiness.com (Fullcast)."""
import sys
from PIL import Image, ImageDraw, ImageFont
F='/usr/share/fonts/opentype/inter/'
f=lambda w,s: ImageFont.truetype(F+f'Inter-{w}.otf',s)
fd=lambda w,s: ImageFont.truetype(F+f'InterDisplay-{w}.otf',s)
ROWS=[(465,'Antares','Building and deploying nuclear reactors','engineering recruiters'),
(105,'Apkudo','AI, its device platform, more partners','partner program consultants'),
(85,'NetBox Labs','Commercial growth, partnerships','sales recruiters'),
(70,'Ellipsis Health','New AI agents, safety and governance','AI compliance advisors'),
(55,'Aurascape','Bigger sales and customer teams','sales recruiters, software'),
(45,'Launchpoint','New industries, growth outside the US','global payroll, PR agencies'),
(42,'Coinflow','Expanding in the US, Europe and Asia','payments lawyers'),
(34,'Fullcast','Sales, marketing, buying companies','agencies, accountants')]
W,H=1200,1500;BG=(8,20,48);WH=(255,255,255);DIM=(170,185,220);G=(60,240,140);Y=(255,206,40)
im=Image.new('RGB',(W,H),BG);x=ImageDraw.Draw(im)
def T(a,b,t,w,s,c=WH,an='mm',d=False,mx=1100):
    ft=(fd if d else f)(w,s)
    while x.textlength(t,font=ft)>mx: s-=1;ft=(fd if d else f)(w,s)
    x.text((a,b),t,font=ft,fill=c,anchor=an)
T(60,56,'XAVIER · ARI Operations','Bold',30,an='lm');T(1140,56,'FUNDED DEC 14 TO 21','Bold',28,Y,'rm')
T(600,156,f'{len(ROWS)} STARTUPS JUST GOT','Black',76,d=True)
T(600,280,f'${sum(r[0] for r in ROWS)} MILLION','Black',146,G,d=True)
T(600,388,"Here's what they said it's for.",'Bold',48,d=True)
y=436;h=118
for i,(m,n,use,lead) in enumerate(ROWS):
    x.rounded_rectangle((50,y,1150,y+h-10),16,fill=(20,36,76));c=y+(h-10)//2
    T(172,c,f'${m}M','Black',54,G,d=True,mx=200)
    T(300,c-23,n,'Bold',36,an='lm',d=True)
    T(300,c+20,use,'Medium',26,DIM,'lm',mx=440)
    T(1128,c-23,'GOOD LEAD FOR','Bold',20,Y,'rm')
    T(1128,c+20,lead,'Bold',26,WH,'rm',mx=365);y+=h
T(600,1420,'"Good lead for" is our read, not something the companies said.','Medium',25,DIM)
T(600,1456,'Sources: company announcements, The Next Web, The SaaS News, Citybiz, Utah Business.','Medium',25,DIM)
im.save(sys.argv[1])
