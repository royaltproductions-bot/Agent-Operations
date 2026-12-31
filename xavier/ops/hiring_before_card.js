// "Hiring jumps before the funding news": Pin's December 2026 numbers. For recruiters and anyone who sells to startups.
// Source: https://pin.com/blog/how-to-get-clients-staffing-agency (change in monthly job starts vs 7 to 12 months before the announcement, rounds announced 2018 to mid-2024).
function drawCard(){
const c=document.createElement('canvas');c.width=1200;c.height=1500;const x=c.getContext('2d');x.fillStyle='#081430';x.fillRect(0,0,1200,1500);
const F=(w,s)=>`${w} ${s}px Inter, "Segoe UI", Arial, sans-serif`;
const T=(t,X,Y,w,s,col,al='center',mw=1100)=>{x.font=F(w,s);while(x.measureText(t).width>mw){s-=1;x.font=F(w,s)}x.fillStyle=col;x.textAlign=al;x.textBaseline='middle';x.fillText(t,X,Y)};
const R=(X,Y,W,H,r,col)=>{x.beginPath();x.roundRect(X,Y,W,H,r);x.fillStyle=col;x.fill()};
const G='#3cf08c',YL='#ffce28',DM='#aab9dc',BL='#5b76c4';
T('XAVIER · ARI Operations',60,56,700,30,'#fff','left');T('IF YOU SELL TO STARTUPS',1140,56,700,28,YL,'right');
T('THEY START HIRING',600,160,900,96,'#fff');T('BEFORE THE NEWS',600,276,900,116,G);
T('Extra people starting work each month, around a funding announcement',600,372,600,34,'#fff');
R(300,424,30,30,6,G);T('3 months before the news',344,440,600,28,'#fff','left');R(730,424,30,30,6,BL);T('3 months after',774,440,600,28,'#fff','left');
[['SEED ROUND','Usually the first big check',45,78],['SERIES A','The growth check',26,60],['SERIES B','The get-much-bigger check',15,44]].forEach(([n,d,a,b],i)=>{const y=486+i*280;R(50,y,1100,260,18,'#14244c');
T(n,84,y+92,900,42,YL,'left',300);T(d,84,y+146,500,26,DM,'left',300);
[[a,G,62],[b,BL,150]].forEach(([v,k,o])=>{const w=v*6.6;R(410,y+o-10,w,70,8,k);T('+'+v+'%',430+w,y+o+25,900,48,'#fff','left')})});
T('Waiting for the headline means calling after they started hiring.',600,1366,700,32,'#fff');
T('Compared with 7 to 12 months before the announcement. Rounds announced 2018 to mid-2024.',600,1418,500,24,DM);
T('Source: Pin, December 2026.',600,1456,500,24,DM);
return c}
