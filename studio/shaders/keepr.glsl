// The Archive Prism: a hexagonal crystal that files pages of light
float crystal(vec3 p){p.xy=rot(.30)*p.xy;p.yz=rot(-.22)*p.yz;p.xz=rot(uT*TAU/6.)*p.xz;float d=-1e9;
  for(int i=0;i<3;i++){float a=(float(i)+.5)*PI/3.;vec3 n=vec3(cos(a),0,sin(a));d=max(d,abs(dot(p,n))-1.12);
    vec3 k=normalize(vec3(n.x*.92,.62,n.z*.92));vec3 q=vec3(p.x,abs(p.y),p.z);d=max(d,abs(dot(q.xz,k.xz))+q.y*k.y-1.62);}
  return max(d,abs(p.y)-2.02);}
vec2 scene(vec3 p){return vec2(crystal(p-uObj),1.);}
void surf(vec3 p,vec3 n,vec3 v,float m,inout vec3 b,inout vec3 e,inout float s){}
vec4 sheet(vec3 ro,vec3 rd,vec3 c,float yaw,float pitch,vec2 sz,int id,float tmax){
  mat2 a=rot(yaw),b=rot(pitch); vec3 o=ro-c,d=rd;o.xz=a*o.xz;d.xz=a*d.xz;o.yz=b*o.yz;d.yz=b*d.yz;
  float t=-o.z/d.z;if(t<0.||t>tmax)return vec4(0);vec2 q=(o.xy+d.xy*t)/sz;if(max(abs(q.x),abs(q.y))>1.)return vec4(0);
  vec3 T=textureLod(uAux,vec2((q.x*.5+.5+float(id))/4.,q.y*.5+.5),0.).rgb;return vec4(T,1.);}
vec3 page(vec4 T,float hot){return T.w*(CYAN*T.r*2.1+BLUE*T.g*1.5+ORANGE*T.b*4.+mix(BLUE,CYAN,.35)*.10+HOT*hot*T.r);}
vec3 glow(vec3 ro,vec3 rd,float tmax,inout vec3 thr){vec3 c=vec3(0);
  for(int i=0;i<9;i++){float f=float(i)-4.,ph=fract(uT-float(i)*.111),up=pow(max(sin(ph*PI*3.),0.)*step(ph,.3333),1.4);
    vec4 T=sheet(ro,rd,uObj+vec3(f*.205+.03,-.12+up*.52-abs(f)*.03,-f*.10),1.02-f*.045,.0,vec2(.50,.72),i%4,tmax);
    c+=page(T,up*1.2);thr*=1.-T.w*.16;}
  for(int i=0;i<5;i++){float u=fract(uT+float(i)*.2),e=u*u*(3.-2.*u);                      // links arriving to be filed
    vec3 a=uObj+vec3(-5.4+4.7*e,1.15*sin(e*PI*1.15+float(i)*1.3)*(1.-e)-.1,1.2*(1.-e)*cos(float(i)*2.));
    vec4 T=sheet(ro,rd,a,1.0+TAU*(1.-e)*.6,.5*(1.-e)*sin(float(i)*3.),vec2(.30,.40)*(1.-.35*e),(i+1)%4,tmax);
    float k=smoothstep(0.,.12,u)*smoothstep(1.,.86,u);c+=page(T,.4)*k;}
  return c;}
