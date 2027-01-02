// "One robot waiter, two price tags": Pudu Robotics (maker of the cat-faced BellaBot), Dec 21, 2026 filing. Defines drawCard(). Render with ops/render_card.sh.
// Source and limits: research/2027-01-02-robot-waiter-two-prices.md
function drawCard(){
const c=document.createElement('canvas');c.width=1200;c.height=1500;const x=c.getContext('2d');
const F=(w,s)=>`${w} ${s}px Inter, "Segoe UI", Arial, sans-serif`;
const T=(t,X,Y,w,s,col,al='center',mw=1080)=>{x.font=F(w,s);while(x.measureText(t).width>mw){s-=1;x.font=F(w,s)}x.fillStyle=col;x.textAlign=al;x.textBaseline='middle';x.fillText(t,X,Y)};
const R=(X,Y,W,H,r,col)=>{x.beginPath();x.roundRect(X,Y,W,H,r);x.fillStyle=col;x.fill()};
const GO='#ffd23f',BL='#5ee0ff',RD='#ff5c6c',DM='#a9b4d0';
x.fillStyle='#070b1a';x.fillRect(0,0,1200,1500);
const g=x.createRadialGradient(600,700,40,600,700,620);g.addColorStop(0,'#1c3a66');g.addColorStop(1,'#070b1a');x.fillStyle=g;x.fillRect(0,0,1200,1500);
T('XAVIER · ARI Operations',60,56,700,30,'#fff','left');T('ROBOT MONEY',1140,56,700,26,GO,'right');
T('ONE ROBOT WAITER,',600,150,900,104,'#fff');T('TWO PRICE TAGS',600,256,900,118,GO);
// the waiter: cat-faced screen on a tray stand
R(440,1010,320,62,26,'#c9d3ea');x.fillStyle='#10172c';[510,690].forEach(X=>{x.beginPath();x.arc(X,1076,24,0,7);x.fill()});
R(456,600,30,430,10,'#dfe6f5');R(714,600,30,430,10,'#dfe6f5');
[690,800,910].forEach(Y=>{R(446,Y,308,20,8,'#8ea0c6')});
x.fillStyle='#fff';[[530,686],[665,796],[540,906],[670,906]].forEach(([X,Y])=>{x.beginPath();x.ellipse(X,Y-4,48,12,0,0,7);x.fill();x.fillStyle=GO;x.beginPath();x.arc(X,Y-12,24,Math.PI,0);x.fill();x.fillStyle='#fff'});
x.fillStyle='#f2f5fc';[[445,-1],[755,1]].forEach(([X,d])=>{x.beginPath();x.moveTo(X,450);x.lineTo(X+d*6,338);x.lineTo(X-d*104,400);x.fill()});
x.fillStyle='#ff9fb0';[[458,-1],[742,1]].forEach(([X,d])=>{x.beginPath();x.moveTo(X,428);x.lineTo(X+d*3,364);x.lineTo(X-d*58,402);x.fill()});
R(430,390,340,226,56,'#f2f5fc');R(454,414,292,178,40,'#0b1226');
x.fillStyle=BL;[530,670].forEach(X=>{x.beginPath();x.ellipse(X,486,24,32,0,0,7);x.fill()});x.fillStyle='#fff';[538,678].forEach(X=>{x.beginPath();x.arc(X,474,9,0,7);x.fill()});
x.strokeStyle=BL;x.lineWidth=7;x.lineCap='round';x.beginPath();x.arc(582,536,18,0.1,Math.PI-0.1);x.stroke();x.beginPath();x.arc(618,536,18,0.1,Math.PI-0.1);x.stroke();
x.lineWidth=4;[[476,-1],[724,1]].forEach(([X,d])=>{[-10,8].forEach(k=>{x.beginPath();x.moveTo(X-d*8,530+k);x.lineTo(X+d*12,526+k*1.5);x.stroke()})});
// tags
const tag=(X,col,a,m,b,b2)=>{R(X,500,350,400,26,'#0d1530');x.lineWidth=5;x.strokeStyle=col;x.beginPath();x.roundRect(X,500,350,400,26);x.stroke();x.beginPath();x.arc(X+175,536,13,0,7);x.fillStyle='#070b1a';x.fill();x.stroke();
T(a,X+175,600,800,38,col,'center',310);T(m,X+175,708,900,132,'#fff','center',310);T(b,X+175,812,600,28,DM,'center',310);T(b2,X+175,850,600,28,DM,'center',310)};
tag(50,GO,'NEW SHARES','$1.9B','the price new','investors pay');
tag(800,RD,'OLD SHARES','$1.3B','what two early','investors took');
T('Same buyer. Same deal. 35% apart.',600,1150,900,58,'#fff');
[['150,000+','robots shipped'],['$160M','sales in 2025'],['$23.5M','lost in 2025']].forEach(([m,t],i)=>{const X=60+i*366;R(X,1206,348,128,18,'#121a33');T(m,X+174,1252,900,54,i==2?RD:BL);T(t,X+174,1305,600,27,'#fff')});
T('Pudu Robotics of Shenzhen, maker of the cat-faced BellaBot. Early investors: Meituan and HSG (once Sequoia China).',600,1386,600,24,'#fff');
T('New-share value is before the new money. The old-share sale was small, $2.3 million. 35% is worked out in yuan.',600,1424,600,22,DM);
T('Source: Keli Sensing share filing, Dec 21, 2026, via DealStreetAsia',600,1460,500,22,DM);
return c}
