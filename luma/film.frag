#version 430
#include shared.glsl
#include stamp.glsl
#include night.glsl
in vec2 uv;
out vec4 frag;
uniform sampler2D animation;
uniform float zoom,phase,focus,shine;
uniform vec2 anchor,source;
uniform vec4 highlights;
uniform int cut;
uniform int arrival;
#include fill.glsl
vec3 footage(vec2 u) {
    vec3 c=texture(animation,u).rgb;
    if(focus>0.02){
        float count=20.;
        for(int i=1;i<=20;i++){
            float a=float(i)*2.399963;
            vec2 p=vec2(cos(a),sin(a))*sqrt(float(i)/count);
            c+=texture(animation,u+p*focus/(1080.*aspect)).rgb;
        }
        c/=count+1.;
    }
    // Keep the density of the inks and the colour relationships in the cel.
    float lum=dot(c,vec3(.2126,.7152,.0722));
    c=mix(vec3(lum),c,1.032);
    c=clamp((c-.53)*1.043+.518,0.,1.);
    return radiance(c);
}
vec3 gleam(vec2 p,vec2 eye,float t, float seed){
    vec2 r=p-eye;
    float power=g(t-(3.81+seed*.062),.067)+.6*g(t-(4.218+seed*.12),.09);
    vec3 a=star4(r,.056+.019*power,sin(5.*t+seed)*.105);
    vec3 c=(.13+.42*power)*a;
    c+=gc(r+vec2(.036,-.002),.039)*.084*lavender;
    c+=.026*g(r.y,.00172)*g(r.x,.079)*pearl*power;
    return c;
}
vec3 prism(vec2 p,float at,vec2 origin,float rad){
    vec2 r=(p-origin)/rad;
    float time=T-at;
    float front=sat(.36+time*2.12)*.72;
    float amp=g(time,.1131);
    float y=r.y+.32*r.x;
    vec3 c=(.20*rose+.41*peach)*g(y,.043)*g(r.x,.56);
    c+=.38*gold*gc(r,.327)+.065*lavender*gc(r,.771);
    c+=.105*gold*g(length(r)-front,.021);
    return c*amp;
}
vec3 reprise(vec2 p,float v) {
    vec2 r=(p-vec2(.0,anchor.y+(.88-anchor.y)*zoom))/zoom;
    float t=T-7.546;
    float a=atan(r.y,r.x);
    float d=length(r);
    float rays=.49+.27*cos(a*29.+t*.65)+.12*cos(a*61.-t*.34)+.105*cos(a*106.+t);
    float show=S(.037,.815,t);
    float pulse=g(t-.326,.153);
    float spread=sat(.21+t*.7);
    float reach=abs(r.x)+.115*r.y;
    vec3 glimmer=vec3(0.);
    glimmer+=.027*peach*show*rays*S(.02,-.135,r.y)*g(d,.83)*S(.12,.43,abs(r.x));
    glimmer+=.145*peach*show*gc(r,.241);
    glimmer+=pearl*.08*show*g(r.y,.007)*g(r.x,.56);
    glimmer+=mix(rose,peach,v)*.52*g(r.y,.046)*g(r.x,.284)*pulse;
    // A flash in the lower clouds, then a second, much finer reflected front.
    float sec=T-8.584;
    float front=1.-exp(-max(.0,sec)*2.74);
    float wave=length(r*vec2(1.,4.));
    glimmer+=pearl*.23*g(wave-front,.006)*g(r.y,.122)*S(-.027,.085,sec)*S(.95,.08,sec);
    glimmer+=gold*g(r.y+.014,.017)*g(r.x,.77)*.23*S(.08,.31,t);
    return glimmer;
}
#include travel.glsl
void main(){
    vec2 p=vec2((uv.x-.5)*A,uv.y);
    vec2 keyUV=(uv-anchor)/zoom+anchor;
    if(arrival==2)keyUV=uv;
    vec3 c=footage(keyUV);
    if(arrival==2){
        frag=vec4(changes(c,p),1.);
        return;
    }
    if(arrival==1 && cut==4 && phase<.55) c=morningLight(keyUV,c);
    if(cut==1){
        float morning=S(2.624,3.785,T);
        c*=mix(vec3(.548,.575,.714),vec3(1.,.979,.984),morning);
        // A reflected point of light reaches the two eyes on adjacent notes.
        c+=shine*gleam(p,highlights.xy,T,0.);
        c+=shine*gleam(p,highlights.zw,T,1.);
        c=mix(c,veil(p),S(2.571,2.328,T));
        c+=mix(lavender,peach,morning)*.064*g(p.x+.81,.209)*g(p.y-.39,.54);
        c+=.021*gold*g(p.x-(.4-1.11*phase),.167)*g(p.y-.44,.5)*morning;
        c+=.37*prism(p,4.418,highlights.xy,.58);
    }
    if(cut==2){
        float v=shine*(.71+.23*cos(14.*T)+.14*cos(27.*T));
        c+=v*star4(p-source,.156,.04*cos(T*3.));
        c+=v*lens(p,source,.37)*.41;
        c+=.105*peach*gc(p-source,.197)*v;
        c+=.31*prism(p,4.418,source,.51);
        c+=.23*prism(p,6.193,source,.74);
    }
    if(cut==3){
        c+=shine*star4(p-source,.177,0.);
        c+=shine*lens(p,source,.45);
        c+=.17*prism(p,6.193,source,.6);
        float line=p.y-.295*p.x;
        c+=.023*peach*g(line-.371,.25);
        c+=.21*prism(p,7.064,vec2(-.63,.173),1.12);
    }
    if(cut==4){
        float x=T-7.563;
        float v=S(7.04,8.74,T);
        float f=S(7.893,7.472,T);
        c+=(.55*shine+.182*g(x,.08))*star4(p-source,.165+.206*g(x,.12),-.189*x)*f;
        c+=f*.213*prism(p,7.553,source,1.499);
        c+=.34*prism(p,7.064,vec2(-.63,.173),1.04);
        c+=reprise(p,v);
        c+=.052*vec3(.97,.55,.6)*gc(p-vec2(.59,.691),.419)*g(T-9.64,.304);
        c+=.23*prism(p,9.953,vec2(-.27,.63),1.3);
    }
    if(cut==5){
        float a=S(11.189,11.616,T);
        vec2 loc=arrival==1?source:mix(source,launch(T),S(11.168,11.38,T));
        float fading=arrival==1?1.:1.-smoothstep(11.291,11.522,T);
        c+=fading*shine*star4(p-loc,.128+.059*g(T-11.171,.129),.128*sin(3.*T));
        c+=fading*shine*.41*lens(p,loc,.469);
        c+=.23*prism(p,9.953,vec2(-.27,.63),1.3);
        // At the musical release the world behind her fades before the source blooms.
        if(arrival==0){
            float dissolve=S(11.442,11.63,T);
            c=mix(c,afterglow(p,T-chime),dissolve);
            c+=disperse(p)*S(11.18,11.477,T);
        }
    }
    frag=vec4(c,1.);
}
