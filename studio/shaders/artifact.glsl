// Shared tracer for the machined objects: glass, chrome and lit silicon in one studio.
// Each object file supplies map(), surf() and glow().
uniform vec3 uObj; uniform float uFoc, uSpec; uniform vec3 uWave;
int M; // material of the last map() call: 1 glass  2 chrome  3 dark body  4 light
vec2 wedge(vec2 a,vec2 b){return a.x<b.x?a:b;}
vec2 scene(vec3 p);
void surf(vec3 p,vec3 n,vec3 v,float m,inout vec3 base,inout vec3 emit,inout float spec);
vec3 glow(vec3 ro,vec3 rd,float tmax,inout vec3 thr);
float map(vec3 p){vec2 h=scene(p);M=int(h.y);return h.x;}
vec3 nrm(vec3 p){vec2 e=vec2(.0012,-.0012);return normalize(e.xyy*map(p+e.xyy)+e.yyx*map(p+e.yyx)+e.yxy*map(p+e.yxy)+e.xxx*map(p+e.xxx));}
vec3 starfield(vec2 uv){vec2 g=uv*vec2(uRes.x/uRes.y,1.)*26.,i=floor(g),f=fract(g)-.5;float h=h21(i+31.);if(h<.93)return vec3(0);
  vec2 o=vec2(h21(i+7.),h21(i+13.))*.7-.35;float tw=.6+.4*sin(TAU*(uT+h21(i)));return mix(WARM,CYAN,h21(i+3.))*exp(-dot(f-o,f-o)*900.)*(.25+1.3*h21(i+21.))*tw;}
const float CAMZ=9., BACK=-3.2;
vec3 backdrop(vec3 ro,vec3 rd){                       // the light stream hangs on a plane behind the object, so glass bends it
  if(rd.z>-.02)return studio(rd)*.5; vec3 q=ro+rd*((BACK-ro.z)/rd.z); vec2 s=q.xy*uFoc/(CAMZ-BACK);
  vec2 uv=s*vec2(uRes.y/uRes.x,1.)+.5; if(uv.x<0.||uv.x>1.||uv.y<0.||uv.y>1.)return vec3(0);
  vec3 b=texture(uBack,uv).rgb; return pow(b,vec3(2.2))*4.5+starfield(uv);}
float seg(vec3 ro,vec3 rd,vec3 a,vec3 b,float tmax,out float s){  // closest approach of a ray and a segment
  vec3 u=b-a,w=ro-a;float A=dot(u,u),B=dot(u,rd),D=dot(u,w),E=dot(rd,w),den=A-B*B;
  s=clamp(den>1e-5?(D-B*E)/den:0.,0.,1.);float t=clamp(s*B-E,0.,tmax);vec3 q=ro+rd*t-(a+u*s);return length(q);}
float dotp(vec3 ro,vec3 rd,vec3 c,float tmax){float t=clamp(dot(c-ro,rd),0.,tmax);return length(ro+rd*t-c);}
void main(){
  vec2 uv=(gl_FragCoord.xy+uJit-.5*uRes)/uRes.y; vec3 ro=vec3(0,0,CAMZ),rd=normalize(vec3(uv,-uFoc)),col=vec3(0),thr=vec3(1);
  bool refl=false; float side=1.;
  for(int b=0;b<11;b++){
    float t=0.; bool hit=false; int m=0;
    for(int i=0;i<200;i++){float d=map(ro+rd*t)*side;m=M;if(d<.0008){hit=true;break;}t+=max(d*.85,.0009);if(t>22.)break;}
    col+=thr*glow(ro,rd,hit?t:40.,thr);
    if(!hit){col+=thr*(refl?studio(rd):backdrop(ro,rd));break;}
    vec3 p=ro+rd*t,n=nrm(p)*side; if(dot(n,rd)>0.)n=normalize(n-rd*dot(n,rd)*1.02);
    if(m==1){
      if(side<0.)thr*=exp(-t*vec3(.10,.07,.035));
      float ior=1.42+.05*(uSpec-.5),eta=side>0.?1./ior:ior; float c=1.-abs(dot(n,rd)); float F=.04+.96*pow(c,5.);
      vec3 rr=refract(rd,n,eta);
      if(dot(rr,rr)<.1){rd=reflect(rd,n);ro=p+n*.004;}
      else{ if(side>0.)col+=thr*studio(reflect(rd,n))*F*1.35; thr*=1.-F; rd=rr; ro=p-n*.004; side=-side; }
      continue;}
    vec3 base=vec3(.03),emit=vec3(0);float spec=.06; surf(p,n,rd,float(m),base,emit,spec);
    float F=spec+(1.-spec)*pow(1.-max(dot(n,-rd),0.),5.);
    vec3 dif=max(dot(n,normalize(vec3(-.8,.35,.5))),0.)*BLUE*2.6+max(dot(n,normalize(vec3(.8,-.1,.4))),0.)*ORANGE*2.6+max(dot(n,normalize(vec3(0,1,.35))),0.)*WARM*1.5;
    col+=thr*(emit+base*dif);
    if(m==2&&b<6){thr*=mix(vec3(.62,.66,.74),vec3(1),F);rd=reflect(rd,n);ro=p+n*.004;refl=true;continue;}
    col+=thr*studio(reflect(rd,n))*F; break;
  }
  O=vec4(min(col,vec3(30.))*uWave,1.);
}
