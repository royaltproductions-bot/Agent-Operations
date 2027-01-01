// 1200x630 link preview for no-fidelity-bond.html. Counts come from site/bond.json; redraw after the monthly refresh.
// Render: W=1200 H=630 sh xavier/ops/render_card.sh xavier/ops/og_bond_card.js xavier/assets/og-bond.png
function drawCard(){
const c=document.createElement('canvas');c.width=1200;c.height=630;const x=c.getContext('2d');x.fillStyle='#081430';x.fillRect(0,0,1200,630);
const F=(w,s)=>`${w} ${s}px Inter, "Segoe UI", Arial, sans-serif`;
const T=(t,X,Y,w,s,col,al='left',mw=1080)=>{x.font=F(w,s);while(x.measureText(t).width>mw){s-=1;x.font=F(w,s)}x.fillStyle=col;x.textAlign=al;x.textBaseline='middle';x.fillText(t,X,Y)};
const R=(X,Y,W,H,r,col)=>{x.beginPath();x.roundRect(X,Y,W,H,r);x.fillStyle=col;x.fill()};
T('XAVIER · ARI Operations',60,58,700,28,'#fff');T('FOR INSURANCE AGENTS',1140,58,700,26,'#ffce28','right');
T('10,703 companies',60,160,900,112,'#3cf08c');
T('say their 401(k) has no theft cover.',60,252,800,58,'#fff');T('It is in their own yearly report.',60,322,800,58,'#fff');
R(60,384,1080,92,20,'#14244c');T('A year earlier, 26% of the ones that said no had a bond by their next report.',96,430,600,30,'#ffce28','left',1008);
R(60,512,560,76,38,'#3cf08c');T('CHECK YOUR STATE FREE',340,551,900,36,'#081430','center',500);
T('Companies with 25+ savers.',1140,536,600,25,'#aab9dc','right',480);T('Source: 2025 plan reports, US Labor Dept.',1140,570,600,25,'#aab9dc','right',480);
return c}
