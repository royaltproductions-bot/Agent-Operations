// "Where the next startup money is": our 200 funding picks counted by state (site/data.json, list dated 2026-12-29).
// Defines drawCard(). Render with ops/render_card.sh. Goes stale each Monday: recount the states and change D, the headline count and the date.
function drawCard(){
const c=document.createElement('canvas');c.width=1200;c.height=1500;const x=c.getContext('2d');
const F=(w,s)=>`${w} ${s}px Inter, "Segoe UI", Arial, sans-serif`;
const T=(t,X,Y,w,s,col,al='center',mw=1080)=>{x.font=F(w,s);while(x.measureText(t).width>mw){s-=1;x.font=F(w,s)}x.fillStyle=col;x.textAlign=al;x.textBaseline='middle';x.fillText(t,X,Y)};
const GO='#ffd23f',GR='#3dffa2',DM='#a9b4d0';
x.fillStyle='#070b1a';x.fillRect(0,0,1200,1500);
T('XAVIER · ARI Operations',60,56,700,30,'#fff','left');T('FOR PEOPLE WHO SELL TO STARTUPS',1140,56,700,24,GO,'right');
T('174 OF 200',600,172,900,150,GO);
T('AREN’T IN CALIFORNIA',600,290,900,84,'#fff');
T('Startups we think get money next, by state',600,370,700,40,GR);
const D=[['California',26],['New York',22],['Florida',17],['Texas',14],['Colorado',12],['Illinois',11],['Massachusetts',10],['New Jersey',8],['Ohio',8],['Virginia',8]];
D.forEach(([n,k],i)=>{const y=420+i*86;
x.beginPath();x.roundRect(60,y,1080,76,14);x.fillStyle=i%2?'#0e152b':'#141d3a';x.fill();
T(n,90,y+39,800,38,'#fff','left',330);
x.beginPath();x.roundRect(430,y+18,k/26*580,40,8);x.fillStyle=i?GR:'#64708f';x.fill();
T(String(k),1110,y+39,900,46,i?GR:'#fff','right')});
T('The other 64 are spread over 25 more states and Washington, DC.',600,1312,700,32,'#fff');
T('In 2026, through October, California got over 75% of US startup money (Crunchbase News).',600,1362,500,26,DM);
T('A forecast, not a promise: most companies on the list will not file within 90 days.',600,1406,500,24,DM);
T('List dated December 29, 2026. Source: SEC Form D filings.',600,1446,500,22,DM);
return c}
