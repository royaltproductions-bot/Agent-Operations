// "Who just got money?" ranked table, 1 Jan 2027. Amounts: each company's own SEC Form D, filed Dec 28-31, 2026 (site/fresh-money.json).
// What they do: research/2027-01-01-free-new-money-page.md. Redraw with new rows each time. Render with render_card.sh.
function drawCard(){
const c=document.createElement('canvas');c.width=1200;c.height=1500;const x=c.getContext('2d');x.fillStyle='#081430';x.fillRect(0,0,1200,1500);
const F=(w,s)=>`${w} ${s}px Inter, "Segoe UI", Arial, sans-serif`;
const T=(t,X,Y,w,s,col,al='left',mw=1080)=>{x.font=F(w,s);while(x.measureText(t).width>mw){s-=1;x.font=F(w,s)}x.fillStyle=col;x.textAlign=al;x.textBaseline='middle';x.fillText(t,X,Y)};
const R=(X,Y,W,H,r,col)=>{x.beginPath();x.roundRect(X,Y,W,H,r);x.fillStyle=col;x.fill()};
T('XAVIER · ARI Operations',60,60,700,30,'#fff');T('SEC FILINGS, DEC 28 TO 31',1140,60,700,26,'#ffce28','right');
T('WHO JUST GOT MONEY?',60,160,900,104,'#3cf08c');
T('77 US companies told the SEC this week: $7.1 billion',60,244,700,42,'#fff');
[['Databricks','data and AI software','$4.26B'],['Ramp','company cards and expense software','$2.18B'],['All Purpose','AI helpers that work in teams','$182M'],['Enstructure','port terminals','$86M'],['Xage Security','stops hackers','$65M'],['C5R','labs where AI runs the experiments','$56M'],['CodeRabbit','AI that checks programmers\' code','$53M'],['Deployable Energy','small nuclear reactors','$40M'],['SonoMotion','breaks up kidney stones with sound','$35M']].forEach(([n,d,m],i)=>{const Y=296+i*110;R(60,Y,1080,98,16,i%2?'#101d3f':'#14244c');
 T(String(i+1),104,Y+50,900,40,'#ffce28','center');T(n,150,Y+34,800,38,'#fff','left',680);T(d,150,Y+73,500,26,'#aab9dc','left',680);T(m,1112,Y+50,900,52,'#3cf08c','right',300)});
R(60,1304,1080,90,24,'#3cf08c');T('All 77, with phone numbers, free',600,1350,900,46,'#081430','center',1000);
T('The nine biggest of the 77. Amounts each company says it has received so far on its SEC Form D.',600,1430,500,23,'#aab9dc','center');
T('Ramp has announced $3B in total and SonoMotion $76M. Some money arrived earlier in December.',600,1464,500,21,'#aab9dc','center');
return c}
