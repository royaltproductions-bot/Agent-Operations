// 1200x630 link preview for form-5500-prospecting.html. Render: W=1200 H=630 sh xavier/ops/render_card.sh xavier/ops/og_form_5500_card.js xavier/assets/og-form-5500.png
function drawCard(){
const c=document.createElement('canvas');c.width=1200;c.height=630;const x=c.getContext('2d');x.fillStyle='#081430';x.fillRect(0,0,1200,630);
const F=(w,s)=>`${w} ${s}px Inter, "Segoe UI", Arial, sans-serif`;
const T=(t,X,Y,w,s,col,al='left',mw=1080)=>{x.font=F(w,s);while(x.measureText(t).width>mw){s-=1;x.font=F(w,s)}x.fillStyle=col;x.textAlign=al;x.textBaseline='middle';x.fillText(t,X,Y)};
const R=(X,Y,W,H,r,col)=>{x.beginPath();x.roundRect(X,Y,W,H,r);x.fillStyle=col;x.fill()};
T('XAVIER · ARI Operations',60,56,700,28,'#fff');T('FOR INSURANCE AGENTS',1140,56,700,26,'#ffce28','right');
T('Their renewal month',60,150,900,104,'#3cf08c');T('is public. So is their broker.',60,246,800,70,'#fff');
['Policy year','Current broker','No 401(k) theft cover'].forEach((t,i)=>{const X=[60,335,655][i],W=[255,300,485][i];R(X,330,W,84,16,'#14244c');T(t,X+W/2,374,700,34,'#fff','center',W-36)});
R(60,464,660,100,20,'#3cf08c');T('WHERE TO LOOK, FREE',390,515,800,42,'#081430','center');
T('Source: Form 5500 reports,',1140,498,500,24,'#aab9dc','right');T('US Labor Department',1140,530,500,24,'#aab9dc','right');
return c}
