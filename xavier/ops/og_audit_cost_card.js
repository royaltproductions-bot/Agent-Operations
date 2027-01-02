// 1200x630 link preview for 401k-audit-cost.html. Render: W=1200 H=630 sh xavier/ops/render_card.sh xavier/ops/og_audit_cost_card.js xavier/assets/og-audit-cost.png
function drawCard(){
const c=document.createElement('canvas');c.width=1200;c.height=630;const x=c.getContext('2d');x.fillStyle='#081430';x.fillRect(0,0,1200,630);
const F=(w,s)=>`${w} ${s}px Inter, "Segoe UI", Arial, sans-serif`;
const T=(t,X,Y,w,s,col,al='left',mw=1080)=>{x.font=F(w,s);while(x.measureText(t).width>mw){s-=1;x.font=F(w,s)}x.fillStyle=col;x.textAlign=al;x.textBaseline='middle';x.fillText(t,X,Y)};
const R=(X,Y,W,H,r,col)=>{x.beginPath();x.roundRect(X,Y,W,H,r);x.fillStyle=col;x.fill()};
T('XAVIER · ARI Operations',60,56,700,28,'#fff');T('REAL FEES, 2025',1140,56,700,26,'#ffce28','right');
T('What does a 401(k) audit cost?',60,140,900,76,'#fff');
T('$13,000',60,275,900,170,'#3cf08c');T('or so, for a plan',800,245,700,40,'#fff','left',350);T('with 100 to 149 people',800,295,700,40,'#fff','left',350);
T('By plan size, state and accounting firm',60,400,600,38,'#aab9dc');
R(60,464,560,100,20,'#3cf08c');T('CHECK A QUOTE, FREE',340,515,800,42,'#081430','center',500);
T('Source: Form 5500 reports,',1140,498,500,24,'#aab9dc','right');T('US Labor Department',1140,530,500,24,'#aab9dc','right');
return c}
