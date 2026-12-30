// Draws a ranked-table card inside the Facebook tab and attaches it to the open composer (facebook.com/post/create).
// Facebook blocks loading files from other sites, so change rows and text here and run this in the page.
// Text and shapes only; outside pictures would make the canvas unusable. Take a screenshot before posting.
const c=document.createElement('canvas');c.width=1200;c.height=1500;const x=c.getContext('2d');
const g=x.createLinearGradient(0,0,0,1500);g.addColorStop(0,'#060a28');g.addColorStop(1,'#030416');x.fillStyle=g;x.fillRect(0,0,1200,1500);
for(const [a,b,r,k] of [[1050,120,520,'0,110,110'],[80,520,520,'90,0,130'],[1100,1400,520,'120,10,35']]){const q=x.createRadialGradient(a,b,0,a,b,r);q.addColorStop(0,`rgba(${k},.75)`);q.addColorStop(1,`rgba(${k},0)`);x.fillStyle=q;x.fillRect(0,0,1200,1500)}
const F=(w,s)=>`${w} ${s}px Inter, "Segoe UI", Arial, sans-serif`;
const T=(t,X,Y,w,s,col,al='left',mw)=>{x.font=F(w,s);while(mw&&x.measureText(t).width>mw){s-=2;x.font=F(w,s)}x.fillStyle=col;x.textAlign=al;x.textBaseline='middle';x.fillText(t,X,Y)};
const R=(X,Y,W,H,r,col,st)=>{x.beginPath();x.roundRect(X,Y,W,H,r);if(col){x.fillStyle=col;x.fill()}if(st){x.strokeStyle=st;x.lineWidth=4;x.stroke()}};
const YL='#ffd640',GR='#3cff96',RD='#ff5c68',BL='#a5b2e1';
T('XAVIER · ARI Operations',60,82,700,32,'#fff');T('2026 SCOREBOARD',1140,82,700,28,YL,'right');
R(60,150,1080,140,28,YL);T('$1,000 ON JANUARY 1',600,224,900,94,'#140c1e','center',1010);
T('HERE IS WHAT IT IS WORTH NOW',600,345,900,60,'#fff','center',1040);
const rows=[['Nasdaq 100 fund','QQQ',1093,GR],['S&P 500 fund','SPY',1070,GR],['Cash in a shoebox','Did nothing. Beat six of these.',1000,YL],['Gold fund','GLD',828,RD],['Bitcoin','BTC',535,RD],['Ethereum','ETH',506,RD],['Dogecoin','DOGE',415,RD],['XRP','XRP',414,RD],['Trump coin*','TRUMP',158,RD]];
const max=Math.max(...rows.map(r=>r[2]));
R(50,400,1100,977,26,'#080e30');
rows.forEach(([n,s,v,k],i)=>{const y=407+i*107,m=y+53;if(i%2){x.fillStyle='#0e1642';x.fillRect(52,y,1096,107)}
T(n,90,m-16,700,38,'#fff');T(s,90,m+25,500,23,BL);R(560,m-24,Math.round(330*v/max),48,10,k);T('$'+v.toLocaleString('en-US'),1115,m,900,60,k,'right')});
R(50,400,1100,977,26,null,YL);
T('From the Dec 31, 2025 close to Dec 23, 2026. *Trump coin as of Dec 29.',600,1413,500,24,BL,'center');
T('Sources: Benzinga Pro, 24/7 Wall St. Before fees and dividends. Not advice.',600,1450,500,24,BL,'center');
const bl=await new Promise(r=>c.toBlob(r,'image/png'));const dt=new DataTransfer();dt.items.add(new File([bl],'card.png',{type:'image/png'}));
// The first image input on the page can be the Page's cover photo, so take the last photo-or-video one.
const el=[...document.querySelectorAll('input[type=file]')].filter(i=>/^image\/\*/.test(i.accept)&&/video/.test(i.accept)).pop();el.files=dt.files;el.dispatchEvent(new Event('change',{bubbles:true}));
