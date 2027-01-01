// 1200x1500 card for insurance agents: what the missing 401(k) bond costs. Counts from site/bond.json (redraw after the monthly refresh); prices from The Hartford's November 2024 sheet.
// Render: sh xavier/ops/render_card.sh xavier/ops/bond_price_card.js xavier/assets/posts/2027-01-02-hundred-dollar-cover.png
function drawCard(){
const c=document.createElement('canvas');c.width=1200;c.height=1500;const x=c.getContext('2d');x.fillStyle='#081430';x.fillRect(0,0,1200,1500);
const F=(w,s)=>`${w} ${s}px Inter, "Segoe UI", Arial, sans-serif`;
const T=(t,X,Y,w,s,col,al='left',mw=1080)=>{x.font=F(w,s);while(x.measureText(t).width>mw){s-=1;x.font=F(w,s)}x.fillStyle=col;x.textAlign=al;x.textBaseline='middle';x.fillText(t,X,Y)};
const R=(X,Y,W,H,r,col)=>{x.beginPath();x.roundRect(X,Y,W,H,r);x.fillStyle=col;x.fill()};
T('XAVIER · ARI Operations',60,62,700,30,'#fff');T('FOR INSURANCE AGENTS',1140,62,700,28,'#ffce28','right');
T('$100 a year',60,200,900,190,'#3cf08c');
T('can protect a 401(k) from theft.',60,330,800,66,'#fff');
T('10,703 companies say they don’t have it.',60,412,800,52,'#ffce28');
T('What the cover costs: one big insurer’s price list',60,510,600,32,'#aab9dc');
[['Cover up to $385,000','$100 a year'],['Cover up to $500,000','$114 a year'],['Three years paid at once, up to $385,000','$270']].forEach(([a,b],i)=>{const Y=550+i*112;R(60,Y,1080,96,16,'#14244c');T(a,92,Y+49,700,36,'#fff','left',740);T(b,1108,Y+49,800,44,'#3cf08c','right')});
R(60,910,525,230,20,'#1f4a86');T('$22.7 billion',322,1000,900,68,'#fff','center',470);T('sits in those 401(k)s',322,1076,600,32,'#d5e0f7','center',470);
R(615,910,525,230,20,'#1f4a86');T('43%',877,1000,900,84,'#fff','center');T('bought it after one letter',877,1076,600,32,'#d5e0f7','center',470);
R(60,1180,1080,110,20,'#3cf08c');T('How many are in your state? Check free.',600,1236,800,44,'#081430','center',1020);
T('Companies with 25+ savers, 2025 plan reports, US Labor Department. Some may have marked the wrong box.',600,1350,500,24,'#aab9dc','center');
T('Prices: The Hartford, November 2024, most states. 43%: Labor Department letter to 1,200 plans, early count, 2013 plans.',600,1395,500,24,'#aab9dc','center');
return c}
