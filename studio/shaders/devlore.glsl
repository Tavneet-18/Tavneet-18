// The Discovery Engine: gimballed chrome rings around a lens, sweeping for signals
float hoop(vec3 p,float R,float w,float h){vec2 q=vec2(length(p.xy)-R,p.z);vec2 d=abs(q)-vec2(w,h)+.02;float a=atan(p.y,p.x);
  float r=length(max(d,0.))+min(max(d.x,d.y),0.)-.02;float g=abs(fract(a/TAU*12.)-.5)*TAU*R/12.;return max(r,-(max(.028-g,abs(abs(q.y)-h)-.035)));}
vec3 r1(vec3 p){p.xz=rot(.55+.12*sin(TAU*uT))*p.xz;p.yz=rot(.25)*p.yz;p.xy=rot(TAU*uT/12.*2.)*p.xy;return p;}
vec3 r2(vec3 p){p.xz=rot(.55)*p.xz;p.yz=rot(.25+PI*uT)*p.yz;return p;}
vec3 r3(vec3 p){p.xz=rot(.55+TAU*uT+.9)*p.xz;p.yz=rot(.5)*p.yz;p.xy=rot(-TAU*uT/12.*3.)*p.xy;return p;}
vec2 scene(vec3 p){p-=uObj;float b=length(p)-2.35;if(b>.25)return vec2(b,2.);
  vec2 h=vec2(hoop(r1(p),2.08,.07,.20),2.);h=wedge(h,vec2(hoop(r2(p),1.70,.06,.13),2.));h=wedge(h,vec2(hoop(r3(p),1.36,.05,.17),2.));
  vec3 q=p;q.xz=rot(.55)*q.xz;q.yz=rot(.12)*q.yz;
  float L=max(length(q-vec3(0,0,.95))-1.45,length(q+vec3(0,0,.95))-1.45);h=wedge(h,vec2(L,1.));         // the lens
  vec3 k=q;k.xy=rot(TAU*uT/12.)*k.xy;h=wedge(h,vec2(hoop(k,1.09,.055,.10),3.));
  return h;}
void surf(vec3 p,vec3 n,vec3 v,float m,inout vec3 b,inout vec3 e,inout float s){p-=uObj;
  vec3 a=r1(p),c=r2(p),d=r3(p);float R=length(p);vec3 q=R>1.89?a:R>1.54?c:d;float an=atan(q.y,q.x)/TAU,lr=length(q.xy);
  float tick=smoothstep(.10,.06,abs(fract(an*120.)-.5))*step(.35,abs(fract(an*24.)-.5)+.12);
  if(m==2.){s=.6;b=vec3(.02);bool face=abs(q.z)>.09;if(face)e=ORANGE*tick*1.6*step(R,1.9)+WARM*tick*.55*step(1.9,R);
    if(R>1.89&&!face&&lr<2.08)e+=ORANGE*2.4*smoothstep(.06,.02,abs(q.z));}
  else {b=vec3(.05);s=.2;e=ORANGE*1.2*step(.5,fract(an*48.));}}
vec3 glow(vec3 ro,vec3 rd,float tmax,inout vec3 thr){vec3 c=vec3(0),o=ro-uObj;
  float k=dotp(ro,rd,uObj,tmax);c+=HOT*.028/(k*k+.012)*.55*smoothstep(3.4,.5,k)+ORANGE*.03/(k*k+.09)*smoothstep(3.4,.5,k);                       // the light at the focus
  float t=-(o.y*.94+o.z*.34)/(rd.y*.94+rd.z*.34);                                                       // the sweep, a sheet of light
  if(t>0.&&t<tmax){vec3 q=o+rd*t;float r=length(q),a=atan(q.x,q.z)/TAU,f=fract(a-uT);
    c+=ORANGE*pow(f,16.)*.75*smoothstep(5.6,1.,r)*smoothstep(.5,1.,r)+ORANGE*.05*smoothstep(.03,.0,abs(fract(r*.9)-.5))*smoothstep(6.,2.,r);}
  for(int i=0;i<18;i++){float I=float(i),a=h11(I+2.),r=2.7+2.9*h11(I*3.+1.);vec3 q=vec3(sin(a*TAU)*r,0,cos(a*TAU)*r*.9);q.y=-q.z*.36+.25*(h11(I+77.)-.5);
    float ph=fract(uT-a),on=exp(-ph*4.2)*smoothstep(0.,.02,ph);float d=dotp(ro,rd,uObj+q,tmax);vec3 K=mix(ORANGE,CYAN,step(.72,h11(I*7.)));
    c+=K*on*(.0045/(d*d+.0012));float rr=abs(d-.10-.35*ph);c+=K*on*smoothstep(.016,.0,rr)*1.1;}
  return c;}
