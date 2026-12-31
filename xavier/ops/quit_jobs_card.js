// "They quit big AI jobs. $6.4 billion": people who left Google, Meta, OpenAI, Anthropic or xAI and what their startups got in 2026.
// Defines drawCard(). Render with ops/render_card.sh, or paste it into the open Facebook composer and attach the canvas.
// Sources and dates: research/2026-12-31-who-quit-and-got-billions.md
function drawCard(){
const c=document.createElement('canvas');c.width=1200;c.height=1500;const x=c.getContext('2d');
const g=x.createLinearGradient(0,0,0,1500);g.addColorStop(0,'#1b0a3c');g.addColorStop(1,'#07031a');x.fillStyle=g;x.fillRect(0,0,1200,1500);
const F=(w,s)=>`${w} ${s}px Inter, "Segoe UI", Arial, sans-serif`;
const T=(t,X,Y,w,s,col,al='center',mw=1080)=>{x.font=F(w,s);while(x.measureText(t).width>mw){s-=1;x.font=F(w,s)}x.fillStyle=col;x.textAlign=al;x.textBaseline='middle';x.fillText(t,X,Y)};
const YL='#ffd640',GR='#3cff96',DM='#b9addf';
T('XAVIER · ARI Operations',60,60,700,30,'#fff','left');T('ANNOUNCED IN 2026',1140,60,700,26,YL,'right');
T('THEY QUIT BIG AI JOBS',600,160,900,84,'#fff');T('$6.4 BILLION',600,290,900,156,YL);
T('What investors put into their new startups in 2026',600,396,700,38,'#fff');
const rows=[['Jeff Dean','Google','Discovery Loop','$1.2B'],['Behnam Neyshabur','Anthropic','Mirendil','$1.2B'],['Igor Babuschkin','xAI (co-founder)','River AI','$1.1B'],['David Silver','Google DeepMind','Ineffable Intelligence','$1.1B'],['Yann LeCun','Meta','AMI Labs','$1.03B'],['Tim Rocktäschel','Google DeepMind','Recursive','$650M'],['Bob McGrew','OpenAI','Arda','$160M']];
rows.forEach(([n,f,s,m],i)=>{const y=446+i*132,k=y+60;x.beginPath();x.roundRect(50,y,1100,120,18);x.fillStyle=i==0?'#4a2a9a':'#22124d';x.fill();
T(String(i+1),105,k,900,46,YL);T(n,160,k-22,800,42,'#fff','left',420);T('Left '+f,160,k+26,500,28,DM,'left',420);
T('STARTED',610,k-24,800,20,DM,'left');T(s,610,k+16,700,34,'#fff','left',300);T(m,1125,k,900,62,GR,'right',210)});
T('Most have co-founders. Mirendil is two rounds added up. Other people did this too.',600,1402,600,25,DM);
T('Sources: TechCrunch, CNBC, The Next Web, SiliconANGLE, The Decoder, PR Newswire.',600,1444,500,24,DM);
return c}
