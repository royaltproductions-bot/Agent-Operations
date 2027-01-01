// 1200x630 link preview for recently-funded-startups.html. No weekly numbers, so it never goes stale.
// Render: W=1200 H=630 sh xavier/ops/render_card.sh xavier/ops/og_fresh_card.js xavier/assets/og-fresh-money.png
function drawCard(){
const c=document.createElement('canvas');c.width=1200;c.height=630;const x=c.getContext('2d');x.fillStyle='#081430';x.fillRect(0,0,1200,630);
const F=(w,s)=>`${w} ${s}px Inter, "Segoe UI", Arial, sans-serif`;
const T=(t,X,Y,w,s,col,al='left',mw=1080)=>{x.font=F(w,s);while(x.measureText(t).width>mw){s-=1;x.font=F(w,s)}x.fillStyle=col;x.textAlign=al;x.textBaseline='middle';x.fillText(t,X,Y)};
const R=(X,Y,W,H,r,col)=>{x.beginPath();x.roundRect(X,Y,W,H,r);x.fillStyle=col;x.fill()};
T('XAVIER · ARI Operations',60,58,700,28,'#fff');T('FREE, NO SIGNUP',1140,58,700,26,'#ffce28','right');
T('WHO JUST GOT MONEY?',60,150,900,92,'#3cf08c');
T("This week's funded US companies, and the number to call",60,236,700,40,'#fff');
[['How much they got','from their own SEC filing'],['What they do','and where, by state'],['Company phone','so you can call today']].forEach(([a,b],i)=>{const X=60+i*368;R(X,290,344,170,20,'#14244c');T(a,X+26,346,800,32,'#ffce28','left',292);T(b,X+26,402,500,26,'#fff','left',292)});
R(60,506,560,80,40,'#3cf08c');T("SEE THIS WEEK'S LIST",340,547,900,38,'#081430','center',500);
T('Updated every weekday',1140,547,700,30,'#aab9dc','right',460);
return c}
