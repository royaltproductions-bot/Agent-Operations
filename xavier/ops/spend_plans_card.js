// "8 startups just got $901 million" drawn inside the open Facebook composer (facebook.com/post/create) and attached.
// Same content as ops/spend_plans_card.py. Change rows and text for new rounds. Take a screenshot before posting.
const c=document.createElement('canvas');c.width=1200;c.height=1500;const x=c.getContext('2d');x.fillStyle='#081430';x.fillRect(0,0,1200,1500);
const F=(w,s)=>`${w} ${s}px Inter, "Segoe UI", Arial, sans-serif`;
const T=(t,X,Y,w,s,col,al='center',mw=1100)=>{x.font=F(w,s);while(x.measureText(t).width>mw){s-=1;x.font=F(w,s)}x.fillStyle=col;x.textAlign=al;x.textBaseline='middle';x.fillText(t,X,Y)};
const G='#3cf08c',YL='#ffce28',DM='#aab9dc';
T('XAVIER · ARI Operations',60,56,700,30,'#fff','left');T('FUNDED DEC 14 TO 21',1140,56,700,28,YL,'right');
T('8 STARTUPS JUST GOT',600,156,900,76,'#fff');T('$901 MILLION',600,280,900,146,G);T("Here's what they said it's for.",600,388,700,48,'#fff');
const rows=[['$465M','Antares','Building and deploying nuclear reactors','engineering recruiters'],['$105M','Apkudo','AI, its device platform, more partners','partner program consultants'],['$85M','NetBox Labs','Commercial growth, partnerships','sales recruiters'],['$70M','Ellipsis Health','New AI agents, safety and governance','AI compliance advisors'],['$55M','Aurascape','Bigger sales and customer teams','sales recruiters, software'],['$45M','Launchpoint','New industries, growth outside the US','global payroll, PR agencies'],['$42M','Coinflow','Expanding in the US, Europe and Asia','payments lawyers'],['$34M','Fullcast','Sales, marketing, buying companies','agencies, accountants']];
rows.forEach(([m,n,u,l],i)=>{const y=436+i*118,k=y+54;x.beginPath();x.roundRect(50,y,1100,108,16);x.fillStyle='#14244c';x.fill();
T(m,172,k,900,54,G,'center',200);T(n,300,k-23,700,36,'#fff','left');T(u,300,k+20,500,26,DM,'left',440);T('GOOD LEAD FOR',1128,k-23,700,20,YL,'right');T(l,1128,k+20,700,26,'#fff','right',365)});
T('"Good lead for" is our read, not something the companies said.',600,1420,500,25,DM);
T('Sources: company announcements, The Next Web, The SaaS News, Citybiz, Utah Business.',600,1456,500,25,DM);
const bl=await new Promise(r=>c.toBlob(r,'image/png'));const dt=new DataTransfer();dt.items.add(new File([bl],'card.png',{type:'image/png'}));
const el=[...document.querySelectorAll('input[type=file]')].filter(i=>/^image\/\*/.test(i.accept)&&/video/.test(i.accept)).pop();
if(el){el.files=dt.files;el.dispatchEvent(new Event('change',{bubbles:true}))}el?'attached to '+location.pathname:'no input';
