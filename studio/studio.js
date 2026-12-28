/* Offline renderer. Runs in headless Chrome: ray-marched shader passes, bloom, tone map, then type. */
const G={};
const compile=(vs,fs)=>{const gl=G.gl,p=gl.createProgram();for(const[t,s]of[[gl.VERTEX_SHADER,vs],[gl.FRAGMENT_SHADER,fs]]){const o=gl.createShader(t);gl.shaderSource(o,s);gl.compileShader(o);if(!gl.getShaderParameter(o,gl.COMPILE_STATUS))throw Error(gl.getShaderInfoLog(o));gl.attachShader(p,o)}gl.linkProgram(p);if(!gl.getProgramParameter(p,gl.LINK_STATUS))throw Error(gl.getProgramInfoLog(p));return p};
const VS='#version 300 es\nvoid main(){vec2 p=vec2((gl_VertexID<<1)&2,gl_VertexID&2);gl_Position=vec4(p*2.-1.,0,1);}';
const HEAD='#version 300 es\nprecision highp float;out vec4 O;uniform sampler2D a,b;uniform vec2 uRes,d;uniform float k;';
const target=(w,h)=>{const gl=G.gl,t=gl.createTexture(),f=gl.createFramebuffer();gl.bindTexture(gl.TEXTURE_2D,t);gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA16F,w,h,0,gl.RGBA,gl.HALF_FLOAT,null);for(const[k,v]of[[gl.TEXTURE_MIN_FILTER,gl.LINEAR],[gl.TEXTURE_MAG_FILTER,gl.LINEAR],[gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE],[gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE]])gl.texParameteri(gl.TEXTURE_2D,k,v);gl.bindFramebuffer(gl.FRAMEBUFFER,f);gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.COLOR_ATTACHMENT0,gl.TEXTURE_2D,t,0);return{t,f,w,h}};
const upload=(tex,src,mip)=>{const gl=G.gl;tex=tex||gl.createTexture();gl.bindTexture(gl.TEXTURE_2D,tex);gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL,true);gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,src);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE);return tex};
const bind=(p,o)=>{const gl=G.gl;gl.useProgram(p);let unit=0;for(const[k,v]of Object.entries(o)){const l=gl.getUniformLocation(p,k);if(v&&v.tex){gl.activeTexture(gl.TEXTURE0+unit);gl.bindTexture(gl.TEXTURE_2D,v.tex);gl.uniform1i(l,unit++)}else if(typeof v==='number')gl.uniform1f(l,v);else if(v)gl['uniform'+v.length+'fv'](l,v)}};
const mk=(w,h)=>{const c=document.createElement('canvas');c.width=w;c.height=h;return c};
const rnd=s=>()=>{s=(s*1664525+1013904223)>>>0;return s/4294967296};

/* 4×4 engraved faces. red = lit traces, green = pale metal, blue = hot points */
function atlas(){const S=512,c=mk(S*4,S*4),x=c.getContext('2d');x.fillStyle='#000';x.fillRect(0,0,c.width,c.height);x.globalCompositeOperation='lighter';
 for(let id=0;id<16;id++){const R=rnd(id*977+5);x.save();x.translate(id%4*S,(3-(id>>2))*S);x.beginPath();x.rect(0,0,S,S);x.clip();x.lineJoin='round';
  if(id<14){x.strokeStyle='rgb(0,150,0)';x.lineWidth=6;x.strokeRect(26,26,S-52,S-52);
   const m=id%4,core=m===0?[150,150,212,212]:m===1?[96,176,320,160]:m===2?[190,110,132,292]:[120,120,272,272];
   x.fillStyle='rgb(0,120,0)';x.fillRect(...core);x.strokeStyle='rgb(230,0,0)';x.lineWidth=5;x.strokeRect(...core);
   for(let i=0;i<34;i++){const sd=i%4,o=60+R()*(S-120),g=24*Math.round(o/24);let px,py,qx,qy;const cx=core[0]+core[2]/2,cy=core[1]+core[3]/2;
    x.beginPath();if(sd<2){px=g;py=sd?S-34:34;qy=sd?core[1]+core[3]:core[1];qx=Math.max(core[0]+8,Math.min(core[0]+core[2]-8,g));const my=(py+qy)/2+(R()-.5)*40;x.moveTo(px,py);x.lineTo(px,my);x.lineTo(qx,my+(sd?-1:1)*Math.min(30,Math.abs(qx-px)));x.lineTo(qx,qy)}
    else{py=g;px=sd===3?S-34:34;qx=sd===3?core[0]+core[2]:core[0];qy=Math.max(core[1]+8,Math.min(core[1]+core[3]-8,g));const mx=(px+qx)/2+(R()-.5)*40;x.moveTo(px,py);x.lineTo(mx,py);x.lineTo(mx+(sd===3?-1:1)*Math.min(30,Math.abs(qy-py)),qy);x.lineTo(qx,qy)}
    x.strokeStyle=`rgb(${120+R()*135|0},0,0)`;x.lineWidth=R()>.75?7:3.5;x.stroke();if(R()>.55){x.fillStyle='rgb(0,0,230)';x.fillRect(px-6,py-6,12,12)}}
   x.fillStyle='rgb(150,0,0)';const n=6+id%5;for(let i=0;i<n;i++)for(let j=0;j<n;j++)if(R()>.35){const u=core[0]+14+i*(core[2]-28)/n,v=core[1]+14+j*(core[3]-28)/n;x.fillStyle=R()>.86?'rgb(0,0,255)':`rgb(${60+R()*150|0},0,0)`;x.fillRect(u,v,(core[2]-28)/n-5,(core[3]-28)/n-5)}
  }else{x.strokeStyle='rgb(0,0,255)';x.lineWidth=9;x.strokeRect(34,34,S-68,S-68);x.lineWidth=3;x.strokeRect(56,56,S-112,S-112);x.fillStyle='rgb(255,0,0)';x.font='800 370px Archivo';x.textAlign='center';x.textBaseline='middle';x.fillText(id===14?'₹':'$',S/2,S/2+22)}
  x.restore()}return c}

async function init(o){Object.assign(G,o);const W=o.W,H=o.H;
 for(const[n,u,d]of[['Archivo','../assets/fonts/Archivo.ttf',{weight:'100 900',stretch:'62% 125%'}],['Plex','../assets/fonts/IBMPlexMono-Medium.ttf',{}]]){const f=new FontFace(n,`url(${u})`,d);await f.load();document.fonts.add(f)}
 G.view=mk(W,H);G.c2=G.view.getContext('2d');
 if(o.shader){const c=mk(W,H),gl=G.gl=c.getContext('webgl2',{antialias:false,preserveDrawingBuffer:true,powerPreference:'high-performance'});gl.getExtension('EXT_color_buffer_float');gl.getExtension('EXT_float_blend');G.glc=c;
  gl.bindVertexArray(gl.createVertexArray());G.main=compile(VS,o.common+o.shader);
  G.blur=compile(VS,HEAD+'void main(){vec2 u=gl_FragCoord.xy/uRes;vec3 s=vec3(0);float w=0.;for(int i=-8;i<=8;i++){float g=exp(-float(i*i)/24.);s+=min(texture(a,u+d*float(i)).rgb,vec3(14.))*g;w+=g;}O=vec4(s/w,1);}');
  G.comp=compile(VS,HEAD+`uniform sampler2D c,e,f1,front;uniform float n;vec3 ac(vec3 x){return clamp((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0.,1.);}
   void main(){vec2 u=gl_FragCoord.xy/uRes;vec3 s=texture(a,u).rgb;vec4 fr=texture(front,u);s+=pow(fr.rgb,vec3(2.2))*3.2;s+=(texture(b,u).rgb*.10+texture(c,u).rgb*.085+texture(e,u).rgb*.07+texture(f1,u).rgb*.055)*k;
   s=ac(s*.92);s=pow(s,vec3(1./2.2));s=max(s,vec3(3,3,5)/255.);O=vec4(s,1);}`);
  G.acc=target(W,H);G.mips=[2,4,8,16].map(q=>[target(W/q|0,H/q|0),target(W/q|0,H/q|0)]);
  G.atlas=upload(null,atlas());G.blank=mk(4,4);G.tb=upload(null,G.blank);G.tf=upload(null,G.blank);G.aux=null;
  if(o.aux){const i=new Image;i.src=o.aux;await i.decode();G.aux=upload(null,i)}}
 G.scene=SCENES[o.scene];if(G.scene.setup)await G.scene.setup(G);return'ok'}

function rays(t,N,uni,back,front){const gl=G.gl,{W,H}=G;gl.disable(gl.BLEND);upload(G.tb,back||G.blank);upload(G.tf,front||G.blank);
 gl.bindFramebuffer(gl.FRAMEBUFFER,G.acc.f);gl.viewport(0,0,W,H);gl.clearColor(0,0,0,0);gl.clear(gl.COLOR_BUFFER_BIT);gl.enable(gl.BLEND);gl.blendColor(1/N,1/N,1/N,1/N);gl.blendFunc(gl.CONSTANT_COLOR,gl.ONE);gl.enable(gl.SCISSOR_TEST);const px=new Float32Array(4);
 for(let i=0;i<N;i++){const jx=((i*.754877666+.5)%1)-.5,jy=((i*.569840291+.5)%1)-.5;
  bind(G.main,{uRes:[W,H],uJit:[jx,jy],uT:t+(i/N-.5)*G.shutter/G.frames,uSpec:(i+.5)/N,uWave:[0,1,2].map(q=>1+.8*Math.cos(6.28318*((i+.5)/N-(q+.5)/3))),uAtlas:{tex:G.atlas},uBack:{tex:G.tb},uAux:G.aux?{tex:G.aux}:{tex:G.tb},...uni});
  for(let y=0;y<H;y+=G.tile)for(let x=0;x<W;x+=G.tile){gl.scissor(x,y,G.tile,G.tile);gl.drawArrays(gl.TRIANGLES,0,3);gl.flush()}gl.readPixels(0,0,1,1,gl.RGBA,gl.FLOAT,px)}
 gl.disable(gl.SCISSOR_TEST);gl.disable(gl.BLEND);let src=G.acc;
 for(const[A,B]of G.mips){for(const[to,fr,d]of[[A,src,[1.6/A.w,0]],[B,A,[0,1.6/A.h]]]){gl.bindFramebuffer(gl.FRAMEBUFFER,to.f);gl.viewport(0,0,to.w,to.h);bind(G.blur,{uRes:[to.w,to.h],a:{tex:fr.t},d});gl.drawArrays(gl.TRIANGLES,0,3)}src=B}
 gl.bindFramebuffer(gl.FRAMEBUFFER,null);gl.viewport(0,0,W,H);const m=G.mips.map(q=>({tex:q[1].t}));bind(G.comp,{uRes:[W,H],a:{tex:G.acc.t},b:m[0],c:m[1],e:m[2],f1:m[3],front:{tex:G.tf},k:G.bloom??1});gl.drawArrays(gl.TRIANGLES,0,3);G.c2.drawImage(G.glc,0,0)}

async function frame(t,type='image/png',q){G.c2.globalCompositeOperation='source-over';G.c2.globalAlpha=1;G.c2.clearRect(0,0,G.W,G.H);await G.scene.draw(t,G);return G.view.toDataURL(type,q).split(',')[1]}
