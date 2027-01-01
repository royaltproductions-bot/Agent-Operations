// "The 10 biggest US stock debuts ever": three of them, the top three, came in 2026.
// Defines drawCard(). Render with ops/render_card.sh, or paste into the open Facebook composer and attach the canvas.
// Source: renaissancecapital.com/IPO-Center/Stats/Largest-US-IPOs, read 1 Jan 2027. Extra shares sold later not counted, not adjusted for inflation.
function drawCard(){
const c=document.createElement('canvas');c.width=1200;c.height=1500;const x=c.getContext('2d');
const g=x.createLinearGradient(0,0,0,1500);g.addColorStop(0,'#1a0730');g.addColorStop(1,'#05030f');x.fillStyle=g;x.fillRect(0,0,1200,1500);
const F=(w,s)=>`${w} ${s}px Inter, "Segoe UI", Arial, sans-serif`;
const T=(t,X,Y,w,s,col,al='center',mw=1080)=>{x.font=F(w,s);while(x.measureText(t).width>mw){s-=1;x.font=F(w,s)}x.fillStyle=col;x.textAlign=al;x.textBaseline='middle';x.fillText(t,X,Y)};
const GR='#3cff96',YL='#ffd640',DM='#bfb0dc';
T('XAVIER · ARI Operations',60,58,700,30,'#fff','left');T('THE RECORD BOOK',1140,58,700,26,YL,'right');
T('THE 10 BIGGEST',600,150,900,92,'#fff');T('US STOCK DEBUTS EVER',600,250,900,96,GR);
T('The top three all happened in 2026.',600,336,700,42,YL);
const rows=[['Anthropic','Makes Claude','2026',81.3],['SpaceX',"Elon Musk's rockets",'2026',75],['SK hynix','Memory chips, Korea','2026',26.5],['Alibaba','Online shopping, China','2014',21.8],['Visa','The card in your wallet','2008',17.9],['Enel','Power company, Italy','1999',16.5],['Facebook','Now called Meta','2012',16],['General Motors','Back from bankruptcy','2010',15.8],['Deutsche Telekom','Phone company, Germany','1996',13],['Rivian','Electric trucks','2021',11.9]];
rows.forEach(([n,d,yr,v],i)=>{const y=384+i*100,k=y+46,hot=yr==='2026';x.beginPath();x.roundRect(50,y,1100,92,14);x.fillStyle=hot?'#12573a':i%2?'#1a1136':'#231748';x.fill();
T(String(i+1),102,k,900,40,YL);T(n,155,k-16,800,38,'#fff','left',400);T(d,155,k+23,500,24,hot?'#c9f5dd':DM,'left',400);
T(yr,640,k,800,32,hot?GR:DM);x.beginPath();x.roundRect(710,k-20,Math.round(220*v/81.3),40,8);x.fillStyle=hot?GR:'#8a6fd0';x.fill();T('$'+(Number.isInteger(v)?v:v.toFixed(1))+'B',1125,k,900,48,hot?GR:'#fff','right',190)});
T('Money each company brought in when its shares first sold to the public on a US exchange.',600,1412,600,23,DM);
T('Not adjusted for inflation. Extra shares sold right after the debut not counted.',600,1444,600,23,DM);
T('Source: Renaissance Capital, January 1, 2027.',600,1476,500,22,DM);
return c}
