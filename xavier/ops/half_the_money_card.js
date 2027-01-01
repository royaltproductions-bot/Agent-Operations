// "2026's startup money, cut in half": 99 deals got as much as the other 22,746 (PitchBook, through Dec 21, 2026).
// Defines drawCard(). Render with ops/render_card.sh. Source: research/2026-12-31-99-deals-got-half.md
function drawCard(){
const c=document.createElement('canvas');c.width=1200;c.height=1500;const x=c.getContext('2d');
const F=(w,s)=>`${w} ${s}px Inter, "Segoe UI", Arial, sans-serif`;
const T=(t,X,Y,w,s,col,al='center',mw=1080)=>{x.font=F(w,s);while(x.measureText(t).width>mw){s-=1;x.font=F(w,s)}x.fillStyle=col;x.textAlign=al;x.textBaseline='middle';x.fillText(t,X,Y)};
const GO='#ffd23f',BL='#5ee0ff',DM='#a9b4d0';
x.fillStyle='#070b1a';x.fillRect(0,0,1200,1500);
T('XAVIER · ARI Operations',60,56,700,30,'#fff','left');T('2026 STARTUP MONEY',1140,56,700,24,GO,'right');
T('99 DEALS GOT HALF',600,160,900,118,GO);
T('22,746 deals split the other half',600,256,800,58,'#fff');
// two equal piles: 99 big blocks, and a fine grain of small ones
const box=(X,bg)=>{x.beginPath();x.roundRect(X,310,525,560,22);x.fillStyle=bg;x.fill()};
box(60,'#2b2207');box(615,'#08263a');
for(let i=0;i<99;i++){x.fillStyle=GO;x.fillRect(97+i%11*42,338+Math.floor(i/11)*28,36,22)}
for(let r=0;r<50;r++)for(let k=0;k<92;k++){x.fillStyle=(r*7+k*3)%5?BL:'#2aa6c9';x.fillRect(647+k*5,338+r*5,3,3)}
T('$447 BILLION',322,650,900,66,'#fff','center',470);T('$447 BILLION',877,650,900,66,'#fff','center',470);
T('99 deals',322,722,800,40,GO);T('22,746 deals',877,722,800,40,BL);
T('about $4.5 billion each',322,784,700,34,'#fff');T('about $20 million each',877,784,700,34,'#fff');
T('on average',322,826,600,26,DM);T('on average',877,826,600,26,DM);
T('Just five of them: $253 billion',600,928,900,50,'#fff');
[['OpenAI','$122B',122],['Anthropic','$65B',65],['Anthropic, again','$30B',30],['SpaceXAI','$20B',20],['Waymo','$16B',16]].forEach(([n,m,v],i)=>{const y=972+i*82;
x.beginPath();x.roundRect(60,y,1080,72,12);x.fillStyle='#121a33';x.fill();
x.beginPath();x.roundRect(400,y+16,560*v/122,40,8);x.fillStyle=GO;x.fill();
T(n,85,y+37,800,33,'#fff','left',300);T(m,1115,y+37,900,42,GO,'right')});
T('Deals worldwide with a public amount, through Dec 21, 2026. Dots are for show, not one per deal.',600,1412,600,23,DM);
T('Source: PitchBook, December 23, 2026. Averages are our math.',600,1450,500,22,DM);
return c}
