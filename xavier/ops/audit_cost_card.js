// "What does a 401(k) audit cost?" table card, 1200x1500. Numbers: xavier/site/audit-fees.json (2025). Render: sh xavier/ops/render_card.sh xavier/ops/audit_cost_card.js <out.png>
function drawCard(){
const c=document.createElement('canvas');c.width=1200;c.height=1500;const x=c.getContext('2d');x.fillStyle='#081430';x.fillRect(0,0,1200,1500);
const F=(w,s)=>`${w} ${s}px Inter, "Segoe UI", Arial, sans-serif`;
const T=(t,X,Y,w,s,col,al='left',mw=1080)=>{x.font=F(w,s);while(x.measureText(t).width>mw){s-=1;x.font=F(w,s)}x.fillStyle=col;x.textAlign=al;x.textBaseline='middle';x.fillText(t,X,Y)};
const R=(X,Y,W,H,r,col)=>{x.beginPath();x.roundRect(X,Y,W,H,r);x.fillStyle=col;x.fill()};
T('XAVIER · ARI Operations',60,64,700,30,'#fff');T('REAL FEES, 2025',1140,64,700,28,'#ffce28','right');
T('What does a 401(k)',60,170,900,112,'#fff');T('audit really cost?',60,290,900,112,'#3cf08c');
T('What plans reported paying their auditor',60,380,500,36,'#aab9dc');
T('PEOPLE WITH SAVINGS',60,452,700,26,'#aab9dc');T('TYPICAL FEE',760,452,700,26,'#aab9dc','right');T('MIDDLE HALF PAID',1140,452,700,26,'#aab9dc','right');
ROWS.forEach((r,i)=>{const Y=488+i*122;R(40,Y,1120,110,16,i?'#14244c':'#1d4a3f');T(r[0],70,Y+56,700,42,'#fff');T(r[1],760,Y+56,900,54,i?'#ffce28':'#3cf08c','right');T(r[2],1130,Y+56,500,32,'#fff','right',330)});
R(40,1244,1120,120,20,'#3cf08c');T('Higher or lower than you expected?',600,1305,800,48,'#081430','center',1060);
T('5,388 plans that paid the auditor from plan money. Source: Form 5500 Schedule H, US Labor Department.',60,1424,500,24,'#aab9dc');
return c}
const ROWS=[['100 to 149','$12,999','$9,114 to $17,000'],['150 to 249','$13,750','$9,304 to $18,000'],['250 to 499','$14,700','$10,000 to $20,228'],['500 to 999','$16,500','$11,806 to $22,700'],['1,000 to 4,999','$21,350','$15,000 to $31,456'],['5,000 or more','$34,676','$23,674 to $55,736']];
