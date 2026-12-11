// Fragment shader: warp-speed starfield + ray-marched Schwarzschild black hole with an accretion disk.
// uMix blends the two (0 = warp tunnel, 1 = black hole). STEPS is set through material.defines.
export const BH_FRAG = /* glsl */ `
uniform vec2 uRes;
uniform float uT, uPhase, uWarp, uMix, uFlash, uExpo, uRoll;
uniform vec3 uRo;
uniform vec2 uShift;

float h21(vec2 p){ p=fract(p*vec2(123.34,456.21)); p+=dot(p,p+45.32); return fract(p.x*p.y); }
float h31(vec3 p){ p=fract(p*vec3(.1031,.1030,.0973)); p+=dot(p,p.yxz+33.33); return fract((p.x+p.y)*p.z); }
float vn(vec2 p){
  vec2 i=floor(p); vec2 f=fract(p); f=f*f*(3.-2.*f);
  return mix(mix(h21(i),h21(i+vec2(1.,0.)),f.x), mix(h21(i+vec2(0.,1.)),h21(i+vec2(1.,1.)),f.x), f.y);
}
vec3 starCol(float h){ return mix(vec3(.70,.81,1.), vec3(1.,.9,.74), smoothstep(.35,.95,h)); }

vec3 stars(vec3 d){
  vec3 c=vec3(0.);
  for(int i=0;i<3;i++){
    float fi=float(i);
    float sc=34.+44.*fi;
    vec3 q=d*sc; vec3 id=floor(q); vec3 f=fract(q)-.5;
    float h=h31(id+fi*19.7);
    vec3 o=(vec3(h31(id+3.1),h31(id+7.7),h31(id+11.3))-.5)*.6;
    float dd=length(f-o);
    float mag=fract(h*37.); mag=mag*mag*mag;
    float s=step(.86,h)*(.5+4.2*mag)*smoothstep(.085,0.,dd);
    c+=starCol(fract(h*91.))*s;
  }
  float band=exp(-pow((d.y*.9+d.x*.35+.12)*3.2,2.));
  float nb=vn(d.xz*3.+d.y*2.)*vn(d.zy*7.+1.7);
  c+=vec3(.10,.13,.22)*band*(.2+1.3*nb)*.45;
  return c;
}

vec3 warpc(vec2 uv){
  float r=length(uv)+.0001; float a=atan(uv.y,uv.x);
  vec3 c=vec3(0.);
  for(int i=0;i<6;i++){
    float fi=float(i);
    float K=64.+52.*fi;
    float ca=(a/6.2831853+.5)*K+fi*.37; float id=floor(ca);
    float r1=h21(vec2(id,fi*7.13+1.)); float r2=h21(vec2(id*1.31+5.,fi*3.7+2.));
    float fa=fract(ca)-.5-(r2-.5)*.6;
    float z=fract(r1+uPhase*(.35+.65*r2));
    float rs=z*z*1.3+.012;
    float len=.0035+uWarp*(.012+.95*z*z*(.35+.65*r2));
    float dr=r-rs;
    float t=clamp(dr/len,0.,1.);
    float along=step(0.,dr)*step(dr,len)*pow(t,1.2+2.4*uWarp);
    float w=abs(fa)/K*6.2831853*r;
    float th=(.0011+.0017*r2)*(1.+.5*uWarp*z);
    float ang=smoothstep(th,th*.25,w);
    float b=(.3+1.7*r2*r2)*smoothstep(0.,.1,z)*(1.-smoothstep(.9,1.,z));
    vec3 sc=mix(starCol(r1), vec3(.6,.77,1.), uWarp*.75);
    c+=sc*along*ang*b*(1.+1.4*uWarp);
  }
  c+=vec3(.5,.68,1.)*uWarp*uWarp*(.01/(r*r+.012));
  return c;
}

vec4 disk(vec3 c, vec3 v){
  float rr=length(c.xz);
  float e=smoothstep(2.6,3.4,rr)*(1.-smoothstep(6.5,11.5,rr));
  if(e<=0.) return vec4(0.);
  float w=uT*3.4/pow(rr,1.5);
  float cs=cos(w); float sn=sin(w);
  vec2 q=vec2(c.x*cs-c.z*sn, c.x*sn+c.z*cs);
  float n=vn(q*1.05)*.6+vn(q*2.9+4.)*.4;
  float ring=.66+.34*sin(rr*6.+n*6.);
  float hot=smoothstep(.55,.92,vn(q*.42+7.3));   // bright clumps that ride the flow
  float I=pow(3./rr,2.3)*e*(.24+1.2*ring*n)*(1.+1.5*hot);
  vec3 tg=normalize(vec3(-c.z,0.,c.x));
  float dop=1.+.5*dot(tg,-normalize(v));
  I*=dop*dop*dop;
  vec3 col=mix(vec3(1.,.58,.25), vec3(1.,.94,.84), smoothstep(.1,1.5,I));
  return vec4(col*I*2.4, clamp(e*(.5+.55*n),0.,.96));
}

vec3 hole(vec2 uv){
  vec3 f=normalize(-uRo);
  vec3 s=normalize(cross(f,vec3(sin(uRoll),cos(uRoll),0.)));
  vec3 u=cross(s,f);
  vec3 rd=normalize(f*1.7+s*uv.x+u*uv.y);
  vec3 p=uRo; vec3 v=rd;
  vec3 hv=cross(p,v); float h2=dot(hv,hv);
  vec3 col=vec3(0.); float tr=1.;
  for(int i=0;i<STEPS;i++){
    float r2=dot(p,p); float r=sqrt(r2);
    if(r<1.02){ tr=0.; break; }
    float dt=clamp(.065*r,.03,4.);
    vec3 np=p+v*dt;
    if(p.y*np.y<0.){
      vec3 c=mix(p,np,p.y/(p.y-np.y));
      vec4 d=disk(c,v);
      col+=tr*d.rgb; tr*=1.-d.a;
    }
    float rx=length(p.xz);
    col+=tr*vec3(1.,.68,.36)*.0035*dt*exp(-abs(p.y)*1.1)*smoothstep(14.,3.,rx)*step(2.4,rx);
    v+=-1.5*h2*p/(r2*r2*r)*dt;
    p=np;
    if(tr<.02) break;
    if(r>70.&&dot(p,v)>0.) break;
  }
  col+=tr*stars(normalize(v));
  return col;
}

void main(){
  vec2 uv=(gl_FragCoord.xy-.5*uRes)/uRes.y;
  vec3 col=vec3(0.);
  if(uMix<.999) col+=(1.-uMix)*warpc(uv);
  if(uMix>.001) col+=uMix*hole(uv-uShift);
  col+=uFlash*vec3(.8,.88,1.)*(.2+1.1*exp(-dot(uv,uv)*2.6));
  col=1.-exp(-col*uExpo);
  col=pow(col,vec3(.92));
  col*=1.-.3*dot(uv,uv);
  col+=vec3(.012,.016,.03);
  col+=(h21(gl_FragCoord.xy+fract(uT)*61.)-.5)*.02;
  gl_FragColor=vec4(col,1.);
}
`;
