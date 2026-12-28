const SCENES={};
const PAL={black:'#030305',navy:'#080D20',orange:'#FF681E',crimson:'#E93418',blue:'#287BFF',cyan:'#64D8FF',silver:'#C9D1E0',warm:'#F5F1E8',gold:'#DCA85A'};
/* condensed editorial type; returns its width */
function type(s,x,y,size,o={}){const c=G.c2;c.save();c.globalAlpha=o.a??1;c.font=o.mono?`500 ${size}px Plex`:`${o.w||900} ${size}px Archivo`;c.fontStretch=o.st||'extra-condensed';c.letterSpacing=(o.ls||0)+'px';c.textAlign=o.al||'left';c.fillStyle=o.c||PAL.warm;c.fillText(s,x,y);const w=c.measureText(s).width;c.restore();return w}
SCENES.hero={draw(t){const[f,x]=layer('f'),W=G.W,H=G.H;stream(x,[[.60*W,.80*H],[.53*W,.84*H],[.465*W,.90*H],[SEAM.intro*W,1.09*H]],t,{w:12,k:.7,turns:1.2,fade:[.45,0],packets:26});rays(t,G.spp,{uCam:G.cam,uMid:G.mid},null,f);
  const c=G.c2,g=c.createLinearGradient(0,0,560,0);g.addColorStop(0,'rgba(3,3,5,.80)');g.addColorStop(.6,'rgba(3,3,5,.45)');g.addColorStop(1,'rgba(3,3,5,0)');c.fillStyle=g;c.fillRect(0,0,G.W,G.H);
  type('TAVNEET',44,166,164);type('SINGH.',44,300,164);type('BUILD WHAT DOESN’T EXIST.',47,351,42,{c:PAL.orange});type('AI × ENGINEERING × BUSINESS',48,390,20,{mono:1});type('Mathematics & Computing · JIIT Noida',48,418,17,{mono:1,c:PAL.silver,a:.85});}};
/* ---------- the light stream ----------
   One braided bundle of light crosses every image. SEAM holds where it leaves one picture and enters the next. */
const SEAM={intro:.445,keepr:.86,devlore:.14,safesphere:.84,office:.14,core:.86,value:.14,momentum:.86,frontier:.14,closing:.5};
function curve(pts,n=640){const P=[pts[0],...pts,pts.at(-1)],o=[];const seg=pts.length-1;for(let i=0;i<=n;i++){const u=i/n*seg,k=Math.min(seg-1,u|0),f=u-k,[a,b,c,d]=[P[k],P[k+1],P[k+2],P[k+3]];
  const m=(q)=>.5*((2*b[q])+(-a[q]+c[q])*f+(2*a[q]-5*b[q]+4*c[q]-d[q])*f*f+(-a[q]+3*b[q]-3*c[q]+d[q])*f*f*f);o.push([m(0),m(1)])}
  for(let i=0;i<o.length;i++){const a=o[Math.max(0,i-1)],b=o[Math.min(o.length-1,i+1)],dx=b[0]-a[0],dy=b[1]-a[1],l=Math.hypot(dx,dy)||1;o[i].push(-dy/l,dx/l)}return o}
/* o.w width, o.range [from,to] part of the path, o.k brightness, o.fade [in,out] */
function stream(c,pts,t,o={}){const L=curve(pts),n=L.length-1,W=o.w||20,k=o.k||1,[r0,r1]=o.range||[0,1],R=rnd(o.seed||11);c.save();c.globalCompositeOperation='lighter';c.lineCap='butt';
 const wid=s=>W*(o.taper?o.taper(s):1),lum=s=>(o.fade?Math.min(1,s/(o.fade[0]||1e-6),(1-s)/(o.fade[1]||1e-6)):1);
 const strands=o.strands||22,turns=o.turns||3;
 const at=(s,ph,rad)=>{const i=Math.max(0,Math.min(n,s*n)),a=L[i|0],b=L[Math.min(n,(i|0)+1)],f=i%1,an=ph+s*turns*Math.PI*2-t*Math.PI*2,q=Math.sin(an)*wid(s)*rad;return[a[0]+(b[0]-a[0])*f+a[2]*q,a[1]+(b[1]-a[1])*f+a[3]*q,Math.cos(an)]};
 /* soft body */
 for(const[lw,al,col]of[[W*3.4,.10,'30,80,255'],[W*1.9,.16,'255,70,16']]){c.beginPath();for(let i=Math.ceil(r0*n);i<=r1*n;i++)c.lineTo(L[i][0],L[i][1]);c.strokeStyle=`rgba(${col},${al*k})`;c.lineWidth=lw;c.filter=`blur(${W*.45}px)`;c.stroke()}c.filter='none';
 for(let j=0;j<strands;j++){const hot=j%2,ph=(hot?0:Math.PI)+(R()-.5)*1.5,rad=.55+R()*.65,b=.35+R()*.65,col=hot?(R()>.85?[255,170,90]:[255,78+R()*34,18]):(R()>.75?[70,190,255]:[28,92,255]);
  const st=6;for(let i=Math.ceil(r0*n);i<r1*n;i+=st){const s=i/n,a=at(s,ph,rad),e=at(Math.min(r1,(i+st)/n),ph,rad),z=.35+.65*(.5+.5*a[2]);c.strokeStyle=`rgba(${col},${Math.min(1,b*z*.95*k*lum(s))})`;c.lineWidth=.7+1.1*z*b;c.beginPath();c.moveTo(a[0],a[1]);c.lineTo(e[0],e[1]);c.stroke()}}
 /* packets of data */
 const N=o.packets??46;for(let j=0;j<N;j++){const s=(R()+t*(1+(j%3===0)))%1,ph=R()*6.28,rad=R()*1.5,sz=1.2+R()*2.6,hot=R()>.5,gr=R()*90|0;if(s<r0||s>r1)continue;const a=at(s,ph,rad),g=lum(s)*k;c.fillStyle=hot?`rgba(255,${150+gr},90,${.9*g})`:`rgba(120,210,255,${.9*g})`;c.fillRect(a[0]-sz/2,a[1]-sz/2,sz,sz);
  const tr=at(Math.max(r0,s-.018),ph,rad);c.strokeStyle=hot?`rgba(255,120,50,${.5*g})`:`rgba(60,140,255,${.5*g})`;c.lineWidth=sz*.5;c.beginPath();c.moveTo(tr[0],tr[1]);c.lineTo(a[0],a[1]);c.stroke()}
 c.restore()}
const layer=k=>{const q='_l'+k;G[q]=G[q]||mk(G.W,G.H);const x=G[q].getContext('2d');x.globalCompositeOperation='source-over';x.fillStyle='#000';x.fillRect(0,0,G.W,G.H);return[G[q],x]};
/* a machined object in the stream */
function artifact(uni,path,front,label){return{async setup(){if(this.pages)G.aux=upload(null,this.pages())},draw(t){const{W,H}=G,P=path.map(p=>[p[0]*W,p[1]*H]);const[b,bx]=layer('b'),[f,fx]=layer('f');
  const w={w:G.sw||14,k:.62};if(front){stream(bx,P,t,{...w,range:[0,front[0]+.004]});stream(bx,P,t,{...w,range:[front[1]-.004,1]});stream(fx,P,t,{...w,range:front})}else stream(bx,P,t,w);
  G.uspec=1;rays(t,G.spp,uni,b,f);label&&label(t)}}}
const title=(name,code,x,y,al='left',size=132)=>{type(name,x,y,size,{al});type(code,x+(al==='left'?4:-4),y+50,30,{al,mono:1,c:PAL.silver})};

SCENES.keepr=artifact({uObj:[1.75,.05,0],uFoc:1.72},[[SEAM.keepr,-.05],[.80,.13],[.57,.27],[.47,.52],[.62,.77],[.44,.87],[.20,.89],[SEAM.devlore,1.05]],[.48,.66],()=>title('KEEPR','THE ARCHIVE PRISM',64,300));
SCENES.keepr.pages=()=>{const c=mk(2048,700),x=c.getContext('2d');x.fillStyle='#000';x.fillRect(0,0,2048,700);x.globalCompositeOperation='lighter';for(let i=0;i<4;i++){const R=rnd(i*31+4),X=i*512;x.save();x.translate(X,0);x.strokeStyle='rgb(230,0,0)';x.lineWidth=9;x.strokeRect(8,8,496,684);x.fillStyle='rgb(0,70,0)';x.fillRect(8,8,496,684);
  x.fillStyle='rgb(200,0,0)';x.fillRect(54,64,230+R()*90,26);x.fillStyle=`rgb(0,${150+R()*100|0},0)`;x.fillRect(54,124,404,180);x.strokeStyle='rgb(140,0,0)';x.lineWidth=4;x.beginPath();x.moveTo(54,290);for(let k=1;k<9;k++)x.lineTo(54+k*50,290-R()*150);x.stroke();
  for(let k=0;k<8;k++){x.fillStyle=`rgb(${110+R()*70|0},0,0)`;x.fillRect(54,344+k*38,250+R()*155,13)}x.fillStyle='rgb(0,0,255)';x.beginPath();x.moveTo(400,8);x.lineTo(456,8);x.lineTo(456,112);x.lineTo(428,84);x.lineTo(400,112);x.fill();x.restore()}return c};
SCENES.devlore=artifact({uObj:[-1.75,.05,0],uFoc:1.72},[[SEAM.devlore,-.05],[0.20,.13],[0.43,.27],[0.53,.52],[0.38,.77],[0.56,.87],[0.80,.89],[SEAM.safesphere,1.05]],[.48,.66],()=>title('DEVLORE','THE DISCOVERY ENGINE',1216,300,'right'));
SCENES.safesphere=artifact({uObj:[1.75,.0,0],uFoc:1.62},[[SEAM.safesphere,-.05],[.80,.13],[.57,.27],[.50,.56],[.62,.77],[.44,.87],[.20,.89],[SEAM.office,1.05]],[.48,.66],()=>title('SAFESPHERE','THE PROTECTION FIELD',64,300,'left',112));
SCENES['open-office']=artifact({uObj:[-1.45,-.15,0],uFoc:1.72},[[SEAM.office,-.05],[.20,.10],[.50,.16],[.62,.40],[.56,.76],[.62,.89],[.82,.89],[SEAM.core,1.05]],[.99,1],()=>{type('OPEN',1216,226,132,{al:'right'});title('OFFICE','THE MULTI-AGENT CORE',1216,344,'right')});

/* ---------- drawn worlds: points and lines in space, sent through the same bloom ---------- */
const V={rx:(p,a)=>{const c=Math.cos(a),s=Math.sin(a);return[p[0],p[1]*c-p[2]*s,p[1]*s+p[2]*c]},ry:(p,a)=>{const c=Math.cos(a),s=Math.sin(a);return[p[0]*c+p[2]*s,p[1],-p[0]*s+p[2]*c]},rz:(p,a)=>{const c=Math.cos(a),s=Math.sin(a);return[p[0]*c-p[1]*s,p[0]*s+p[1]*c,p[2]]},mix:(a,b,f)=>a.map((v,i)=>v+(b[i]-v)*f)};
const TAU=Math.PI*2,smooth=(a,b,x)=>{x=Math.max(0,Math.min(1,(x-a)/(b-a)));return x*x*(3-2*x)},frac=x=>x-Math.floor(x);
const RGB={orange:[255,104,30],crimson:[233,52,24],blue:[40,123,255],cyan:[100,216,255],silver:[201,209,224],warm:[245,241,232],gold:[220,168,90],violet:[140,80,255]};
const ink=(c,a)=>`rgba(${c[0]|0},${c[1]|0},${c[2]|0},${Math.max(0,Math.min(1,a))})`;
function view(x,cx,cy,s,rot){const pr=p=>{const q=rot(p),z=4.6/(4.6-q[2]);return[cx+q[0]*s*z,cy-q[1]*s*z,q[2],z]};return{pr,
  line(a,b,col,al,w=1.6){const A=pr(a),B=pr(b),z=.35+.65*smooth(-1.4,1.4,(A[2]+B[2])/2);x.strokeStyle=ink(col,al*z);x.lineWidth=w*(.6+.6*z);x.beginPath();x.moveTo(A[0],A[1]);x.lineTo(B[0],B[1]);x.stroke()},
  dot(p,col,al,r=3){const A=pr(p),z=.35+.65*smooth(-1.4,1.4,A[2]);x.fillStyle=ink(col,al*z);x.beginPath();x.arc(A[0],A[1],r*A[3]*(.6+.5*z),0,TAU);x.fill()},
  poly(ps,col,al,edge,ea=0,w=1.6){const P=ps.map(pr);x.beginPath();P.forEach((q,i)=>i?x.lineTo(q[0],q[1]):x.moveTo(q[0],q[1]));x.closePath();x.fillStyle=ink(col,al);x.fill();if(ea){x.strokeStyle=ink(edge||col,ea);x.lineWidth=w;x.stroke()}}}}
const ball=n=>Array.from({length:n},(_,i)=>{const y=1-2*(i+.5)/n,r=Math.sqrt(1-y*y),a=i*2.399963;return[Math.cos(a)*r,y,Math.sin(a)*r]});
const near=(P,k)=>{const E=new Set;P.forEach((p,i)=>P.map((q,j)=>[Math.hypot(p[0]-q[0],p[1]-q[1],p[2]-q[2]),j]).sort((a,b)=>a[0]-b[0]).slice(1,k+1).forEach(([,j])=>E.add(i<j?i+','+j:j+','+i)));return[...E].map(e=>e.split(',').map(Number))};
const PH=(1+Math.sqrt(5))/2,ICO=[];for(const a of[-1,1])for(const b of[-PH,PH])ICO.push([0,a,b],[a,b,0],[b,0,a]);ICO.forEach(p=>{const l=Math.hypot(...p);p.forEach((v,i)=>p[i]=v/l)});
const ICOE=near(ICO,5),ICOF=[];for(let a=0;a<12;a++)for(let b=a+1;b<12;b++)for(let c=b+1;c<12;c++){const d=(i,j)=>Math.hypot(ICO[i][0]-ICO[j][0],ICO[i][1]-ICO[j][1],ICO[i][2]-ICO[j][2])<1.1;if(d(a,b)&&d(b,c)&&d(a,c))ICOF.push([a,b,c])}
function solid(v,P,F,cols,al,edge,ea,w){const L=[-.45,.65,.6];F.map(f=>{const p=f.map(i=>P[i]),q=p.map(k=>v.pr(k)),z=(q[0][2]+q[1][2]+q[2][2])/3;return[z,p,q]}).sort((a,b)=>a[0]-b[0]).forEach(([z,p,q],i)=>{const ar=(q[1][0]-q[0][0])*(q[2][1]-q[0][1])-(q[1][1]-q[0][1])*(q[2][0]-q[0][0]);const m=smooth(-1,1,z);v.poly(p,V.mix(cols[0],cols[1],frac(m*1.7+i*.137)),al*(.25+.75*m),edge,ea*(.3+.7*m),w)})}
const bx=(v,c,h,col,fill,ea,w)=>{const p=[];for(const a of[-1,1])for(const b of[-1,1])for(const d of[-1,1])p.push([c[0]+a*h[0],c[1]+b*h[1],c[2]+d*h[2]]);if(fill){v.poly([p[2],p[3],p[7],p[6]],col,fill);v.poly([p[1],p[3],p[7],p[5]],col,fill*.5);v.poly([p[4],p[5],p[7],p[6]],col,fill*.35)}for(const[a,b]of[[0,1],[0,2],[0,4],[1,3],[1,5],[2,3],[2,6],[3,7],[4,5],[4,6],[5,7],[6,7]])v.line(p[a],p[b],col,ea,w)};
const plate=(t,b,f)=>rays(t,G.spp,{},b,f);

/* intelligence → engineering → products → value, strung on the stream */
const BRAIN=ball(54),BRE=near(BRAIN,3);
const NODES=ball(46).map((_,i,a)=>a[(i*17+5)%46]).map((p,i)=>{const r=i<7?.45:i<20?.78:1.12;return p.map(v=>v*r)}),NLINK=NODES.map((p,i)=>[i,NODES.slice(0,i<7?0:i<20?7:20).map((q,j)=>[Math.hypot(p[0]-q[0],p[1]-q[1],p[2]-q[2]),j]).sort((a,b)=>a[0]-b[0])[0]?.[1]]);
const STAGE=[
 (x,cx,cy,s,t)=>{const v=view(x,cx,cy,s,p=>V.rx(V.ry(p,TAU*t),.3));BRE.forEach(([a,b],i)=>{v.line(BRAIN[a],BRAIN[b],RGB.blue,.62,1.5);const u=frac(t*2+i*.618);if(i%3===0)v.dot(V.mix(BRAIN[a],BRAIN[b],u),RGB.cyan,Math.sin(u*Math.PI),2.6)});BRAIN.forEach((p,i)=>v.dot(p,i%5?RGB.cyan:RGB.warm,.45+.55*Math.pow(.5+.5*Math.sin(TAU*(t*2+i*.31)),3),i%5?2.6:4.2));ICOE.forEach(([a,b])=>v.line(ICO[a].map(k=>k*.42),ICO[b].map(k=>k*.42),RGB.warm,.5,1.4))},
 (x,cx,cy,s,t)=>{const v=view(x,cx,cy,s,p=>V.rx(V.ry(p,.78+.18*Math.sin(TAU*t)),.62)),go=.5-.5*Math.cos(TAU*t);[-.62,-.2,.22].forEach((y,l)=>{for(let i=0;i<4;i++)for(let j=0;j<4;j++){const h=frac(Math.sin((i*7+j*13+l*31)*12.9)*437.5),k=smooth(h*.45,.55+h*.4,1-go),d=(1-k);const c=[(i-1.5)*.46*(1+d*.16),y+d*(.25+h*.5)*(l-.7),(j-1.5)*.46*(1+d*.16)];bx(v,c,[.19,.055,.19],l===2?RGB.orange:l?RGB.blue:RGB.silver,.10+.22*k,.30+.45*k,1.3)}});bx(v,[0,.5,0],[.42,.09,.42],RGB.orange,.35,.9,1.8)},
 (x,cx,cy,s,t)=>{const v=view(x,cx,cy,s*1.02,p=>V.rx(V.ry(p,TAU*t),.35));solid(v,ICO,ICOF,[RGB.crimson,RGB.orange],.34,RGB.warm,.85,2.2);const q=view(x,cx,cy,s*.5,p=>V.rx(V.ry(p,-TAU*t),-.35));solid(q,ICO,ICOF,[RGB.orange,RGB.warm],.5,RGB.warm,.7,1.3)},
 (x,cx,cy,s,t)=>{const v=view(x,cx,cy,s,p=>V.rx(V.ry(p,TAU*t),.28));NLINK.forEach(([i,j],n)=>{const a=j===undefined?[0,0,0]:NODES[j];v.line(a,NODES[i],RGB.gold,.75,1.7);const u=frac(t*2-(i<7?0:i<20?.33:.66)+i*.013);v.dot(V.mix(a,NODES[i],u),RGB.warm,Math.sin(u*Math.PI)*.9,2.6)});NODES.forEach((p,i)=>v.dot(p,i<20?RGB.gold:i%4?RGB.gold:RGB.warm,.95,i<7?5:3.4));v.dot([0,0,0],RGB.warm,1,8)}];
SCENES.intro={draw(t){const{W,H}=G,[b,x]=layer('b'),[f]=layer('f');stream(x,[[SEAM.intro,-.05],[.40,.10],[.16,.12],[.05,.34],[.14,.52],[.38,.44],[.61,.52],[.835,.46],[.965,.58],[.955,.86],[SEAM.keepr,1.05]].map(p=>[p[0]*W,p[1]*H]),t,{w:13,k:.55,turns:6,packets:80});
  const xs=[.14,.375,.61,.835],y=.48*H,r=104;x.globalCompositeOperation='source-over';xs.forEach(u=>{const g=x.createRadialGradient(u*W,y,0,u*W,y,150);g.addColorStop(0,'rgba(0,0,0,.92)');g.addColorStop(.62,'rgba(0,0,0,.7)');g.addColorStop(1,'rgba(0,0,0,0)');x.fillStyle=g;x.fillRect(u*W-150,y-150,300,300)});x.globalCompositeOperation='lighter';
  STAGE.forEach((s,i)=>s(x,xs[i]*W,y,r,t));plate(t,b,f);['INTELLIGENCE','ENGINEERING','PRODUCTS','VALUE'].forEach((s,i)=>type(s,xs[i]*W,H-62,46,{al:'center',c:i===3?PAL.gold:PAL.warm}))}};

/* one cloud of light becomes an idea, code, a product, a network */
const CL=2600;function shapes(){const R=rnd(77),g=()=>(R()+R()+R()+R()-2)*1.1;const idea=[],code=[],prod=[],net=[];const rays=ball(26);
 for(let i=0;i<CL;i++){const k=rays[i%26],d=Math.pow(R(),2.4)*(i%26%3===0?1.0:.5);idea.push(i%3?[g()*.13,g()*.13,g()*.13]:k.map(v=>v*d));
  const pl=i%3,row=(i/3|0)%13,len=.35+.6*frac(Math.sin((row+pl*17)*91.7)*431.3),ind=(row*7+pl)%4*.13;code.push([-.98+ind+R()*len*1.5,.96-row*.16,(pl-1)*.55]);
  const m=i%10;if(m<4){const e=R()*2-1,s=[-1,1][R()*2|0],q=[-1,1][R()*2|0],a=R()*3|0,h=[1,.16,1];prod.push(a===0?[e*h[0],s*h[1],q*h[2]]:a===1?[s*h[0],e*h[1],q*h[2]]:[s*h[0],q*h[1],e*h[2]])}else if(m<8){const u=(Math.round((R()*2-1)*7)/7)*.92,w=(R()*2-1)*.92;prod.push(R()>.5?[u,.17,w]:[w,.17,u])}else{const a=R()*TAU,rr=.34+.02*g();prod.push([Math.cos(a)*rr,.30+R()*.12,Math.sin(a)*rr])}
  const[n,j]=NLINK[i%46],a=j===undefined?[0,0,0]:NODES[j];net.push(i%4?V.mix(a,NODES[n],R()).map(v=>v*1.12):NODES[n].map(v=>v*1.12+g()*.035))}return[idea,code,prod,net]}
const SH=shapes(),SC=[[RGB.warm,RGB.orange],[RGB.cyan,RGB.blue],[RGB.orange,RGB.silver],[RGB.gold,RGB.warm]];
SCENES.value={draw(t){const{W,H}=G,[b,x]=layer('b'),[f]=layer('f');stream(x,[[SEAM.value,-.05],[.13,.05],[.30,.10],[.60,.08],[.93,.16],[.955,.5],[.955,.84],[.86,.90],[SEAM.momentum,1.05]].map(p=>[p[0]*W,p[1]*H]),t,{w:12,k:.55,turns:5});
  const T=t*4,k=Math.floor(T)%4,m=smooth(.52,.98,frac(T)),A=SH[k],B=SH[(k+1)%4],cx=.735*W,cy=.50*H,S=178;const v=view(x,cx,cy,S,p=>V.rx(V.ry(p,.55+.5*Math.sin(TAU*t)),.42));x.globalCompositeOperation='lighter';
  const sw=Math.sin(m*Math.PI);if(k===3||(k===2&&m>.6)){const al=k===3?1-smooth(0,.4,m):smooth(.6,1,m);NLINK.forEach(([i,j])=>v.line(j===undefined?[0,0,0]:NODES[j].map(q=>q*1.12),NODES[i].map(q=>q*1.12),RGB.gold,.4*al,1.3))}
  if(k===2||(k===1&&m>.7)){const al=k===2?1-smooth(0,.4,m):smooth(.7,1,m);bx(v,[0,0,0],[1,.16,1],RGB.orange,.12*al,.6*al,1.8);bx(v,[0,.28,0],[.4,.12,.4],RGB.silver,.12*al,.6*al,1.5)}
  for(let i=0;i<CL;i++){const l=smooth(0,1,Math.max(0,Math.min(1,m*1.35-(i%97)/97*.35)));let p=V.mix(A[i],B[i],l);const w=Math.sin(l*Math.PI);if(w>.01){p=V.ry(p,w*1.1);const q=1+w*.28*((i*7)%11/11-.3);p=p.map(z=>z*q)}const c=V.mix(SC[k][i%4===0?0:1],SC[(k+1)%4][i%4===0?0:1],l),P=v.pr(p),z=.35+.65*smooth(-1.3,1.3,P[2]);x.fillStyle=ink(c,((k===0?.35:.72)*(1-l)+(k===3?.35:.72)*l)*z);const r=(i%4===0?2.6:1.7)*P[3];x.fillRect(P[0]-r/2,P[1]-r/2,r,r)}
  if(k===0||k===3){const al=k===0?1-smooth(0,.6,m):smooth(.7,1,m);v.dot([0,0,0],RGB.warm,al,13)}
  plate(t,b,f);type('FROM IDEAS',60,232,124);type('TO VALUE',60,340,124);
  const on=i=>{const d=Math.min(frac(t-(i+.22)/4),frac((i+.22)/4-t));return 1-smooth(.085,.15,d)};let X=62;['IDEA','CODE','PRODUCT','VALUE'].forEach((s,i)=>{const a=on(i);const w=type(s,X,426,42,{c:i===3?PAL.gold:i===2?PAL.orange:i===1?PAL.cyan:PAL.warm,a:.38+.62*a});const c=G.c2;c.fillStyle=ink(RGB[['warm','cyan','orange','gold'][i]],a);c.fillRect(X,440,w,4);X+=w+24;if(i<3){type('→',X,424,32,{mono:1,c:PAL.silver,a:.6});X+=43}})}};

/* six things in orbit; labels come from copy.json */
const ORB=[(v,t)=>{solid(v,ICO,ICOF,[RGB.blue,RGB.cyan],.25,RGB.cyan,.9,1.8)},
 (v,t)=>{const P=Array.from({length:6},(_,i)=>[Math.cos(i*TAU/6),.0,Math.sin(i*TAU/6)]);P.forEach((p,i)=>{v.line([0,0,0],p,RGB.violet,.8,1.8);v.line(p,P[(i+1)%6],RGB.violet,.4,1.3);v.dot(V.mix([0,0,0],p,frac(t*3)),RGB.warm,.9,3);v.dot(p,RGB.cyan,1,6)});v.dot([0,0,0],RGB.orange,1,11)},
 (v,t)=>{for(let r=0;r<2;r++){const R=r?.62:1,n=r?12:20,d=r?-1:1;let q=null;for(let i=0;i<=n*4;i++){const a=i/(n*4)*TAU+d*t*TAU*(r?5/12:3/20),R2=R*(((i>>1)&1)?1:.86),p=[Math.cos(a)*R2,Math.sin(a)*R2,r*.3-.15];if(q)v.line(q,p,r?RGB.cyan:RGB.orange,.95,2);q=p}}v.dot([0,0,.1],RGB.warm,1,7)},
 (v,t)=>{const s=.62+.0*t;bx(v,[0,0,0],[.82,.82,.82],RGB.silver,.05,.85,1.8);const e=.42+.10*Math.sin(TAU*t);bx(v,[0,0,0],[e,e,e],RGB.blue,.22,1,1.8);for(const a of[-1,1])for(const b of[-1,1])for(const c of[-1,1])v.line([a*e,b*e,c*e],[a*.82,b*.82,c*.82],RGB.cyan,.6,1.3)},
 (v,t)=>{for(let i=0;i<4;i++){const g=.36+.14*Math.sin(TAU*t);bx(v,[0,(i-1.5)*g,0],[.8-.1*i,.06,.8-.1*i],[RGB.silver,RGB.blue,RGB.crimson,RGB.orange][i],.24,.95,1.7)}},
 (v,t)=>{let q=null;for(let i=0;i<=90;i++){const u=i/90,a=u*TAU*2.5,p=[Math.cos(a)*(.95-.7*u),-.9+1.9*u,Math.sin(a)*(.95-.7*u)];if(q)v.line(q,p,RGB.gold,.9,2.4);q=p}for(let i=0;i<5;i++){const u=frac(t+i/5),a=u*TAU*2.5;v.dot([Math.cos(a)*(.95-.7*u),-.9+1.9*u,Math.sin(a)*(.95-.7*u)],RGB.warm,Math.sin(u*Math.PI),5)}v.dot([0,1.05,0],RGB.warm,1,6)}];
SCENES.frontier={draw(t){const{W,H}=G,[b,x]=layer('b'),[f]=layer('f'),cx=.5*W,cy=.60*H;stream(x,[[SEAM.frontier,-.05],[.14,.06],[.045,.16],[.028,.55],[.05,.90],[.20,.965],[.45,.965],[SEAM.closing,1.05]].map(p=>[p[0]*W,p[1]*H]),t,{w:12,k:.55,turns:5});x.globalCompositeOperation='lighter';
  [[.20,.15],[.335,.235],[.40,.30]].forEach(([a,c],i)=>{x.strokeStyle=ink(i%2?RGB.orange:RGB.blue,.34);x.lineWidth=1.3;x.beginPath();x.ellipse(cx,cy,a*W,c*H,0,0,TAU);x.stroke();for(let j=0;j<45;j++){const u=j/45*TAU+(i%2?-1:1)*t*TAU/9,k=j%5===0;x.fillStyle=ink(i%2?RGB.orange:RGB.cyan,k?.85:.35);const r=k?2.2:1.2;x.beginPath();x.arc(cx+Math.cos(u)*a*W,cy+Math.sin(u)*c*H,r,0,TAU);x.fill()}});
  const g=x.createRadialGradient(cx,cy,0,cx,cy,70);g.addColorStop(0,'rgba(255,210,160,.9)');g.addColorStop(.12,'rgba(255,104,30,.55)');g.addColorStop(1,'rgba(40,80,255,0)');x.fillStyle=g;x.fillRect(cx-70,cy-70,140,140);
  const pos=[[.215,.37],[.50,.315],[.80,.37],[.215,.715],[.50,.765],[.80,.715]];pos.forEach(([u,w],i)=>{const dx=Math.sin(TAU*(t+i/6))*7,dy=Math.cos(TAU*(t+i/6))*5,X=u*W+dx,Y=w*H+dy;x.globalCompositeOperation='source-over';const q=x.createRadialGradient(X,Y,0,X,Y,80);q.addColorStop(0,'rgba(0,0,0,.85)');q.addColorStop(1,'rgba(0,0,0,0)');x.fillStyle=q;x.fillRect(X-80,Y-80,160,160);x.globalCompositeOperation='lighter';const s=[1,2/6,1,1,1,1][0];ORB[i](view(x,X,Y,i===2?52:i===3?43:i===4?47:56,p=>i===2?V.rx(V.ry(p,.5*Math.sin(TAU*t)),.3):V.rx(V.ry(p,TAU*t*(i===1?1/6:i===3||i===4?.25:1)),i===1?.75:.45)),t)});
  plate(t,b,f);type('EXPLORING THE FRONTIER',W/2,112,92,{al:'center'});G.copy.frontier.forEach((s,i)=>type(s,pos[i][0]*W,pos[i][1]*H+104,36,{al:'center',c:i===5?PAL.gold:PAL.warm}))}};

/* everything falls to one point, and light leaves it */
SCENES.closing={draw(t){const{W,H}=G,[b,x]=layer('b'),[f]=layer('f'),cx=.5*W,cy=.60*H,R=rnd(5);x.globalCompositeOperation='lighter';stream(x,[[cx,-.05*H],[cx,.12*H],[cx,.36*H],[cx,cy]],t,{w:30,k:.5,turns:2.5,packets:60,taper:s=>.25+1.3*s*(1-s)*2*(1-s*.6)});
  for(let i=0;i<5200;i++){const h=R(),u=frac(h+t*(1+(i%5===0))),e=1-u,r=Math.pow(e,1.9)*(.18+.34*R())*W,a=R()*TAU+Math.pow(u,2.2)*7,y=cy-Math.pow(e,1.25)*(.16+.50*R())*H,px=cx+Math.cos(a)*r,py=y+Math.sin(a)*r*.17,c=[RGB.orange,RGB.blue,RGB.silver,RGB.cyan,RGB.crimson][i%5],al=smooth(0,.12,u)*smooth(1,.97,u)*(.35+.65*(.5+.5*Math.sin(a))),s=(1+2.8*R()*(R()>.9?2.4:1))*(.45+.75*e);x.fillStyle=ink(c,al);x.fillRect(px-s/2,py-s/2,s,s)}
  const p=.8+.2*Math.sin(TAU*t);for(const[w,h,c,a]of[[W*.48,5,'60,110,255',.8],[W*.30,2.5,'255,190,130',1],[W*.16,16,'255,110,40',.5]]){const g=x.createRadialGradient(0,0,0,0,0,1);g.addColorStop(0,`rgba(${c},${a*p})`);g.addColorStop(1,`rgba(${c},0)`);x.save();x.translate(cx,cy);x.scale(w,h);x.fillStyle=g;x.fillRect(-1,-1,2,2);x.restore()}
  const bm=x.createLinearGradient(0,cy,0,H);bm.addColorStop(0,`rgba(255,225,190,${.95*p})`);bm.addColorStop(.25,`rgba(255,120,50,${.5*p})`);bm.addColorStop(1,'rgba(40,90,255,0)');x.fillStyle=bm;for(const w of[3,10,34]){x.globalAlpha=w===3?1:w===10?.4:.12;x.fillRect(cx-w/2,cy,w,H-cy)}x.globalAlpha=1;
  const g=x.createRadialGradient(cx,cy,0,cx,cy,60);g.addColorStop(0,'rgba(255,245,230,1)');g.addColorStop(.12,'rgba(255,190,120,.8)');g.addColorStop(1,'rgba(255,80,20,0)');x.fillStyle=g;x.fillRect(cx-60,cy-60,120,120);
  plate(t,b,f);const c=G.c2;c.save();c.shadowColor='rgba(3,3,5,1)';c.shadowBlur=26;type('THE FUTURE IS BUILT, NOT WAITED FOR.',W/2,H-34,G.fs||87,{al:'center'});c.restore()}};

/* the stack, pulled apart; layer names and contents come from copy.json */
SCENES.core={draw(t){const{W,H}=G,[b,x]=layer('b'),[f]=layer('f');stream(x,[[SEAM.core,-.05],[.85,.05],[.74,.115],[.56,.125],[.5,.20],[.5,.5],[.5,.90],[.42,.955],[.22,.95],[SEAM.value,1.05]].map(p=>[p[0]*W,p[1]*H]),t,{w:12,k:.55,turns:7});rays(t,G.spp,{uObj:[0,-.32,0],uFoc:G.foc},b,f);
  type('THE COMPUTATIONAL CORE',60,96,G.ts||80);const c=G.c2;G.copy.core.forEach((l,i)=>{const y=H*(.247+i*.1225),L=i%2===0,X=L?60:W-60,al=L?'left':'right',col=[PAL.cyan,PAL.blue,'#9C7BFF',PAL.orange,PAL.crimson,PAL.gold][i];type(l[0],X,y,44,{al,c:PAL.warm});l[1].forEach((s,j)=>type(s,X,y+36+j*31,25,{al,mono:1,c:PAL.silver}));
    const u=frac(t-i/6),a=.35+.65*Math.exp(-u*4);c.strokeStyle=col;c.globalAlpha=a;c.lineWidth=2.5;c.beginPath();const tw=L?W*.315:W*.685,yy=y-14;c.moveTo(L?60+wid(l[0],44)+16:W-60-wid(l[0],44)-16,yy);c.lineTo(tw,yy);c.lineTo(tw+(L?34:-34),yy+18);c.stroke();c.globalAlpha=1})}};
function wid(s,z){const c=G.c2;c.save();c.font=`900 ${z}px Archivo`;c.fontStretch='extra-condensed';const w=c.measureText(s).width;c.restore();return w}

/* phone version of the hero: same machine, name above it */
SCENES['hero-mobile']={draw(t){const[f,x]=layer('f'),W=G.W,H=G.H;stream(x,[[.62*W,.84*H],[.54*W,.87*H],[.46*W,.92*H],[SEAM.intro*W,1.05*H]],t,{w:15,k:.7,turns:1.2,fade:[.45,0],packets:26});rays(t,G.spp,{uCam:G.cam,uMid:G.mid},null,f);const c=G.c2,g=c.createLinearGradient(0,0,0,600);g.addColorStop(0,'rgba(3,3,5,.9)');g.addColorStop(.85,'rgba(3,3,5,.5)');g.addColorStop(1,'rgba(3,3,5,0)');c.fillStyle=g;c.fillRect(0,0,G.W,600);
  type('TAVNEET',36,206,218);type('SINGH.',36,384,218);type('BUILD WHAT DOESN’T EXIST.',39,448,61,{c:PAL.orange});type('AI × ENGINEERING × BUSINESS',40,504,33,{mono:1});type('Mathematics & Computing · JIIT Noida',40,552,31,{mono:1,c:PAL.silver})}};
/* the quiet hole behind the activity spiral */
SCENES.well={draw(t){rays(t,G.spp,{uCam:G.cam,uMid:G.mid})}};
/* avatars: no lettering, one strong shape in a circle */
SCENES['avatar-singularity']={draw(t){rays(t,G.spp,{uCam:G.cam,uMid:G.mid})}};
SCENES['avatar-core']={draw(t){const[b,x]=layer('b'),[f]=layer('f');const g=x.createRadialGradient(512,512,60,512,512,520);g.addColorStop(0,'rgba(46,66,150,1)');g.addColorStop(1,'rgba(0,0,0,1)');x.fillStyle=g;x.fillRect(0,0,1024,1024);rays(t,G.spp,{uObj:[0,0,0],uFoc:G.foc},b,f)}};
SCENES['avatar-horizon']={draw(t){const[b,x]=layer('b'),[f]=layer('f'),R=rnd(9);x.globalCompositeOperation='lighter';x.translate(512,512);x.rotate(-.55);
  for(const side of[0,1])for(let i=0;i<300;i++){const u=R(),r=228+Math.pow(u,1.5)*150,a0=side*Math.PI+u*.95-.25+R()*.1,len=(2.55-u*1.15)*(.75+.25*R());const col=side?(u<.25?[120,215,255]:[34,105,255]):(u<.25?[255,196,120]:[255,84+R()*30,22]);const n=36;for(let k=0;k<n;k++){const s=k/n,rr=r*(1+.16*s*u);x.strokeStyle=ink(col,Math.pow(Math.sin(Math.PI*Math.min(1,s*.93+.05)),.8)*(.30+.35*R()*(1-u)));x.lineWidth=2.2+3.4*(1-u);x.beginPath();x.arc(0,0,rr,a0+s*len,a0+(s+1.15/n)*len);x.stroke()}}
  x.setTransform(1,0,0,1,0,0);rays(t,G.spp,{},b,f)}};
