// "Call these 10 first in 2027": the free top 10 of the funding forecast (site/data.json, list dated 2026-12-29).
// Defines drawCard(). Render with ops/render_card.sh. For a new week, change D and the list date from site/data.json.
function drawCard(){
const c=document.createElement('canvas');c.width=1200;c.height=1500;const x=c.getContext('2d');
const F=(w,s)=>`${w} ${s}px Inter, "Segoe UI", Arial, sans-serif`;
const T=(t,X,Y,w,s,col,al='center',mw=1080)=>{x.font=F(w,s);while(x.measureText(t).width>mw){s-=1;x.font=F(w,s)}x.fillStyle=col;x.textAlign=al;x.textBaseline='middle';x.fillText(t,X,Y)};
const GO='#ffd23f',GR='#3dffa2',DM='#a9b4d0';
x.fillStyle='#070b1a';x.fillRect(0,0,1200,1500);
T('XAVIER · ARI Operations',60,56,700,30,'#fff','left');T('FOR PEOPLE WHO SELL TO STARTUPS',1140,56,700,24,GO,'right');
T('CALL THESE 10 FIRST',600,165,900,112,GO);
T('Startups we think get money next, before it makes the news',600,258,700,40,'#fff');
T('COMPANY',150,322,700,24,DM,'left');T('TIMES IT FILED FOR FUNDING',1115,322,700,24,DM,'right');
const D=[['Elevationshot','Health care · Park City, UT',4],['Trellis Bioscience','Biotech · Redwood City, CA',5],['Monocacy Therapeutics','Biotech · Monrovia, MD',5],['Tavaci Technologies','Technology · Spanish Fork, UT',4],['Signature Athletics','Tampa, FL',6],['Wonder','Restaurants · New York, NY',13],['American Heritage International','Manufacturing · Brownsville, TX',4],['Consciouss AI','Technology · Sunnyvale, CA',4],['Kaliber Labs','Health care · San Mateo, CA',8],['SmartCharts','Chicago, IL',4]];
D.forEach(([n,w,k],i)=>{const y=346+i*96;
x.beginPath();x.roundRect(60,y,1080,86,14);x.fillStyle=i%2?'#0e152b':'#141d3a';x.fill();
T(String(i+1),104,y+44,900,42,GO);
T(n,150,y+30,800,36,'#fff','left',640);T(w,150,y+65,500,25,DM,'left',640);
for(let j=0;j<k;j++){x.fillStyle=GR;x.beginPath();x.roundRect(1040-(k-j)*19,y+26,13,34,4);x.fill()}
T(String(k),1115,y+44,900,44,GR,'right')});
T('In tests on 2024 and 2025, our top 50 were about 12 times likelier to file than a random pick.',600,1356,700,32,'#fff');
T('A forecast, not a promise: most companies on the list will not file within 90 days.',600,1408,500,25,DM);
T('List dated December 29, 2026. Source: SEC Form D filings, including updates to earlier ones.',600,1450,500,22,DM);
return c}
