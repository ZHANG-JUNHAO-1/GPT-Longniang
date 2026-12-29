#include eyelids.glsl
#include fringe.glsl
// Light belongs to the held shot; the existing window alpha and every UI
// element are applied later. No global brightness or blur pass.
vec3 lightpoint(vec2 p,vec2 anchor,float a,float freq,float phase,float sec,float r){
    vec2 v=p-anchor-vec2(.5);
    float t=sec*freq+phase;
    float b=.65*sin(t)+.35*sin(t*1.48+.2);
    float e=.36*b+.64*pow(max(0.,b),2.);
    float tip=.17*gc(v,1.9*r)+.064*gc(v,6.5*r)+.032*gc(v,14.5*r);
    float streak=g(v.x,.80*r)*g(v.y,9.*r)+g(v.y,.78*r)*g(v.x,7.*r);
    return mix(vec3(.61,.83,1.),vec3(1.,.765,.587),a)*e*(tip+.24*streak);
}
vec3 starlit(vec2 p,vec3 c,float t){
    vec3 stars=vec3(0.);
    if(p.x>393. && p.x<982. && p.y<811.){
        stars+=lightpoint(p,vec2(485,74),.0,2.73,1.5,t,.76);
        stars+=lightpoint(p,vec2(880,88),.21,3.15,.31,t,1.08);
        stars+=lightpoint(p,vec2(720,139),.9,2.27,-1.81,t,.92);
        stars+=lightpoint(p,vec2(550,191),.95,2.45,2.2,t,1.14);
        stars+=lightpoint(p,vec2(651,191),1.,2.89,.36,t,1.33);
        stars+=lightpoint(p,vec2(855,241),.04,2.93,-2.53,t,1.05);
        stars+=lightpoint(p,vec2(623,247),.41,3.18,.64,t,.77);
        stars+=lightpoint(p,vec2(710,296),.09,2.51,.17,t,.87);
        stars+=lightpoint(p,vec2(479,365),.23,3.42,-.51,t,1.);
        stars+=lightpoint(p,vec2(720,485),.0,2.39,1.9,t,1.13);
        stars+=lightpoint(p,vec2(704,537),.8,2.49,1.67,t,.70);
        stars+=lightpoint(p,vec2(643,655),.6,3.47,-2.45,t,.83);
        stars+=lightpoint(p,vec2(677,727),.32,2.93,-3.05,t,1.35);
        stars+=lightpoint(p,vec2(717,745),.19,3.08,.56,t,.86);
    }else if(p.x>1880. && p.x<2325. && p.y<193.){
        stars+=lightpoint(p,vec2(2120,62),.26,2.67,-1.19,t,.9);
        stars+=lightpoint(p,vec2(1933,109),.55,3.46,.5,t,.88);
        stars+=lightpoint(p,vec2(2045,130),.10,2.03,-1.77,t,1.09);
        stars+=lightpoint(p,vec2(2245,87),.17,3.06,3.66,t,.79);
    }
    c+=stars*S(.016,.783,t);
    vec2 s=p-vec2(676.,924.);
    if(dot(s,s)<104976.){
        float r=length(s);
        float a=sin(t*2.55-2.465);
        float energy=(.83*a+.17*sin(t*5.1+.85))*S(.45,1.25,t);
        float scatter=g(r,102.)*(1.-g(r,23.));
        float axial=g(s.x,1.83)*g(s.y,89.)+g(s.y,1.74)*g(s.x,81.);
        float strength=1.-S(.93,1.,min(c.r,min(c.g,c.b)));
        c+=vec3(1.,.764,.424)*energy*strength*(.097*scatter+.10*axial);
        c+=vec3(1.,.68,.37)*g(r-33.,18.)*strength*energy*.035;
    }
    return c;
}
vec3 wake(vec2 p,vec3 c,float sec){
    c=locks(c,p);
    if(p.x>1738. && p.x<1984. && p.y>341. && p.y<724.)c=pendant(c,p);
    if(p.x>1230. && p.y>375. && p.x<1770. && p.y<688. && lid.x+lid.y>.0001){
        c=wink(p,c,p.x>1490.,p.x>1490.?lid.y:lid.x);
    }
    return starlit(p,c,sec);
}
