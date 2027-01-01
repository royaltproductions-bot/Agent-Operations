// 1200x1500 card for insurance agents in one state: companies reporting no 401(k) fidelity bond, by industry. Numbers from site/bond.json; change N, TOTAL and S for another state or after the monthly refresh.
// Render: sh xavier/ops/render_card.sh xavier/ops/state_bond_card.js xavier/assets/posts/2027-01-02-texas-no-theft-cover.png
function drawCard(){
const N='Texas',TOTAL=836,S=[['Professional services',183],['Health care',129],['Construction',99],['Manufacturing',96],['Wholesale',42],['Retail',40],['Transport and storage',30],['Real estate',25]];
const c=document.createElement('canvas');c.width=1200;c.height=1500;const x=c.getContext('2d');x.fillStyle='#081430';x.fillRect(0,0,1200,1500);
const F=(w,s)=>`${w} ${s}px Inter, "Segoe UI", Arial, sans-serif`;
const T=(t,X,Y,w,s,col,al='left',mw=1080)=>{x.font=F(w,s);while(x.measureText(t).width>mw){s-=1;x.font=F(w,s)}x.fillStyle=col;x.textAlign=al;x.textBaseline='middle';x.fillText(t,X,Y)};
const R=(X,Y,W,H,r,col)=>{x.beginPath();x.roundRect(X,Y,W,H,r);x.fillStyle=col;x.fill()};
T('XAVIER · ARI Operations',60,62,700,30,'#fff');T(`FOR ${N.toUpperCase()} INSURANCE AGENTS`,1140,62,700,28,'#ffce28','right',620);
T(`${TOTAL} ${N} companies`,60,172,900,116,'#3cf08c');T('say their 401(k) has no theft cover.',60,272,800,60,'#fff');
T('Most plans must have it. It is called a fidelity bond, and the yearly report asks.',60,338,500,30,'#aab9dc');
S.forEach(([n,v],i)=>{const Y=392+i*100;R(60,Y,1080,86,16,'#14244c');R(60,Y,Math.max(40,1080*v/S[0][1]*.62),86,16,'#1f4a86');T(n,92,Y+44,700,38,'#fff');T(v.toLocaleString('en-US'),1108,Y+44,800,44,'#ffce28','right')});
R(60,1210,1080,104,20,'#3cf08c');T('The Labor Department once wrote to 1,200 plans that said no. 43% bought a bond.',600,1263,800,34,'#081430','center',1020);
T('Who do they call? Check your industry free.',600,1362,700,38,'#fff','center');
T('Eight large industries shown. Companies with 25+ savers, 2025 plan reports, US Labor Department. Some may have marked the wrong box. 43%: early count, 2013 plans.',600,1440,500,24,'#aab9dc','center');
return c}
