#version 430
#include shared.glsl
in vec2 local;
flat in vec4 tone;
flat in vec4 art;
out vec4 frag;
void main(){
    vec2 p=local;
    float r=length(p),a=0.,o=0.;
    vec3 tint=vec3(1.);
    float kind=art.x,focus=art.y;
    if(kind==0.){
        a=.89*gc(p,.203)+.13*gc(p,.47);
    }else if(kind==1.){
        float cusp=pow(abs(p.x),.51)+pow(abs(p.y)*.83,.51);
        a=.56*gc(p,.271)+.87*S(.773,.32,cusp)+.53*spikes(vec2(p.x,p.y*.86),.017);
    }else if(kind==2.){
        // A curved falling petal. Cut edge, warm backlight, translucent central vein.
        float x=p.x;
        float bend=(1.-p.x*p.x)*(.51*art.z-.44);
        float y=p.y-bend;
        float halfWidth=max(.01,(.85-.25*x)*sqrt(sat(1.-x*x))*(1.-.56*sq(x)));
        float d=max(abs(y)-halfWidth,abs(x)-1.);
        float aa=.032+.39*focus+fwidth(d)*.66;
        a=S(aa,-aa,d);
        o=a;
        float curve=y+.14*sin(PI*(x-.14))-.061;
        tint=mix(vec3(.68,.46,.89),vec3(1.32,1.16,.95),S(.46,-.4,curve));
        tint+=vec3(.41,.18,.051)*g(d,.18);
        tint+=vec3(.44,.3,.56)*g(curve,.099);
    }else if(kind==3.){
        a=.65*gc(p,.26+focus*.21)+.33*S(.83,.31,r)+.095*g(r-.61,.09);
    }else if(kind==4.){
        a=.61*gc(p,.211+focus*.13)+.118*gc(p,.45)+.76*gc(p+vec2(.03,.079),.117+focus*.15);
        a+=.24*g(length(p)-.266,.041+focus*.22)*(1.-focus);
    }else{
        a=gc(p,vec2(.65,.22).y);
    }
    frag=vec4(tint*tone.rgb*a,tone.a*o);
}
