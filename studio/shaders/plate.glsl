// Drawn scenes pass through here so they share the stars, bloom and tone of the traced ones.
void main(){vec2 uv=(gl_FragCoord.xy+uJit)/uRes;vec3 b=pow(texture(uBack,uv).rgb,vec3(2.2))*3.0;vec2 g=uv*vec2(uRes.x/uRes.y,1.)*22.,i=floor(g),f=fract(g)-.5;float h=h21(i+31.);
  if(h>.93){vec2 o=vec2(h21(i+7.),h21(i+13.))*.7-.35;b+=mix(WARM,CYAN,h21(i+3.))*exp(-dot(f-o,f-o)*900.)*(.25+1.2*h21(i+21.))*(.6+.4*sin(TAU*(uT+h21(i))));}O=vec4(b,1);}
