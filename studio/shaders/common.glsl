#version 300 es
precision highp float; precision highp int;
out vec4 O;
uniform vec2 uRes, uJit; uniform float uT;           // uT runs 0..1 over one loop
uniform sampler2D uAtlas, uBack, uAux;               // engraved faces, light stream behind the object, extra map
const float PI=3.14159265, TAU=6.2831853;
const vec3 ORANGE=vec3(1.,.16,.018), CRIM=vec3(.80,.045,.012), BLUE=vec3(.022,.20,1.), CYAN=vec3(.10,.62,1.),
           SILVER=vec3(.58,.64,.75), WARM=vec3(.92,.87,.79), GOLD=vec3(.75,.39,.10), HOT=vec3(1.,.60,.26);
float h11(float p){p=fract(p*.1031);p*=p+33.33;p*=p+p;return fract(p);}
float h21(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
mat2 rot(float a){float c=cos(a),s=sin(a);return mat2(c,-s,s,c);}
float box(vec3 p,vec3 b,float r){vec3 q=abs(p)-b+r;return length(max(q,0.))+min(max(q.x,max(q.y,q.z)),0.)-r;}
vec4 face(int id,vec2 uv){                            // one of 16 engraved faces, uv 0..1
  uv=clamp(uv,.004,.996); vec2 c=vec2(id%4,id/4); return textureLod(uAtlas,(c+uv)/4.,0.);}
// a dark studio with a few long softboxes: this is what glass and metal reflect everywhere
vec3 studio(vec3 d){
  vec3 c=vec3(.004,.005,.010)+vec3(.010,.016,.035)*smoothstep(-.2,1.,d.y);
  float a=atan(d.x,d.z);
  c+=ORANGE*5.5*smoothstep(.17,.10,abs(a+1.75))*smoothstep(.75,.45,abs(d.y+.05));
  c+=ORANGE*2.2*smoothstep(.05,.02,abs(a+2.45))*smoothstep(.85,.6,abs(d.y));
  c+=BLUE*4.6*smoothstep(.20,.12,abs(a-1.75))*smoothstep(.8,.5,abs(d.y-.1));
  c+=CYAN*2.2*smoothstep(.05,.02,abs(a-2.4))*smoothstep(.85,.6,abs(d.y));
  c+=WARM*4.2*smoothstep(.10,.03,abs(d.z-.30))*smoothstep(.62,.40,abs(d.x))*step(0.,d.y);
  c+=CRIM*1.0*smoothstep(-.5,-1.,d.y);
  return c;}
