// Coordinate convention: positive Y is down. Screen-space distances are in frame heights.
uniform float T;
uniform vec2 resolution;
uniform sampler2D sky;
const float PI=3.14159265359;
const float TAU=6.28318530718;
const float A=16./9.;
const vec2 aspect=vec2(A,1.);
const vec3 lavender=vec3(.575,.415,1.);
const vec3 peach=vec3(1.,.49,.225);
const vec3 gold=vec3(1.,.67,.305);
const vec3 pearl=vec3(1.,.85,.74);
const vec3 cyan=vec3(.26,.7,1.);
const vec3 rose=vec3(1.,.33,.51);
float sat(float x){return clamp(x,0.,1.);}
float smooth01(float x){return x*x*(3.-2.*x);}
float S(float a,float b,float x){return smooth01(sat((x-a)/(b-a)));}
float sq(float x){return x*x;}
vec3 radiance(vec3 x){return x*x;}
vec2 rot(vec2 p,float a){float s=sin(a),c=cos(a);return vec2(c*p.x-s*p.y,s*p.x+c*p.y);}
float h1(float x){vec3 p=fract(vec3(x)*vec3(.1031,.103,.0973));p+=dot(p,p.zyx+33.33);return fract((p.x+p.y)*p.z);}
float h2(vec2 x){vec3 p=fract(vec3(x.xyx)*vec3(.1031,.103,.0973));p+=dot(p,p.zyx+33.33);return fract((p.x+p.y)*p.z);}
vec3 h3(float x){vec3 p=fract(vec3(x)*vec3(.1031,.103,.0973));p+=dot(p,p.yxz+33.33);return fract((p.xxy+p.yzz)*p.zyx);}
vec3 h3(vec2 x){vec3 p=fract(vec3(x.xyx)*vec3(.1031,.103,.0973));p+=dot(p,p.yxz+33.33);return fract((p.xxy+p.yzz)*p.zyx);}
float nv(vec2 p){
    vec2 q=floor(p);vec2 f=fract(p);f=f*f*(3.-2.*f);
    return mix(mix(h2(q),h2(q+vec2(1.,0.)),f.x),mix(h2(q+vec2(0.,1.)),h2(q+vec2(1.)),f.x),f.y);
}
float g(float x,float w){return exp2(-1.442695*sq(x/w));}
float gc(vec2 x,float w){return exp2((-1.442695/(w*w))*dot(x,x));}
float spikes(vec2 p,float v){
    vec2 q=abs(p);float d=min(q.x,q.y);float L=max(q.x,q.y);
    float w=v/(1.+16.*L),px=clamp(.68/resolution.y,.00007,.004);
    float aa=max(v*.39,px);
    return 1.9*g(d,max(aa,w))*min(1.,w/aa)*exp(-4.35*L)+.86*g(d,v*3.)*exp(-14.*L);
}
vec3 star4(vec2 q,float radius,float twinkle){
    vec2 p=q/max(.00001,radius);
    vec2 r=rot(p,twinkle); r.y*=.81;
    float d=length(p), dh=pow(abs(r.x),.48)+pow(abs(r.y),.48);
    vec3 c=vec3(0.);
    c+=gold*(.052*g(d,1.12)+.39*g(d,.33)+.25*g(d,.14));
    c+=peach*.019*g(d,1.92);
    c+=gold*(spikes(r,.007)*.72+spikes(rot(r,PI*.25),.006)*.135);
    c+=pearl*(S(.54,.27,dh)*4.5+2.25*gc(p,.046));
    return c;
}
vec3 stars(vec2 p,float density,float power,float key){
    vec2 pp=p*density+key;
    vec2 id=floor(pp);
    vec3 seed=h3(id);
    vec2 dp=(fract(pp)-.5-(seed.xy-.5)*.68)/density;
    float size=.00024+.00065*pow(seed.z,7.);
    float pulse=.46+.54*sq(sin(T*(1.25+seed.y*3.5)+33.*seed.z));
    vec3 tint=mix(vec3(.46,.63,1.),vec3(1.,.72,.57),seed.y);
    float falloff=max(0.,1.-.28*abs(length(p)));
    return tint*power*falloff*pow(seed.z,5.)*pulse*(gc(dp,size)+.10*gc(dp,size*4.)+(.15*S(.965,1.,seed.z))*spikes(dp/.009,.013));
}
vec3 lens(vec2 p, vec2 light, float size){
    vec2 q=(p-light)/size;float ax=abs(q.x);
    vec3 color=peach*.32*exp(-5.9*ax)*g(q.y,.003);
    color+=vec3(.5,.21,1.)*.085*exp(-3.7*ax)*g(q.y,.011);
    color+=gold*.1*exp(-10.*ax)*g(q.y,.022);
    color+=rose*.015*gc(q,.27);
    // Purkinje ghosts echo the light along the optical axis.
    vec2 v=light-vec2(0.,.5);
    float d=length(v);
    vec2 e=(p-vec2(0.,.5))+v*.74;
    color+=S(.04,.22,d)*(.016*cyan*gc(e,.028)+.008*lavender*gc(e-v*.13,.037)+
          .014*rose*gc(e+v*.62,.017)+.01*peach*g(length(e+v*.8)-.07,.006));
    return color;
}
vec3 veil(vec2 p){
    vec2 q=p-vec2(0.,.366);
    vec3 c=vec3(.148,.113,.269)+pearl*gc(q,.481)*1.54;
    c+=.09*peach*g(q.y,.037)*g(q.x,.874);
    c+=.061*lavender*gc(q,.78);
    c+=.07*gold*g(q.x,.088);
    return c;
}
