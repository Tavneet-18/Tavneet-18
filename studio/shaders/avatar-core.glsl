// Avatar: one processor held in a turning field
vec3 w1(vec3 p){p.yz=rot(.62)*p.yz;p.xz=rot(PI*.25)*p.xz;return p;}
vec3 rg(vec3 p,float s){p.xy=rot(s*.62)*p.xy;p.yz=rot(1.18)*p.yz;return p;}
float hoop(vec3 p,float R){vec2 d=abs(vec2(length(p.xy)-R,p.z))-vec2(.085,.15)+.04;return length(max(d,0.))+min(max(d.x,d.y),0.)-.04;}
vec2 scene(vec3 p){vec3 q=w1(p);vec2 h=vec2(box(q,vec3(1.0,.34,1.0),.10),3.);h=wedge(h,vec2(box(q-vec3(0,.36,0),vec3(.62,.14,.62),.06),4.));
  h=wedge(h,vec2(hoop(rg(p,1.),2.35),2.));return wedge(h,vec2(hoop(rg(p,-1.),2.35),2.));}
void surf(vec3 p,vec3 n,vec3 v,float m,inout vec3 b,inout vec3 e,inout float s){if(m==2.){s=.55;b=vec3(.03);e=(p.x<0.?BLUE:ORANGE)*.9;return;}
  vec3 q=w1(p),k=n;k.yz=rot(.62)*k.yz;k.xz=rot(PI*.25)*k.xz;b=vec3(.03,.035,.05);s=.12;
  if(m==4.)e=k.y>.6?mix(ORANGE,HOT,.55)*3.4:ORANGE*1.6;
  else if(k.y>.6){vec2 u=abs(q.xz);float r=max(u.x,u.y),c=min(u.x,u.y);e=ORANGE*2.6*smoothstep(.03,.015,abs(fract(c*4.4+.5)-.5)/4.4)*step(.66,r)*step(r,.93)*step(c,.62);}
  else e=(k.x>.5?ORANGE:BLUE)*1.7*step(.42,fract((abs(k.x)>.5?q.z:q.x)*3.2+.21))*smoothstep(.2,.17,abs(q.y+.05));}
vec3 glow(vec3 ro,vec3 rd,float tmax,inout vec3 thr){float k=dotp(ro,rd,vec3(0,.35,0),tmax);return ORANGE*.05/(k*k+.12);}
