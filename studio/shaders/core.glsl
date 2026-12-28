// The Computational Core: six exploded layers, one per part of the stack
vec3 world(vec3 p){p-=uObj;p.yz=rot(.56)*p.yz;p.xz=rot(PI*.25)*p.xz;return p;}
vec3 wdir(vec3 d){d.yz=rot(.56)*d.yz;d.xz=rot(PI*.25)*d.xz;return d;}
float ly(int i){return 2.45-float(i)*.98;}
float lit(int i){float u=fract(uT-float(i)/6.);return max(exp(-u*5.5),exp(-(1.-u)*22.));}
vec2 scene(vec3 w){vec3 p=world(w);vec2 h=vec2(9.,3.);for(int i=0;i<6;i++){vec3 q=p-vec3(0,ly(i),0);float s=1.28;
    h=wedge(h,vec2(box(q,vec3(s,.05,s),.035),3.));
    if(i%2==0)h=wedge(h,vec2(box(q-vec3(0,.10,0),vec3(.52,.05,.52),.03),3.));
    else{vec3 k=q;k.xz=abs(k.xz)-.55;h=wedge(h,vec2(box(k-vec3(0,.09,0),vec3(.30,.045,.30),.02),3.));}
    vec3 e=q;e.xz=abs(e.xz)-1.16;h=wedge(h,vec2(max(length(e.xz)-.05,abs(e.y)-.09),2.));}
  return h;}
vec3 tint(int i){return i==0?CYAN:i==1?BLUE*1.3:i==2?mix(BLUE,vec3(.4,.1,1.),.5)*1.3:i==3?ORANGE:i==4?CRIM*1.4:GOLD*1.1;}
void surf(vec3 w,vec3 n,vec3 v,float m,inout vec3 b,inout vec3 e,inout float s){vec3 p=world(w),nn=wdir(n);b=vec3(.020,.023,.033);s=.09;if(m!=3.)return;
  int id=int(clamp(floor((2.45+.49-p.y)/.98),0.,5.));vec3 K=tint(id);float on=.22+1.5*lit(id);
  if(nn.y>.6){vec4 T=face(id*2%12+(id/3),p.xz/1.28*.5+.5);float r=length(p.xz);float wave=.5+.5*exp(-pow((r-2.2*fract(uT-float(id)/6.))*3.,2.));
    e=K*T.r*4.6*on*wave+mix(K,WARM,.6)*T.b*3.*on+SILVER*T.g*.12;}
  else e=K*on*1.1*step(.45,fract((p.x-p.z)*7.));}
vec3 glow(vec3 ro,vec3 rd,float tmax,inout vec3 thr){vec3 c=vec3(0),o=world(ro),d=wdir(rd);float s,k;
  for(int j=0;j<4;j++){vec2 q=vec2(j%2==0?-1.:1.,j<2?-1.:1.)*.86;k=seg(o,d,vec3(q.x,3.1,q.y),vec3(q.x,-3.0,q.y),tmax,s);
    float u=fract(s-uT-float(j)*.25*0.);float pw=.00045+.006*exp(-pow((s*6.1/5.88-.10-uT)*14.,2.))+.006*exp(-pow((s*6.1/5.88-.10-uT+1.)*14.,2.));c+=mix(BLUE,HOT,clamp(pw*170.,0.,1.))*pw/(k*k+.0008)*.6;}
  return c;}
