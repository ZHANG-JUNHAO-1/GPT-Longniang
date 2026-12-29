#version 430
#include shared.glsl
#include windows.glsl
uniform sampler2D landscape,taskbar,desktopTile,corner,caption,emblem;
uniform int isShort;
uniform vec2 shortAim;
in vec2 uv;
out vec4 frag;
float press(float t) {return S(-.023,.029,t)*S(.129,.057,t);}
float wave(vec2 dp,float dt){
    float d=length(dp);
    float k=sat(dt/.342);
    float r=7.+54.*landing(k);
    return g(d-r,1.2+k*1.6)*S(.0,.028,dt)*pow(1.-k,1.11);
}
vec3 boot(vec3 c,vec2 pt,float u){
    float spread=paced(.056,.632,u);
    float k=S(.0,.46,u);
    float ease=1.-pow(1.-k,1.31);
    vec2 mid=mix(vec2(904.,435.),.5*desktopSize,ease);
    vec2 halfSize=mix(vec2(40.),desktopSize*.5+vec2(1.),ease);
    vec2 d=pt-mid;
    float radius=18.7+13.*sin(PI*ease)-18.6*pow(ease,8.);
    float sdf=rectDistance(d,halfSize,radius);
    float sh=rectDistance(d-vec2(.0,12.),halfSize,radius+2.);
    c*=1.-.44*g(max(.0,sh),5.+33.*S(.02,.28,u));
    float tile=S(.012,.19,u);
    vec2 st=d/(halfSize*2.)+.5;
    vec2 star=shortAim.y>.001?shortAim:vec2(.503,.444);
    vec2 aim=isShort==2?vec2(.4784,.6052):isShort==1?star:vec2(.46835,.30275);
    vec2 letter=mix(mid,desktopSize*aim,paced(.099,.402,u));
    float chase=S(.139,.453,u);
    vec2 v=(pt-letter)/1017.;
    vec2 firstUV=(st-.5)*(.67+.33*ease)+.5;
    vec3 w=texture(screen,firstUV).rgb;
    vec2 tip=aim;
    vec2 r=(firstUV-tip)*aspect;
    vec3 ground=vec3(.044,.058,.144)+.55*lavender*gc(v,.53)*.186;
    ground+=vec3(.15,.084,.181)*g(length(v)-(.13+.43*u),.129);
    vec3 paper=mix(vec3(.997,.998,1.),vec3(.91,.924,.968),st.y);
    vec3 under=mix(paper,ground,tile);
    float blend=isShort!=0?paced(.168,.541,u):paced(.144,.545,u)*mix(S(.334,.448,u),1.,S(.06,.213,length(r)));
    under=mix(under,w,blend);
    float size=(59.6+38.*S(.015,.179,u))*(1.-.94*chase);
    float a=layer(emblem,(pt-letter)*(152./size)+80.,vec2(160.)).a;
    float mask=S(.435,.256,u);
    vec3 icon=mix(vec3(.025,.027,.04),vec3(1.),S(.064,.149,u));
    under=mix(under,icon,mask*a);
    float heart=g(u-.332,.069);
    float tail=g(u-.403,.086);
    vec2 center=mix(v,r,paced(.351,.427,u));
    under+=.33*heart*star4(center,.124,.09)+.11*tail*lens(center,vec2(.0),.5);
    under+=.13*lavender*g(sdf,1.6)*sin(ease*PI);
    return mix(c,under,outline(sdf));
}
void main(){
    vec2 pt=uv*desktopSize;
    float t=T;
    const float clickA=.8, clickB=1., open=1.053;
    float alpha=S(open,open+.342,t);
    vec2 pointer=handmove(vec2(1276.,663.),vec2(1163.,539.),vec2(942.,510.),vec2(918.,449.),paced(.05,.746,t));
    vec2 mid=vec2(904.,435.);
    float a=press(t-clickA),b=press(t-clickB);
    float hit=1.-.073*a-.084*b;
    vec2 q=pt-mid;
    float hover=S(73.,48.,max(abs(pointer.x-mid.x),abs(pointer.y-mid.y-15.)));
    float blur=alpha*4.2;
    vec3 c=textureLod(landscape,(uv-.5)*(1.-.022*alpha)+.5,blur).rgb;
    c+=stars((uv-.5)*aspect,12.,.87,19.)*S(.537,.179,uv.y)*.48;
    if(pt.y>=966.4){
        vec3 acrylic=textureLod(landscape,uv,5.6).rgb;
        vec3 tray=mix(vec3(.064,.079,.19),acrylic,.365);
        tray+=vec3(.021,.021,.035)*S(1017.,968.,pt.y);
        tray+=vec3(.09)*g(pt.y-967.45,.58);
        c=mix(c,over(tray,layer(taskbar,pt-vec2(0.,967.),vec2(1808.,50.))),S(966.55,967.55,pt.y));
    }
    float opac=(hover*.61+.39*S(clickA-.012,clickA+.02,t))*S(open+.117,open,t);
    float d=rectDistance(q-vec2(0.,13.8),vec2(58.,66.6),5.8);
    c=mix(c,vec3(.801,.875,1.),outline(d)*opac*.207);
    c+=opac*.291*g(d,.741);
    c=over(c,layer(caption,q+vec2(76.,-41.45),vec2(152.,38.))*S(1.155,1.049,t));
    if(t<open+.067){
        float s=mix(hit,1.,S(1.024,1.062,t));
        vec2 ico=q/s+52.;
        float bt=rectDistance(q/s-vec2(0.,3.),vec2(40.),18.7);
        c*=1.-.38*g(max(0.,bt),6.);
        c=over(c,layer(desktopTile,ico,vec2(104.)));
        c=over(c,layer(corner,ico,vec2(104.))*S(1.104,1.027,t));
    }
    c=mix(c,vec3(.069,.053,.145),alpha*.49);
    if(t>=open)c=boot(c,pt,t-open);
    float ripple=wave(pt-pointer,t-clickA)+wave(pt-pointer,t-clickB);
    c=mix(c,vec3(.861,.929,1.),.61*ripple);
    c=arrowPointer(c,pt,pointer,S(1.187,1.05,t),1.18-.12*(a+b));
    frag=vec4(c,1.);
}
