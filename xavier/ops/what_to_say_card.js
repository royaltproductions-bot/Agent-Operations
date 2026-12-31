// "Everyone emails a startup after it gets funded" card for people who sell to startups. Leads to sell-to-startups.html.
// Render: sh xavier/ops/render_card.sh xavier/ops/what_to_say_card.js out.png . Works pasted into the Facebook composer too (see hacked_card.js).
function drawCard(){
const c=document.createElement('canvas');c.width=1200;c.height=1500;const x=c.getContext('2d');x.fillStyle='#081430';x.fillRect(0,0,1200,1500);
const F=(w,s)=>`${w} ${s}px Inter, "Segoe UI", Arial, sans-serif`;
const T=(t,X,Y,w,s,col,al='center',mw=1100)=>{x.font=F(w,s);while(x.measureText(t).width>mw){s-=1;x.font=F(w,s)}x.fillStyle=col;x.textAlign=al;x.textBaseline='middle';x.fillText(t,X,Y)};
const G='#3cf08c',YL='#ffce28',DM='#aab9dc';
T('XAVIER · ARI Operations',60,56,700,30,'#fff','left');T('IF YOU SELL TO STARTUPS',1140,56,700,28,YL,'right');
T('CALL THEM BEFORE',600,160,900,96,'#fff');T('THE MONEY LANDS',600,276,900,116,G);T('Then open with this:',600,376,700,46,'#fff');
const rows=[['ACCOUNTANTS','"Who closes the books each month,','and does it land on you?"'],['INSURANCE BROKERS','"When did somebody last check your','cover still fits the size you are now?"'],['RECRUITERS','"If you could hire one more person','tomorrow, who would it be?"'],['SOFTWARE SALES','"How do you do this today? Spreadsheet,','another tool, or one patient person?"'],['AGENCIES','"There\'s one thing I\'d change on your','front page. Who should I send it to?"'],['OFFICE AND IT','"If you added five people this spring,','where would they sit?"']];
rows.forEach(([a,b,d],i)=>{const y=426+i*160;x.beginPath();x.roundRect(50,y,1100,148,16);x.fillStyle='#14244c';x.fill();
T(a,80,y+74,900,34,YL,'left',330);T(b,430,y+50,600,34,'#fff','left',700);T(d,430,y+98,600,34,'#fff','left',700)});
T('Full scripts and ten companies to try them on: free, link in the post.',600,1426,600,30,'#fff');
T('The scripts are ours. The companies come from public SEC filings.',600,1466,500,24,DM);
return c}
