// The Protection Field: Earth from real elevation and city-light data, inside a segmented shield
vec3 globe(vec3 p){p.yz=rot(.24)*p.yz;p.xz=rot(1.40+.26*sin(TAU*uT))*p.xz;return p;}
float ringd(vec3 p,float R,float n,float ph,out float mod_){vec2 q=vec2(length(p.xz)-R,p.y);float a=atan(p.z,p.x)/TAU*n+ph,f=abs(fract(a)-.5);
  vec2 d=abs(q)-vec2(.022,.05);float band=length(max(d,0.))+min(max(d.x,d.y),0.)-.012;
  vec3 m=vec3(q.x,q.y,(.5-f)*TAU*R/n);mod_=box(m,vec3(.085,.15,.24),.035);return min(band,mod_);}
vec3 a1(vec3 p){p.xy=rot(.42)*p.xy;p.yz=rot(.30)*p.yz;return p;}
vec3 a2(vec3 p){p.xy=rot(-.95)*p.xy;p.yz=rot(-.35)*p.yz;return p;}
vec2 scene(vec3 p){p-=uObj;float r=length(p);if(r>2.75)return vec2(r-2.6,2.);float m;
  vec2 h=vec2(r-1.62,3.);float d=ringd(a1(p),2.12,6.,uT,m);h=wedge(h,vec2(d,2.));d=ringd(a2(p),2.38,4.,-uT,m);return wedge(h,vec2(d,2.));}
vec2 ll(vec3 q){return vec2(.5+atan(q.x,q.z)/TAU,.5+asin(clamp(q.y/length(q),-1.,1.))/PI);}
void surf(vec3 p,vec3 n,vec3 v,float m,inout vec3 b,inout vec3 e,inout float s){p-=uObj;
  if(m==3.){vec3 q=globe(p);vec3 T=textureLod(uAux,ll(q),0.).rgb;float land=smoothstep(.4,.6,T.b),h=T.r;
    vec2 g=ll(q);float eps=.0009;float hx=textureLod(uAux,g+vec2(eps,0),0.).r,c0=h*22.,w=max(abs(hx-h)*22.,.06);
    float con=land*smoothstep(w*1.4+.05,.0,abs(fract(c0)-.5))*smoothstep(.02,.06,h);
    float fr=pow(1.-max(dot(n,-v),0.),2.6);b=mix(vec3(.004,.010,.030),vec3(.075,.11,.19)*(1.+2.*h),land);s=mix(.10,.03,land);
    e=mix(BLUE,CYAN,h)*con*.50+land*vec3(.010,.050,.150)*(1.+3.*h)+(HOT*.9+ORANGE*.5)*pow(T.g,1.2)*7.+BLUE*fr*1.8;
    float edge=abs(T.b-.5);e+=CYAN*.55*smoothstep(.42,.0,edge);
    vec2 pl=vec2(85.1,25.6);vec3 P=vec3(sin(radians(pl.x))*cos(radians(pl.y)),sin(radians(pl.y)),cos(radians(pl.x))*cos(radians(pl.y)));
    float dd=acos(clamp(dot(normalize(q),P),-1.,1.));for(int i=0;i<2;i++){float u=fract(uT*2.+float(i)*.5);e+=CRIM*7.*smoothstep(.014,.0,abs(dd-u*.42))*(1.-u);}e+=(CRIM*6.+HOT)*smoothstep(.028,.012,dd);
  }else{s=.5;b=vec3(.02);float m1,m2;ringd(a1(p),2.12,6.,uT,m1);ringd(a2(p),2.38,4.,-uT,m2);
    vec3 q=m1<m2?a1(p):a2(p);if(min(m1,m2)<.01){e=(m1<m2?CRIM*4.+ORANGE*1.5:BLUE*3.)*smoothstep(.035,.015,abs(q.y));s=.35;}}}
vec3 glow(vec3 ro,vec3 rd,float tmax,inout vec3 thr){vec3 c=vec3(0),o=ro-uObj;float B=dot(o,rd),C=dot(o,o)-1.86*1.86,D=B*B-C;    // the shield itself
  if(D>0.){float s=sqrt(D);for(int i=0;i<2;i++){float t=-B+(i==0?-s:s);if(t<0.||t>tmax)continue;vec3 q=(o+rd*t)/1.86;float f=pow(1.-abs(dot(q,rd)),2.2);
    q.xz=rot(TAU*uT/12.)*q.xz;vec2 u=vec2(atan(q.x,q.z)/TAU*48.,q.y*13.);u.x+=mod(floor(u.y),2.)*.5;vec2 g=abs(fract(u)-.5);float cell=smoothstep(.43,.49,max(g.x,g.y));
    float id=h21(vec2(mod(floor(u.x),4.),floor(u.y))),pu=pow(.5+.5*sin(TAU*(uT*2.+q.y*.7+id*.25)),10.);
    c+=mix(BLUE,CRIM,smoothstep(.2,-.5,q.y))*f*(.55+1.5*cell)+CYAN*cell*pu*.20;}}
  return c;}
