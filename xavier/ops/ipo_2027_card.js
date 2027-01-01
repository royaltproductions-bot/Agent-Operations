// "Who goes public in 2027?": ten big private US companies, last reported price tag and what each has said about a stock listing.
// Defines drawCard(). Render with ops/render_card.sh, or paste it into the open Facebook composer and attach the canvas.
// Sources: research/2027-01-01-who-goes-public-in-2027.md
function drawCard(){
const c=document.createElement('canvas');c.width=1200;c.height=1500;const x=c.getContext('2d');x.fillStyle='#120726';x.fillRect(0,0,1200,1500);
const F=(w,s)=>`${w} ${s}px Inter, "Segoe UI", Arial, sans-serif`;
const T=(t,X,Y,w,s,col,al='center',mw=1080)=>{x.font=F(w,s);while(x.measureText(t).width>mw){s-=1;x.font=F(w,s)}x.fillStyle=col;x.textAlign=al;x.textBaseline='middle';x.fillText(t,X,Y)};
const GR='#2bff88',YL='#ffd640',DM='#bfb0dc';
T('XAVIER · ARI Operations',60,58,700,30,'#fff','left');T('2027 WATCH',1140,58,700,26,YL,'right');
T('WHO SELLS STOCK TO THE PUBLIC',600,146,900,60,'#fff');T('IN 2027?',600,246,900,128,YL);
T('You can\'t buy these on the stock market yet. Here\'s where each one stands:',600,340,700,31,'#fff');
T('COMPANY',160,394,800,21,DM,'left');T('WHERE IT STANDS',560,394,800,21,DM,'left');T('PRICE TAG',1125,394,800,21,DM,'right');
const rows=[['OpenAI','Makes ChatGPT','Filed in private, June','$1.25T'],['Databricks','Data and AI software','CEO: "We will be public"','$236B'],['Anduril','Military drones','Has a team preparing','$90B'],['Shield','Self-flying military jets','No plans announced','$28.8B'],['Kraken','Crypto exchange','Reported: spring at earliest','$20B'],['Whoop','Fitness bands','CEO: eventually','$10.1B'],['Wonder','Food halls, owns Grubhub','Filed in private, November','$9.65B'],['Lambda','Rents out AI computers','Reported: aiming for 2027','$9.3B*'],['Commure','AI for hospital bills','No date given','$7B'],['Socure','Catches fake IDs','No date given','$5.2B']];
rows.forEach(([n,d,s,v],i)=>{const y=416+i*94,k=y+43;x.beginPath();x.roundRect(50,y,1100,86,14);x.fillStyle=i==0?'#4a2390':i%2?'#21103f':'#2b1650';x.fill();
T(String(i+1),105,k,900,38,YL);T(n,160,k-15,800,36,'#fff','left',380);T(d,160,k+22,500,23,DM,'left',380);T(s,560,k,700,27,/^Filed|^CEO: "/.test(s)?GR:'#fff','left',375);T(v,1125,k,900,48,GR,'right',175)});
T('Price tag = what the whole company was last reported to be worth. *Crunchbase estimate, late 2025.',600,1390,600,23,DM);
T('Filing in private means the SEC has the papers and the public doesn\'t yet. Not investment advice.',600,1426,600,23,DM);
T('Sources: Crunchbase News, Forge Global, The Next Web, FinanceFeeds, company statements.',600,1462,500,22,DM);
return c}
