// 1200x630 link preview for sell-to-startups.html: what people see and click when the link is shared.
// Render: W=1200 H=630 sh xavier/ops/render_card.sh xavier/ops/og_sell_card.js xavier/assets/og-sell-to-startups.png
function drawCard(){
const c=document.createElement('canvas');c.width=1200;c.height=630;const x=c.getContext('2d');x.fillStyle='#081430';x.fillRect(0,0,1200,630);
const F=(w,s)=>`${w} ${s}px Inter, "Segoe UI", Arial, sans-serif`;
const T=(t,X,Y,w,s,col,al='left',mw=1080)=>{x.font=F(w,s);while(x.measureText(t).width>mw){s-=1;x.font=F(w,s)}x.fillStyle=col;x.textAlign=al;x.textBaseline='middle';x.fillText(t,X,Y)};
const R=(X,Y,W,H,r,col)=>{x.beginPath();x.roundRect(X,Y,W,H,r);x.fillStyle=col;x.fill()};
T('XAVIER · ARI Operations',60,58,700,28,'#fff');T('FREE, NO SIGNUP',1140,58,700,26,'#ffce28','right');
T('WHAT DO YOU SAY TO A STARTUP',60,142,900,66,'#fff');T("THAT'S ABOUT TO HAVE MONEY?",60,220,900,72,'#3cf08c');
R(60,286,1080,190,20,'#14244c');T('IF YOU RECRUIT, TRY',96,328,800,26,'#ffce28');
T('"If you could hire one more person',96,378,600,44,'#fff');T('tomorrow, who would it be?"',96,432,600,44,'#fff');
R(60,512,610,76,38,'#3cf08c');T('GET YOUR OPENING LINE',365,551,900,38,'#081430','center',540);
T('Recruiting, accounting, insurance,',1140,536,600,25,'#aab9dc','right',440);T('software, agencies, office and IT',1140,570,600,25,'#aab9dc','right',440);
return c}
