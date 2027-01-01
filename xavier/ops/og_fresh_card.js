// 1200x630 link preview for recently-funded-startups.html, redrawn each weekday from site/fresh-money.json (const D, put in front by fresh_money_card.sh).
function drawCard(){
const c=document.createElement('canvas');c.width=1200;c.height=630;const x=c.getContext('2d');x.fillStyle='#081430';x.fillRect(0,0,1200,630);
const F=(w,s)=>`${w} ${s}px Inter, "Segoe UI", Arial, sans-serif`;
const T=(t,X,Y,w,s,col,al='left',mw=1080)=>{x.font=F(w,s);while(x.measureText(t).width>mw){s-=1;x.font=F(w,s)}x.fillStyle=col;x.textAlign=al;x.textBaseline='middle';x.fillText(t,X,Y)};
const R=(X,Y,W,H,r,col)=>{x.beginPath();x.roundRect(X,Y,W,H,r);x.fillStyle=col;x.fill()};
const day=s=>new Date(s+'T12:00:00').toLocaleDateString('en-US',{month:'short',day:'numeric'});
const M=n=>n>=1e9?'$'+(n/1e9).toFixed(1).replace(/\.0$/,'')+' billion':'$'+(n/1e6).toFixed(n<1e7?1:0).replace(/\.0$/,'')+' million';
T('XAVIER · ARI Operations',60,48,700,26,'#fff');T(`SEC filings, ${day(D.since)} to ${day(D.newest)}`,1140,48,700,24,'#ffce28','right');
T('WHO JUST GOT MONEY?',60,122,900,80,'#3cf08c');
D.rows.slice(0,5).forEach((r,i)=>{const Y=184+i*68;R(60,Y,1080,58,12,'#14244c');
 T(r.company.replace(/,? (Inc|LLC|Corp|PBC|Ltd)\.?$/i,'').replace(/ (Business|AI Holdings,?|Holdco)$/i,''),84,Y+30,800,32,'#fff','left',640);T(M(r.got),1116,Y+30,800,34,'#3cf08c','right',380)});
R(60,546,1080,62,31,'#3cf08c');T(`SEE ALL ${D.companies}, WITH PHONE NUMBERS, FREE`,600,578,900,32,'#081430','center',1000);
return c}
