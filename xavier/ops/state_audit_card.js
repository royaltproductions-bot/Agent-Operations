// "194 Texas companies just outgrew the no-audit rule" card for accountants in one state. Leads to companies-needing-401k-audit-texas.html?from=facebook.
// For another state, change S from xavier/401k-audit-leads/<state>.md. Render: sh xavier/ops/render_card.sh xavier/ops/state_audit_card.js out.png . Works pasted into the Facebook composer too.
function drawCard(){
const S={name:'TEXAS',total:194,phones:191,cities:[['Houston',30],['Austin',25],['Dallas',13],['San Antonio',11],['Fort Worth',10],['Plano',5],['The Woodlands',5]],top:['Professional services 47','Health care 22','Manufacturing 17','Construction 13']};
const c=document.createElement('canvas');c.width=1200;c.height=1500;const x=c.getContext('2d');x.fillStyle='#081430';x.fillRect(0,0,1200,1500);
const F=(w,s)=>`${w} ${s}px Inter, "Segoe UI", Arial, sans-serif`;
const T=(t,X,Y,w,s,col,al='center',mw=1100)=>{x.font=F(w,s);while(x.measureText(t).width>mw){s-=1;x.font=F(w,s)}x.fillStyle=col;x.textAlign=al;x.textBaseline='middle';x.fillText(t,X,Y)};
const G='#3cf08c',YL='#ffce28',DM='#aab9dc';
T('XAVIER · ARI Operations',60,56,700,30,'#fff','left');T(`FOR ${S.name} CPA FIRMS`,1140,56,700,28,YL,'right');
T(`${S.total} ${S.name} COMPANIES`,600,166,900,104,G);
T('PROBABLY NEED THEIR',600,276,900,82,'#fff');T('FIRST 401(k) AUDIT',600,370,900,96,'#fff');
T('They filed without one last time, then grew past 120 people in the plan.',600,456,600,32,DM);
const mx=S.cities[0][1];
S.cities.forEach(([a,n],i)=>{const y=506+i*88;x.fillStyle='#14244c';x.beginPath();x.roundRect(50,y,1100,76,14);x.fill();
T(a,80,y+39,800,38,'#fff','left',300);const w=Math.max(20,620*n/mx);x.fillStyle=G;x.beginPath();x.roundRect(400,y+20,w,36,8);x.fill();T(String(n),400+w+24,y+39,900,40,YL,'left')});
T(`The other ${S.total-S.cities.reduce((s,r)=>s+r[1],0)} are spread across the state.`,600,1150,600,32,DM);
x.fillStyle=YL;x.beginPath();x.roundRect(50,1190,1100,120,18);x.fill();
T('Reports for the 2026 plan year are due August 2, 2027.',600,1250,900,40,'#081430','center',1040);
T(S.top.join('  ·  '),600,1354,700,30,'#fff');
T('3 of them free, with phone numbers: link in the post.',600,1410,700,34,G);
T('Source: Labor Department 401(k) filings. Confirm the January 1 count before you quote.',600,1462,500,24,DM);
return c}
