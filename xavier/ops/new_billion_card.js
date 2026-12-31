// "17 startups joined the $1 billion club in December": the ten with the biggest price tags.
// Defines drawCard(). Render with ops/render_card.sh, or paste it into the open Facebook composer and attach the canvas.
// Sources: research/2026-12-31-december-billion-dollar-startups.md
function drawCard(){
const c=document.createElement('canvas');c.width=1200;c.height=1500;const x=c.getContext('2d');x.fillStyle='#04120c';x.fillRect(0,0,1200,1500);
const F=(w,s)=>`${w} ${s}px Inter, "Segoe UI", Arial, sans-serif`;
const T=(t,X,Y,w,s,col,al='center',mw=1080)=>{x.font=F(w,s);while(x.measureText(t).width>mw){s-=1;x.font=F(w,s)}x.fillStyle=col;x.textAlign=al;x.textBaseline='middle';x.fillText(t,X,Y)};
const GR='#2bff88',YL='#ffd640',DM='#a3c4b3';
T('XAVIER · ARI Operations',60,58,700,30,'#fff','left');T('DECEMBER 2026',1140,58,700,26,YL,'right');
T('17 STARTUPS JOINED THE',600,146,900,68,'#fff');T('$1 BILLION CLUB',600,250,900,128,GR);
T('In December alone. The 10 biggest price tags:',600,344,700,38,'#fff');
T('STARTUP',160,398,800,21,DM,'left');T('NEW MONEY',800,398,800,21,DM,'right');T('PRICE TAG',1125,398,800,21,DM,'right');
const rows=[['Blue Origin',"Jeff Bezos's rocket company",'$10B+','$140B+'],['Discovery Loop','AI for science, Jeff Dean','$1.2B','$10B*'],['Atom Computing','Quantum computers','$355M','$5.9B'],['TerraFirma','Construction robots','$290M','$2.9B'],['Viktor','AI coworker','$100M','$2B'],['Giga Energy','Data centers','$465M†','$1.93B'],['Auterion','Drone software','$150M','$1.75B'],['Overland AI','Self-driving army vehicles','$360M†','$1.5B'],['Valkai','AI drug discovery','$250M+','$1.5B'],['Method Security','Cybersecurity','$140M','$1.4B']];
rows.forEach(([n,d,m,v],i)=>{const y=420+i*94,k=y+43;x.beginPath();x.roundRect(50,y,1100,86,14);x.fillStyle=i==0?'#0d5a35':i%2?'#0a2317':'#0e2e1f';x.fill();
T(String(i+1),105,k,900,38,YL);T(n,160,k-15,800,36,'#fff','left',430);T(d,160,k+22,500,24,DM,'left',430);T(m,800,k,700,38,'#fff','right',200);T(v,1125,k,900,50,GR,'right',280)});
T('Price tag = what investors said the whole company is worth. *PitchBook estimate. †Some of it is debt.',600,1392,600,23,DM);
T('Also in: All Purpose, Antidote Health, Brain Co, DatologyAI, Doppel, Plaud, SentiLink.',600,1428,600,23,DM);
T('Source: TechCrunch, December 31, 2026, with Crunchbase and PitchBook data. US startups.',600,1464,500,22,DM);
return c}
