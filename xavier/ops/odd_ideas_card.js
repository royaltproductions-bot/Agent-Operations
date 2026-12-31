// "$73.5 million to sell sunlight at night": ten odd startups that got money, late October to Dec 26, 2026.
// Defines drawCard(). Render with ops/render_card.sh, or paste it into the open Facebook composer and attach the canvas.
// Sources: research/2026-12-31-odd-ideas-that-got-money.md
function drawCard(){
const c=document.createElement('canvas');c.width=1200;c.height=1500;const x=c.getContext('2d');
const g=x.createLinearGradient(0,0,0,1500);g.addColorStop(0,'#0a0b2e');g.addColorStop(1,'#12062a');x.fillStyle=g;x.fillRect(0,0,1200,1500);
const F=(w,s)=>`${w} ${s}px Inter, "Segoe UI", Arial, sans-serif`;
const T=(t,X,Y,w,s,col,al='center',mw=1080)=>{x.font=F(w,s);while(x.measureText(t).width>mw){s-=1;x.font=F(w,s)}x.fillStyle=col;x.textAlign=al;x.textBaseline='middle';x.fillText(t,X,Y)};
const YL='#ffd23f',DM='#b3b0dc';
// night sky, with a beam of sunlight behind the headline
for(let i=0;i<70;i++){x.fillStyle=`rgba(255,255,255,${.25+(i*37%50)/90})`;x.beginPath();x.arc(i*397%1200,i*211%390,1+i%3*.7,0,7);x.fill()}
const b=x.createLinearGradient(1130,0,300,400);b.addColorStop(0,'rgba(255,210,63,.45)');b.addColorStop(1,'rgba(255,210,63,.04)');x.fillStyle=b;x.beginPath();x.moveTo(1130,90);x.lineTo(1160,110);x.lineTo(820,400);x.lineTo(60,400);x.fill();
T('XAVIER · ARI Operations',60,56,700,30,'#fff','left');T('REAL STARTUPS, REAL MONEY',1140,56,700,24,YL,'right');
T('$73.5 MILLION',600,176,900,144,YL);
T('TO SELL SUNLIGHT AT NIGHT',600,284,900,72,'#fff');
T('And nine more odd ideas that got money since late October:',600,356,700,35,'#fff');
const rows=[['Space mirrors to light solar farms after dark','Reflect Orbital','$73.5M'],['Magnets that hold your nose open','Intake Breathing','$62M'],['Ice cream, in 20 Indian states','Hocco','$49.5M*'],['Earbuds you fall asleep in','Ozlo','$22M'],['Robots that scrub the bottoms of ships','AliciaBots','$10M'],['Breath strips for dogs','Nanos','$8.6M'],['Lab boxes you rent a spot for in space','Tumbleweed','$8M'],['A kids’ phone with no web browser','Freckle','$6.7M'],['A full-size aircraft, hovering 82 days after the check','Ardent','$6.6M'],['AI that watches shrimp','Decapods','$1.1M']];
rows.forEach(([d,n,m],i)=>{const y=402+i*98,k=y+45;x.beginPath();x.roundRect(50,y,1100,90,14);x.fillStyle=i==0?'#57430a':i%2?'#1c1a4c':'#262360';x.fill();
T(String(i+1),103,k,900,38,YL);T(d,152,k-15,800,35,'#fff','left',740);T(n,152,k+24,600,24,DM,'left',740);T(m,1125,k,900,48,YL,'right',215)});
T('*Part of it bought out early investors. Some amounts converted from euros and rupees.',600,1412,600,23,DM);
T('Announced late October to Dec 26, 2026. Sources: Crunchbase News, DealStreetAsia, Dealroom, DroneXL, PR Newswire.',600,1450,500,22,DM);
return c}
