// 1200x1500 card for insurance agents in one state: companies reporting no 401(k) fidelity bond, by industry. Numbers from site/bond.json; set PICK to TX, FL or US (US ranks the states), and change the numbers after the monthly refresh.
// Render: sh xavier/ops/render_card.sh xavier/ops/state_bond_card.js xavier/assets/posts/2027-01-02-texas-no-theft-cover.png
function drawCard(){
const PICK='TX';
const V={TX:['Texas',836,[['Professional services',183],['Health care',129],['Construction',99],['Manufacturing',96],['Wholesale',42],['Retail',40],['Transport and storage',30],['Real estate',25]]],
FL:['Florida',677,[['Professional services',145],['Construction',119],['Health care',99],['Manufacturing',46],['Retail',29],['Business support services',29],['Restaurants and hotels',22],['Wholesale',22]]],
US:['US',10703,[['California',1580],['Texas',836],['New York',806],['Florida',677],['Pennsylvania',432],['Illinois',429],['New Jersey',390],['Michigan',315]]]};
const [N,TOTAL,S]=V[PICK],US=PICK==='US';
const c=document.createElement('canvas');c.width=1200;c.height=1500;const x=c.getContext('2d');x.fillStyle='#081430';x.fillRect(0,0,1200,1500);
const F=(w,s)=>`${w} ${s}px Inter, "Segoe UI", Arial, sans-serif`;
const T=(t,X,Y,w,s,col,al='left',mw=1080)=>{x.font=F(w,s);while(x.measureText(t).width>mw){s-=1;x.font=F(w,s)}x.fillStyle=col;x.textAlign=al;x.textBaseline='middle';x.fillText(t,X,Y)};
const R=(X,Y,W,H,r,col)=>{x.beginPath();x.roundRect(X,Y,W,H,r);x.fillStyle=col;x.fill()};
T('XAVIER · ARI Operations',60,62,700,30,'#fff');T(US?'FOR INSURANCE AGENTS':`FOR ${N.toUpperCase()} INSURANCE AGENTS`,1140,62,700,28,'#ffce28','right',620);
T(`${TOTAL.toLocaleString('en-US')} ${N} companies`,60,172,900,116,'#3cf08c');T('say their 401(k) has no theft cover.',60,272,800,60,'#fff');
T('Most plans must have it. It is called a fidelity bond, and the yearly report asks.',60,338,500,30,'#aab9dc');
S.forEach(([n,v],i)=>{const Y=392+i*100;R(60,Y,1080,86,16,'#14244c');R(60,Y,Math.max(40,1080*v/S[0][1]*.62),86,16,'#1f4a86');T(n,92,Y+44,700,38,'#fff');T(v.toLocaleString('en-US'),1108,Y+44,800,44,'#ffce28','right')});
R(60,1210,1080,104,20,'#3cf08c');T('The Labor Department once wrote to 1,200 plans that said no. 43% bought a bond.',600,1263,800,34,'#081430','center',1020);
T(US?'Is your state here? Check it free.':'Who do they call? Check your industry free.',600,1362,700,38,'#fff','center');
T((US?'Top eight states shown.':'Eight large industries shown.')+' Companies with 25+ savers, 2025 plan reports, US Labor Department. Some may have marked the wrong box. 43%: early count, 2013 plans.',600,1440,500,24,'#aab9dc','center');
return c}
