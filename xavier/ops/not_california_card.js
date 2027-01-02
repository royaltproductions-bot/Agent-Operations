// "None of it in California or New York": companies outside the two big startup states that just reported new money.
// Amounts: each company's own SEC Form D, filed Dec 28-31, 2026 (site/fresh-money.json). What each does was looked up 1 Jan 2027.
// The 45 report $243M; about $32M of that is, or may be, older notes turned into shares, a property deal or pledges, hence "$200 million+".
function drawCard(){
const c=document.createElement('canvas');c.width=1200;c.height=1500;const x=c.getContext('2d');
const g=x.createLinearGradient(0,0,0,1500);g.addColorStop(0,'#3a0d12');g.addColorStop(1,'#12060d');x.fillStyle=g;x.fillRect(0,0,1200,1500);
const F=(w,s)=>`${w} ${s}px Inter, "Segoe UI", Arial, sans-serif`;
const T=(t,X,Y,w,s,col,al='center',mw=1080)=>{x.font=F(w,s);while(x.measureText(t).width>mw){s-=1;x.font=F(w,s)}x.fillStyle=col;x.textAlign=al;x.textBaseline='middle';x.fillText(t,X,Y)};
const GR='#5dffa8',YL='#ffd640',DM='#e0b9b4';
T('XAVIER · ARI Operations',60,58,700,30,'#fff','left');T('NEW MONEY',1140,58,700,26,YL,'right');
T('$200 MILLION+',600,156,900,118,GR);T('AND NONE OF IT WENT TO',600,254,900,58,'#fff');T('CALIFORNIA OR NEW YORK',600,322,900,72,YL);
const rows=[['Enstructure','Runs US ports and terminals','Wellesley, MA','$86.0M'],['Deployable Energy','Small nuclear reactors','Houston, TX','$40.1M'],['Nanodropper','Makes eye drops smaller','Rochester, MN','$5.4M'],['Persefoni','Carbon footprint software','Mesa, AZ','$5.0M'],['Crytica Security','Spots malware fast','Reno, NV','$3.0M'],['FinLocker','App for first-time home buyers','Clayton, MO','$2.7M'],['Brooklyn Dumpling','Dumplings from a locker wall','Hackensack, NJ','$950K'],['HUNDY','Frozen fruit pops','Austin, TX','$910K'],['Sparkfly','Coupon and rewards software','Atlanta, GA','$750K']];
rows.forEach(([n,d,w,v],i)=>{const y=380+i*100,k=y+46;x.beginPath();x.roundRect(60,y,1080,92,16);x.fillStyle=i%2?'#3b151c':'#4b1b22';x.fill();
T(n,100,k-16,800,38,'#fff','left',470);T(d,100,k+24,500,25,DM,'left',470);T(w,600,k,700,31,YL,'left',300);T(v,1105,k,900,52,GR,'right',220)});
x.beginPath();x.roundRect(60,1292,1080,88,24);x.fillStyle=GR;x.fill();T('See all 45, with phone numbers, free',600,1337,900,44,'#12060d','center',1000);
T('45 companies in 21 states told the SEC December 28 to 31, 2026. These are nine of them.',600,1420,600,24,DM);
T('Amounts each company says it has received so far on its SEC Form D. Some of it is loans.',600,1458,500,23,DM);
return c}
