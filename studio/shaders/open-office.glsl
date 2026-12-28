// The Multi-Agent Core: one signal in, six agents out, results back
const vec3 VIOLET=vec3(.24,.06,1.);
vec3 world(vec3 p){p-=uObj;p.yz=rot(.62)*p.yz;p.xz=rot(.42+.07*sin(TAU*uT))*p.xz;return p;}
vec3 wdir(vec3 d){d.yz=rot(.62)*d.yz;d.xz=rot(.42+.07*sin(TAU*uT))*d.xz;return d;}
vec3 spot(int i){float a=(float(i)+.5)*TAU/6.;return vec3(cos(a)*2.75,.10+.14*sin(TAU*uT+float(i)*1.05),sin(a)*2.05);}
float arrive(int i){return .20+.055*float(i);}                                       // when agent i receives its work
float busy(int i){float a=arrive(i);return smoothstep(a,a+.05,uT)*smoothstep(.90,.72+.02*float(i),uT);}
vec2 scene(vec3 w){vec3 p=world(w);float R=length(p);if(R>4.1)return vec2(R-3.95,3.);
  float gap=.20+.05*sin(TAU*uT);vec2 h=vec2(box(p+vec3(0,.62+gap,0),vec3(1.05,.05,1.05),.03),3.);
  h=wedge(h,vec2(box(p+vec3(0,.36,0),vec3(.86,.07,.86),.03),2.));h=wedge(h,vec2(box(p-vec3(0,.02,0),vec3(.70,.10,.70),.03),3.));
  h=wedge(h,vec2(box(p-vec3(0,.48+gap,0),vec3(.62,.15,.62),.05),1.));
  for(int i=0;i<4;i++){float a=float(i)*PI*.5+PI*.25;h=wedge(h,vec2(max(length(p.xz-vec2(cos(a),sin(a))*1.18)-.035,abs(p.y+.1)-.95),2.));}
  for(int i=0;i<6;i++){vec3 q=p-spot(i);float a=(float(i)+.5)*TAU/6.;q.xz=rot(a)*q.xz;
    h=wedge(h,vec2(box(q,vec3(.46,.06,.46),.025),3.));h=wedge(h,vec2(box(q+vec3(0,.13,0),vec3(.52,.022,.52),.01),2.));h=wedge(h,vec2(box(q-vec3(0,.25,0),vec3(.30,.08,.30),.04),1.));}
  return h;}
void surf(vec3 w,vec3 n,vec3 v,float m,inout vec3 b,inout vec3 e,inout float s){vec3 p=world(w),nn=wdir(n);b=vec3(.022,.024,.034);s=.10;if(m!=3.)return;
  int id=-1;for(int i=0;i<6;i++)if(length(p.xz-spot(i).xz)<.8)id=i;
  if(id<0){float on=smoothstep(.06,.16,uT)*smoothstep(1.,.93,uT)*.75+.45;if(nn.y>.6){bool top=p.y>-.3;vec2 u=p.xz/(top?.70:1.05)*.5+.5;vec4 T=face(top?3:6,u);
      e=(top?ORANGE*T.r*5.*on+HOT*T.b*4.*on:VIOLET*T.r*1.3+CYAN*T.b)+SILVER*T.g*.10;}else e=ORANGE*.7*on*step(.5,fract((p.x+p.z)*9.));}
  else{vec3 q=p-spot(id);float a=(float(id)+.5)*TAU/6.;q.xz=rot(a)*q.xz;vec3 K=id%2==0?CYAN:VIOLET*1.5;float on=.16+1.25*busy(id);
    if(nn.y>.6){vec4 T=face(id+4,q.xz/.46*.5+.5);e=K*T.r*3.6*on+mix(K,WARM,.5)*T.b*3.*on+SILVER*T.g*.08;}else e=K*.9*on*step(.5,fract((q.x+q.z)*11.));}}
vec3 glow(vec3 ro,vec3 rd,float tmax,inout vec3 thr){vec3 c=vec3(0),o=world(ro),d=wdir(rd);float s,k;
  k=dotp(o,d,vec3(0,.20,0),tmax);float on=smoothstep(.10,.18,uT)*smoothstep(1.,.92,uT);c+=ORANGE*(.02+.05*on)/(k*k+.05)*smoothstep(3.2,.4,k);
  float in_=uT/.13;if(in_<1.){k=dotp(o,d,vec3(0,3.4*(1.-in_*in_)+.6,0),tmax);float fd=smoothstep(0.,.3,in_)*smoothstep(1.,.75,in_);c+=HOT*.030/(k*k+.0015)*fd;k=seg(o,d,vec3(0,.6,0),vec3(0,4.,0),tmax,s);c+=ORANGE*.0035/(k*k+.0008)*fd;}
  for(int i=0;i<6;i++){vec3 K=i%2==0?CYAN:VIOLET*1.5,B=spot(i),A=vec3(normalize(B.xz)*.72,.02).xzy,mid=mix(A,B,.5)+vec3(0,.55,0);vec3 P=A;
    float go=(uT-.13)/(arrive(i)-.13),bk=(uT-.72-.02*float(i))/.13;
    for(int j=1;j<=7;j++){float u=float(j)/7.;vec3 Q=mix(mix(A,mid,u),mix(mid,B,u),u);k=seg(o,d,P,Q,tmax,s);float x=(float(j)-1.+s)/7.;
      float pw=.0009+.004*busy(i)*0.+0.0045*exp(-pow((x-go)*9.,2.))+0.0045*exp(-pow((1.-x-bk)*9.,2.));c+=mix(K,HOT,clamp(pw*60.,0.,.35))*pw/(k*k+.0007)*.62;P=Q;}
    int n=(i+1)%6;float tk=.44+.035*float(i),u=(uT-tk)/.12;k=seg(o,d,B+vec3(0,.05,0),spot(n)+vec3(0,.05,0),tmax,s);                 // agents talk to each other
    c+=K*(.00022+.0030*exp(-pow((s-u)*7.,2.)))/(k*k+.0006)*.7;}
  return c;}
