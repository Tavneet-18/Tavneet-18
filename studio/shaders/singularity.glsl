// A Schwarzschild black hole (rs = 1). Every ray is integrated along its null geodesic,
// so the far side of the disk really is bent up and over the shadow.
// The disk is a machine: ten rings of 48 parts, each ring turning a whole number of parts per loop.
uniform vec4 uCam;    // distance, elevation, roll, zoom
uniform vec4 uMid;    // hole position on screen (0..1), exposure of text side, chips on/off
const float R0=4.05, GROW=1.125; const float N=48.; const float RINGS=10.;
float turns(float i){return i<2.?12.:i<4.?10.:i<6.?8.:i<8.?8.:6.;}
struct Cell{vec3 q;vec3 b;float id,kind,ring,edge,lift;};
Cell cellAt(vec3 p){
  Cell c; float r=length(p.xz), i=floor(log(r/R0)/log(GROW)); c.ring=i;
  float ra=R0*pow(GROW,i), rm=ra*(1.+GROW)*.5, w=ra*(GROW-1.);
  float k=turns(i), a=atan(p.z,p.x)/TAU*N+k*uT+mod(i,2.)*.5, j=floor(a);
  c.id=mod(mod(j,k)+k,k)+i*17.; float h=h11(c.id+3.1),g=h11(c.id*1.7+9.);
  float arc=TAU*rm/N; vec2 s=vec2(w,arc)*.5;
  c.q=vec3(r-ra-w*.5, p.y, (a-j-.5)*arc);
  c.kind=floor(h*5.);                                       // 0,1 packages  2 glass tile  3 split  4 tower
  bool coin=(i==7.||i==4.)&&(mod(c.id-i*17.,4.)==1.); if(coin)c.kind=6.;
  c.lift=(g-.5)*.16*(1.+i*.10)+(coin?.10:0.);
  float ht=c.kind==4.?.20:c.kind==2.?.05:coin?.07:.085; ht*=rm/7.;
  c.b=vec3(s.x*(.80+.12*g),ht,s.y*(.70+.22*h11(c.id+40.)));
  if(c.kind==4.)c.b.xz*=.72;
  if(c.kind==3.){c.q.z=abs(c.q.z)-s.y*.5;c.b.z=s.y*.38;}
  c.edge=min(s.x-abs(r-ra-w*.5),(.5-abs(a-j-.5))*arc);
  c.q.y-=c.lift*.8; float tl=(h-.5)*.28; c.q.xy=rot(tl)*c.q.xy; c.q.yz=rot((g-.5)*.22)*c.q.yz;
  return c;}
float chips(vec3 p,out Cell c){
  float r=length(p.xz);
  if(r<R0-.05||r>R0*pow(GROW,RINGS)+.05){float d=max(R0-r,r-R0*pow(GROW,RINGS));return max(d,.06);}
  c=cellAt(p); float d=box(c.q,c.b,.012+.004*c.ring);
  if(c.kind<2.||c.kind==6.)d=min(d,box(c.q+vec3(0,c.b.y*.75,0),vec3(c.b.x+.035,.008,c.b.z*.86),.004));   // legs
  if(c.kind<1.)d=min(d,box(c.q-vec3(0,c.b.y,0),vec3(c.b.x*.62,c.b.y*.3,c.b.z*.62),.006));              // lid
  return min(d,max(c.edge,0.)+.018);}
float track(float a,float lr){                               // light running in fibre tracks around the hole
  float j=floor(lr*46.),k=6.+floor(h11(j*3.7)*7.)+4.*smoothstep(2.4,1.,lr), s=0.; k=floor(k);
  for(int o=0;o<2;o++){float m=o==0?1.:3.,x=(a/TAU*N+k*uT)*m,i=floor(x),f=x-i;f=f*f*(3.-2.*f);
    float A=h21(vec2(mod(mod(i,k*m)+k*m,k*m),j+float(o)*91.)),B=h21(vec2(mod(mod(i+1.,k*m)+k*m,k*m),j+float(o)*91.));
    s+=mix(A,B,f)*(o==0?.65:.35);}
  float e=abs(fract(lr*46.)-.5); return pow(s,3.2)*smoothstep(.5,.12,e);}
float motes(vec3 p,float a,float rc,float lr){              // sparks that spiral inwards, one turn of the pattern per loop
  float u=lr*13.+uT*2., w=a/TAU*66.-lr*20.; vec2 i=floor(vec2(u,w)),f=fract(vec2(u,w))-.5; i.x=mod(i.x,2.);i.y=mod(i.y,66.);
  float h=h21(i+5.); if(h<.62)return 0.; vec2 o=vec2(h21(i+1.),h21(i+2.))*.5-.25; vec2 q=(f-o)*vec2(rc/13.,rc/10.5);
  float y=p.y-.16-.22*h21(i+8.); return 130.*exp(-(dot(q,q)+y*y)*1500./(rc*.35));}
vec3 stars(vec3 d){vec3 c=vec3(0);vec2 u=vec2(atan(d.z,d.x),asin(clamp(d.y,-1.,1.)))*70.;vec2 i=floor(u),f=fract(u)-.5;
  float h=h21(i);if(h>.985){vec2 o=vec2(h21(i+7.),h21(i+13.))*.6-.3;c+=mix(WARM,CYAN,h21(i+3.))*exp(-dot(f-o,f-o)*260.)*(.3+1.2*h21(i+21.));}return c;}
void main(){
  vec2 px=gl_FragCoord.xy+uJit; vec2 uv=(px-uMid.xy*uRes)/uRes.y; uv=rot(uCam.z)*uv;
  float D=uCam.x, el=uCam.y; vec3 ro=vec3(0,sin(el),cos(el))*D;
  vec3 f=-normalize(ro),rt=normalize(cross(f,vec3(0,1,0))),up=cross(rt,f);
  vec3 v=normalize(f*uCam.w+rt*uv.x+up*uv.y),p=ro; float h2=dot(cross(p,v),cross(p,v));
  vec3 col=vec3(0); float tr=1.; float shadow=0.; bool hit=false; float dith=h21(px+fract(uJit*71.)*97.);
  p+=v*dith*.12; float top=R0*pow(GROW,RINGS);
  for(int n=0;n<520;n++){
    float r=length(p); if(r<1.02){shadow=1.;break;} if(r>D+3.&&dot(p,v)>0.)break;
    float rc=length(p.xz), st=clamp((r-1.)*.10,.018,.7); float ay=abs(p.y);
    if(rc<top+1.5){ float slab=max(ay-.42,0.); float rin=max(2.55-rc,0.);
      st=min(st,max(slab*.85+rin*.4,.05));
      if(uMid.w>.5&&ay<.46&&rc>R0-.3&&rc<top+.2){
        Cell c; float d=chips(p,c);
        if(d<.0045&&rc>R0&&rc<top){                          // struck a component
          vec2 e=vec2(.004,0);Cell q; vec3 nn=normalize(vec3(chips(p+e.xyy,q)-chips(p-e.xyy,q),chips(p+e.yxy,q)-chips(p-e.yxy,q),chips(p+e.yyx,q)-chips(p-e.yyx,q)));
          vec3 L=normalize(-p+vec3(0,1.1,0)); vec3 tang=normalize(vec3(p.z,0,-p.x)); float dop=dot(tang,-v);
          float cool=smoothstep(-.25,.45,dop+.12*sin(c.id*4.)); vec3 lit=mix(ORANGE,BLUE,cool);
          vec3 rf=reflect(v,nn); bool lid=nn.y>.6;
          float heat=pow(R0/rc,1.6);
          vec3 base=c.kind==2.?mix(ORANGE,BLUE,cool)*.05:c.kind==6.?vec3(.012):vec3(.030,.034,.045);
          vec3 s=base*(max(dot(nn,L),0.)*HOT*9.*heat+max(dot(nn,normalize(vec3(-.5,.7,.4))),0.)*vec3(.5,.62,1.)*1.7+.10);
          s+=studio(rf)*(.10+.5*pow(1.-max(dot(nn,-v),0.),4.))*(c.kind==6.?.8:1.);
          s+=HOT*pow(max(dot(rf,L),0.),14.)*2.6*heat+lit*pow(max(dot(rf,L),0.),3.)*.55*heat;
          if(lid){ vec2 uvf=c.q.zx/vec2(c.b.z,c.b.x)*.5+.5; int id=c.kind==6.?(mod(c.id,8.)<4.?14:15):int(mod(floor(c.id*1.3)+c.ring,12.));
            if(c.kind==6.){uvf=vec2(uvf.x,uvf.y); vec2 wq=vec2(dot(normalize(vec2(p.x,p.z)),vec2(1,0)),dot(normalize(vec2(p.x,p.z)),vec2(0,1))); float qd=floor(atan(wq.x,wq.y)/(PI*.5)+.5); uvf=rot(qd*PI*.5)*(.5-uvf)+.5;}
            vec4 T=face(id,uvf); float pulse=.35+1.6*pow(.5+.5*sin(TAU*(uT*2.-rc*.16+h11(c.id))),6.);
            s=mix(s,s*.4+SILVER*.14*T.g,T.g*.6);
            if(c.kind==6.){ // the coin faces come apart into square motes, then reassemble
              float ph=.5-.5*cos(TAU*(uT+h11(c.id)*.5)); vec2 gq=floor(uvf*22.); float gone=step(h21(gq+c.id),ph*1.25-.22);
              float g=T.r*(1.-gone)+gone*T.r*.0; s+=mix(GOLD,HOT,.35)*g*3.4+GOLD*T.b*.7;}
            else s+=lit*T.r*pulse*(c.kind==2.?1.9:1.15)+mix(HOT,CYAN,cool)*T.b*pulse*1.1;
          } else s+=lit*.35*smoothstep(.75,1.,abs(sin(c.q.z*60./max(c.ring*.3,1.))))*heat;
          if(c.kind==2.)s+=lit*pow(1.-abs(dot(nn,v)),2.)*1.0;
          s*=pow(1.+.38*dop,2.)*(1.-.72*smoothstep(6.5,top,rc)); col+=tr*s; tr=0.; hit=true; break;}
        st=min(st,max(d*.8,.004));}
      if(ay<.5&&rc>2.5&&rc<top+1.4){                         // plasma between the parts
        float a=atan(p.z,p.x),lr=log(rc),th=.030+.012*rc; float k=track(a,lr);
        vec3 tang=normalize(vec3(p.z,0,-p.x)); float dop=dot(tang,-normalize(v)); float cool=smoothstep(-.05,.62,dop);
        float in_=smoothstep(2.5,3.0,rc), core=in_*exp(-pow((rc-2.95)/.85,2.)); float outer=uMid.w>.5?smoothstep(top+1.2,6.,rc):smoothstep(6.2,3.,rc);
        vec3 pc=mix(mix(ORANGE,CRIM,smoothstep(4.,10.,rc)),mix(BLUE,CYAN,k*.5),cool*smoothstep(3.1,5.,rc));
        float den=exp(-p.y*p.y/(th*th))*in_*outer; float ds=min(st,.22);
        vec3 em=pc*(k*9.5+.035)*pow(3.6/rc,1.15)+mix(ORANGE*1.4,HOT,.30+.5*k)*core*(.5+k*8.);
        em+=motes(p,a,rc,lr)*mix(HOT,CYAN,cool);
        col+=tr*em*den*ds*3.4*pow(1.+.36*dop,2.5); tr*=exp(-den*ds*(.7+core*1.5));}
    }
    vec3 ac=-1.5*h2*p/pow(r,5.); vec3 vm=v+ac*st*.5; p+=vm*st; v+=ac*st;
    if(tr<.01)break;
  }
  if(!hit&&shadow<.5)col+=tr*stars(normalize(v));
  O=vec4(col*uMid.z,1.);
}
