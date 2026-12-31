// "$363 million, and they're adding people": startups that got money in December 2026 and said the team is growing.
// Defines drawCard(). Render with ops/render_card.sh, or paste it into the open Facebook composer and attach the canvas.
// Sources and dates: research/2026-12-31-who-is-hiring-with-new-money.md
function drawCard(){
const c=document.createElement('canvas');c.width=1200;c.height=1500;const x=c.getContext('2d');x.fillStyle='#fff6e6';x.fillRect(0,0,1200,1500);
const F=(w,s)=>`${w} ${s}px Inter, "Segoe UI", Arial, sans-serif`;
const T=(t,X,Y,w,s,col,al='center',mw=1080)=>{x.font=F(w,s);while(x.measureText(t).width>mw){s-=1;x.font=F(w,s)}x.fillStyle=col;x.textAlign=al;x.textBaseline='middle';x.fillText(t,X,Y)};
const INK='#14213d',RED='#e4572e',GR='#0a7d4b',DM='#5b6478';
x.fillStyle=INK;x.fillRect(0,0,1200,96);
T('XAVIER · ARI Operations',60,48,700,30,'#fff','left');T('ANNOUNCED DEC 15 TO 23, 2026',1140,48,700,26,'#ffce28','right');
T('NEW MONEY, NEW JOBS',600,166,800,64,INK);T('$363 MILLION',600,288,900,142,GR);
T('7 companies that just got money and say the team is growing',600,392,700,38,INK);
const rows=[['$180M','All Purpose','Teams of AI agents','Researchers, people who set it up'],['$55M','Aurascape','AI security','Sales, partner and customer teams'],['$40M*','Foundry Robotics','Robot-run factory','About 100 people in 2027'],['$35M','Kira','AI for schools','Sales and customer teams'],['$25M','Converge','Cyber insurance','Engineers and data scientists'],['$15M','Strydent','Underwater drones','A bigger team to start production'],['$13M','Ajax','Time tracking for law firms','Sales, onboarding, engineers']];
rows.forEach(([m,n,d,a],i)=>{const y=440+i*132,k=y+60;x.beginPath();x.roundRect(50,y,1100,120,16);x.fillStyle=i==2?'#ffe08a':'#fff';x.fill();
T(m,165,k,900,52,GR,'center',195);T(n,285,k-22,800,38,INK,'left',400);T(d,285,k+24,500,27,DM,'left',400);T('ADDING',1125,k-25,800,20,RED,'right');T(a,1125,k+18,700,28,INK,'right',425)});
T("*A loan from Erebor, the bank Palmer Luckey co-founded. The rest came from investors.",600,1394,600,25,INK);
T('Sources: GlobeNewswire, The SaaS News, Citybiz, SF Business Times, Pulse 2.0,',600,1434,500,23,DM);
T('Reinsurance News, LawSites. Plans are what each company announced, not job listings.',600,1466,500,23,DM);
return c}
