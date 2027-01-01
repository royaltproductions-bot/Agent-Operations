// "Who's doing their books?" card for bookkeepers and accountants: small companies that just reported new money.
// Amounts: each company's own SEC Form D, filed Dec 28-31, 2026 (site/fresh-money.json). Redraw with new rows each time.
function drawCard(){
const c=document.createElement('canvas');c.width=1200;c.height=1500;const x=c.getContext('2d');x.fillStyle='#06231f';x.fillRect(0,0,1200,1500);
const F=(w,s)=>`${w} ${s}px Inter, "Segoe UI", Arial, sans-serif`;
const T=(t,X,Y,w,s,col,al='center',mw=1080)=>{x.font=F(w,s);while(x.measureText(t).width>mw){s-=1;x.font=F(w,s)}x.fillStyle=col;x.textAlign=al;x.textBaseline='middle';x.fillText(t,X,Y)};
const GR='#4dffa6',YL='#ffd640',DM='#a7cfc4';
T('XAVIER · ARI Operations',60,58,700,30,'#fff','left');T('FOR BOOKKEEPERS',1140,58,700,26,YL,'right');
T('THEY JUST GOT MONEY.',600,150,900,84,'#fff');T('WHO DOES THEIR BOOKS?',600,246,900,84,YL);
T('Small US companies that told the SEC this week they got new money:',600,328,700,32,'#fff');
const rows=[['Nanodropper','Rochester, MN','$5.4M'],['BusRight','Chappaqua, NY','$5.0M'],['ConverSight.ai','Indianapolis, IN','$4.5M'],['Kaged','Costa Mesa, CA','$3.0M'],['Crytica Security','Reno, NV','$3.0M'],['FinLocker','Clayton, MO','$2.7M'],['Journey Foods','Austin, TX','$2.3M'],['HUNDY Fruit','Austin, TX','$910K'],['Sparkfly','Atlanta, GA','$750K']];
rows.forEach(([n,w,v],i)=>{const y=372+i*100,k=y+46;x.beginPath();x.roundRect(60,y,1080,92,16);x.fillStyle=i%2?'#0a322c':'#0e403a';x.fill();
T(n,100,k-15,800,38,'#fff','left',640);T(w,100,k+24,500,25,DM,'left',640);T(v,1105,k,900,54,GR,'right',300)});
x.beginPath();x.roundRect(60,1290,1080,88,24);x.fillStyle=GR;x.fill();T('See them all, with phone numbers, free',600,1335,900,44,'#06231f','center',1000);
T('Amounts each company says it has received so far on its SEC Form D, filed December 28 to 31, 2026.',600,1422,500,23,DM);
T('Some may already have a bookkeeper. Ask.',600,1458,600,23,DM);
return c}
