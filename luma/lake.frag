#version 430
#include shared.glsl
#include lake.glsl
in vec2 uv;
layout(location=0) out vec4 frag;
uniform int floatingCamera;
uniform sampler2D reflection;
#include through.glsl
float ring(float r,float val,float w,float aa){
    return g(r-val,w+aa)*w/(w+.65*aa);
}
// Liquid surface gradient. A packet of dispersive capillary waves is followed by a slower surge.
float packet(float r,float dt,float speed,float wavelength,float width){
    float b=r-max(0.,dt)*speed;
    float q=b/wavelength;
    return g(b,width)*cos(TAU*(q+.038*q*q))*S(0.,.081,dt)*exp(-1.4*dt);
}
vec2 wind(vec2 water){
    vec2 p=water;
    p.x+=sin(p.y*.92+T*.8)*.081;
    p.y+=sin(p.x*3.1+T*.94)*.021;
    float f0=nv(p*vec2(7.,51.)+vec2(.24,-1.4)*T);
    float f1=nv(p*vec2(13.,56.)+vec2(2.3,2.)*T);
    float f2=nv(p*vec2(27.,123.)+vec2(-1.8,2.7)*T);
    float f3=nv(p*vec2(69.,257.)+vec2(.55,-2.7)*T);
    return vec2(f1+f3*.34-.67, f0+.65*f1+.44*f2+.29*f3-1.19);
}
float saw(float a){return abs(fract(a+.5)-.5);}
vec3 astrolabe(vec2 z,float R,float aa){
    // Celestial cartography inscribed briefly on the surface, centred on the impact.
    float a=atan(z.y,z.x)/TAU;
    float r=length(z);
    float rw=r/R,aw=aa/R;
    float spin=a+age*.049;
    float az=saw(spin*12.);
    float b=saw((a-.016*age)*24.);
    float az6=saw(spin*6.);
    float per=.54+.46*cos(spin*TAU*6.);
    float r1=.902+.042*cos(TAU*spin*12.);
    float lines=ring(rw,1.,.0017,aw)+.36*ring(rw,1.016,.00083,aw)+.69*ring(rw,.876,.00136,aw);
    lines+=ring(rw,.57,.0013,aw)*.66+ring(rw,.587,.001,aw)*.32;
    float inner=rw-.597;
    float sp=saw((a-.016*age)*144.);
    float r2=.964-.032*S(.17,.01,b);
    lines+=S(.983+aw,.975-aw,rw)*S(r2-aw,r2+.006+aw,rw)*S(.12+aw*6.,.018,sp)*.7;
    lines+=ring(rw,r1-.09,.0016,aw)*.41;
    lines+=ring(rw,1.59*pow(az,1.6)+.36,.002,aw)*S(.893,.845,rw)*.45;
    lines+=ring(abs(rw-.88)+az*.38,.054,.0027,aw)*.85;
    lines+=S(.79,.71,rw)*S(.175,.29,rw)*g(az,.003+aw)*.45;
    float pearls=ring(rw,.88,.011,aw)*g(az,.021+aw)+ring(rw,.565,.006,aw)*g(b,.034+aw);
    float goldarc=g(az6,.05+.05*rebirth);
    vec3 color=mix(lavender,pearl,goldarc)*lines*(.52+.64*goldarc);
    return color+gold*pearls*2.7;
}
vec3 lake(vec2 p){
    float h=max(.0001,p.y-hor);
    float z=H*F/h;
    vec2 w=vec2(p.x/F*z,z-D);
    float distanceFade=S(.0,.18,h);
    float r=length(w);
    vec2 u=w/max(.0001,r);
    float a=atan(u.y,u.x);
    float aa=clamp(fwidth(r)*.54,.00037,.18);
    // A continuous footprint in world space keeps far-off wavelets from scintillating.
    float footprint=z*px/max(.002,h);
    float resolve1=S(.072,.007,footprint);
    float resolve2=S(.022,.0038,footprint);
    vec2 base=wind(w)*(.21+.79*resolve1);
    // Glints break up toward the camera.
    float bx=mix(.48,nv(w*vec2(23.,110.)+T*vec2(.23,-1.39)),resolve1);
    float by=mix(.51,nv(w*vec2(44.,216.)-T*vec2(1.2,.08)),resolve2);
    float r2=r+.0016*sin(a*7.+r*3.)+.0012*sin(a*13.-r)+.0015*base.x;
    float wav=packet(r2,age,1.2,.064,.128)*.162
             +packet(r2,age-.105,.861,.080,.12)*.132
             +packet(r2,age-.245,.59,.071,.097)*.096;
    vec2 grad=base*vec2(.022,.054)+wav*u;
    grad*=mix(.33,1.,distanceFade);
    vec3 rd=normalize(vec3(p.x,h,F));
    vec3 reflected=reflect(rd,normalize(vec3(grad.x,1.,grad.y)));
    vec2 dir=reflected.xy/max(.61,reflected.z)*vec2(F,-F);
    vec3 bg=heavens(vec2(dir.x,max(.0,dir.y)),1.55+abs(wav)*9.);
    vec3 c=bg*vec3(.51,.55,.78)*mix(1.,.66,S(.00,.65,h));
    c+=vec3(.003,.008,.036);
    c+=vec3(.029,.008,.047)*g(h,.135);
    float lf=.075+.48*max(0.,age);
    // Horizon glints
    float sh=nv(vec2(p.x*114.,h*374.)+vec2(-1.7*T,13.*T+hor*174.));
    float shimmer=(.27+.73*bx)*S(.71,.989,by+.096*sh);
    float distanceShimmer=S(.718,1.,sh)*(1.-resolve2)*S(.006,.075,h);
    c+=mix(peach,pearl,by)*(.132+.34*rebirth)*(shimmer+.41*distanceShimmer)*g(h,.144);
    c+=peach*(.87*shimmer+.49*distanceShimmer)*g(dir.x,.069+.11*h)*g(h,.262);
    c+=lavender*.28*S(.62,.99,bx)*g(h,.16);
    // Reflection of the incident star and its vertical trail.
    float ax=dir.x-starP.x;
    float ay=dir.y-(center.y-hor+F*starY/D);
    float spread=.012+.05*h;
    float sx=ax+.027*(by-.5);
    float broken=S(.28,.895,bx+.15*(by-.5));
    vec2 q=vec2(sx,ay);
    float sparkle=gc(q*vec2(1.,.441),spread)*(.17+1.82*broken);
    sparkle+=.217*g(ax,.014+.018*h)*g(ay,.206)*(.13+by);
    c+=peach*(.046*gc(q,.178)+.025*g(ax,.07)*g(ay,.35));
    c+=gold*sparkle*(.63+rebirth*.55);
    c+=pearl*.21*g(sx,.034)*g(ay,.17)*S(.34,.81,by);
    float rebound=S(.0,.5,age);
    // Energetic wave, fine concentric ridges in its wake and spatially attenuated backwash
    float nr=max(.0,age);
    float front=nr*1.2;
    float wavePeak=ring(r2,front,.004+nr*.004,aa)*1.13 +
        .28*ring(r2,front-.022,.002,aa)+
        .46*ring(r2,(nr-.105)*.861,.0056,aa)+
        .33*ring(r2,(nr-.245)*.59,.0031,aa);
    float spray=pow(sat(6.*abs(wav)),2.)*S(.34,.77,bx+by*.19);
    vec3 dye=mix(cyan,lavender,S(.03,.29,nr));
    float m=age*.8+.4*cos(6.*a);
    vec3 crest=mix(dye,pearl,.16+.79*sq(cos(3.*a+T)));
    c+=hit*distanceFade*crest*(wavePeak*(.42+.72*bx)*exp(-1.18*nr)+.36*g(r2-front,.033)*exp(-2.5*nr)+spray*1.19);
    c+=hit*(lavender*.068+peach*.061)*(1.-S(front,front+.14,r))*.59;
    float instrument= S(.10,.59,age)*S(1.65,1.14,age)*S(.003,.063,h);
    vec2 f=w+vec2(base.x*.0018,base.y*.002);
    float radius=.72*(1.-exp(-nr*3.32));
    if(instrument>.001 && r<radius*1.12){
        vec3 map=astrolabe(f,radius,aa);
        c+=instrument*(.32+.23*bx)*map;
    }
    c+=gold*g(r,.118)*hit*(.68*exp(-2.*nr)+.071);
    c+=.068*peach*g(r,.4)*hit;
    return mix(heavens(vec2(p.x,h),.68),c,S(.0,.019,h));
}
vec3 path(vec2 p){
    // Use the inverse optical height to sample a curved, fading streak.
    float t0=min(T,impact);
    float y=(center.y-p.y)*D/F;
    float x=sat(1.-y/.606);
    for(int k=0;k<5;k++) x=sat(x-(.346*x+.654*x*x*x+y/.606-1.)/(.346+1.962*x*x));
    x*=impact;
    float dx=p.x-F*drift(x)/D;
    float delay=T-x;
    float t=sat(1.-delay/.68);
    float sd= .0015+.003*sat(T)+.006*sq(1.-t);
    float vis=S(-.001,.02,delay)*S(.84,.0,delay)*S(.606,.52,y)*S(-.01,.026,y)*S(.0,.6,T);
    float ax=dx+.0035*sin(13.*y+T)*sq(1.-t);
    float edge=dx-.008*sin(17.*y+T)*(.24+1.-t);
    vec3 c=peach*(.58*g(ax,sd)*t+.19*g(dx,.009)+.033*g(dx,.057));
    c+=pearl*(.21*g(edge,.0012)+.036*g(dx+.008,.0028))*(1.-t)*3.;
    return vis*c;
}
void main(){
    camera(T);
    float glide=floatingCamera==1?S(1.636,1.922,T):0.;
    if(glide>0.)starP=mix(starP,threadPath(T),glide);
    vec2 p=vec2((uv.x-.5)*A,uv.y);
    float h=hor-p.y;
    vec3 c;
    if(h>=0.){
        c=heavens(vec2(p.x,h),.42);
        vec2 sc=vec2(p.x-.031*T,h+.003*sin(T));
        c+=S(.036,.21,h)*(stars(sc,12.,1.03,7.)+stars(sc,29.,.37,19.)+stars(sc,63.,.16,41.));
        c+=vec3(.005,.004,.029)*g(h-.125,.115);
    }else c=lake(p);
    c+=peach*.03*g(h,.0087);
    c+=path(p);
    float ringlight=g(age-.016,.079);
    float wake=S(.27,.86,age);
    float flare= S(.8,1.44,age);
    float scale= (.119+.051*sin(T*4.4)+.115*sat(T))*(1.-hit)+hit*(.045+.17*wake+.231*flare);
    vec2 q=p-starP;
    float br= .48+.7*S(-.14,.92,T)+.12*sin(T*9.)+2.13*flare;
    br*=1.-.65*hit*(1.-wake);
    br*=1.-glide;
    c+=br*star4(q,scale,.205-.22*T);
    c+=br*.76*lens(p,starP,.65+scale*1.38);
    if(age>-.35){
        vec2 b=p-center;
        c+=(.5*ringlight+.28*hit*(1.-.68*rebirth))*lens(p,center,.95);
        c+=ringlight*(pearl*gc(b,.047)+peach*gc(b,.15)*.38+gold*g(b.y,.0058)*g(b.x,.31));
        c+=hit*peach*.091*g(b.y,.19)*g(b.x,.37);
        float w=max(.0,wake);
        c+=.12*w*g(b.x,.102)*g(b.y,.39)*gold;
        float rays=.9+.23*sin(53.*b.x+T*3.)+.14*sin(120.*b.x-T*2.)+.14*sin(210.*b.x+T*3.95);
        c+=.047*pearl*g(b.x,.32)*g(b.y+.061,.37)*rays*rebirth;
    }
    float intensity=S(.805,1.43,age);
    c+=intensity*intensity*(.22*pearl*gc(q,.46)+.062*lavender);
    float end=S(2.124,2.327,T);
    if(floatingCamera==1&&T>1.636){
        float time=sat((T-1.678)/(2.324-1.678));
        float dissolve=mix(time,S(0.,1.,time),.31);
        float dist=length((p-vec2(-.113,.467))*vec2(.79,1.));
        float rim=-.384+1.702*dissolve-dist-.043*sin(p.x*5.+p.y*3.);
        float open=S(-.378,.301,rim);
        vec2 origin=vec2(.332,.526);
        vec2 ray=origin+(uv-origin)*(.927+.073*S(.06,.964,dissolve));
        vec3 complexion=texture(reflection,ray).rgb;
        float y=dot(complexion,vec3(.2126,.7152,.0722));
        complexion=clamp((mix(vec3(y),complexion,1.032)-.53)*1.043+.518,0.,1.);
        vec3 face=complexion*complexion*vec3(.585,.604,.769);
        vec3 skyLight=vec3(.16,.07,.115)*gc(q,.354)+.041*pearl*g(dot(p,vec2(.09,1.))-.48,.18);
        c=mix(c,face,open);
        c+=.089*mix(peach,lavender,.53)*g(rim,.326)*glide+skyLight*g(T-2.023,.162)*glide;
        c+=threadLight(p)*glide;
        end=0.;
    }
    c=mix(c,veil(p),end*end);
    c*=.19+.81*S(-.21,.57,T);
    frag=vec4(c,1.);
}
