#version 430
#include shared.glsl
#include windows.glsl
uniform sampler2D menubar,rail,composer,heading,buttons,subtitles;
uniform float restingAlpha;
uniform int fullWindow;
in vec2 uv;
out vec4 frag;
const float start=11.591;
const float click=13.822;
const float railW=277.;
const float barH=36.;
const float middle=1042.5;
const float captionY=895.;
const float typeY=834.;
// The desktop text cursor enters at the edge of the composer.
float iBeam(vec2 d){
    float core=rectDistance(d,vec2(.65,8.4),.12);
    float wings=rectDistance(vec2(d.x,abs(d.y)-8.4),vec2(3.3,.65),.37);
    return min(wings,core);
}
vec3 newChat(vec3 color,vec2 pt,vec2 local,vec2 origin,vec2 wh){
    float u=T-start;
    float bar=paced(0.,.721,u);
    float r=13.3*bar;
    vec2 d=local-wh*.5;
    float dist=rectDistance(vec2(d.x,d.y)-vec2(11.,.0),wh*.5+vec2(11.,0.),r);
    vec3 chrome=vec3(.97255,.97647,.98431);
    vec4 sidebarInk=layer(rail,pt-vec2(origin.x-railW,0.),vec2(railW,1017.));
    vec4 barInk=layer(menubar,pt-vec2(0.,origin.y-barH),vec2(1808.,barH));
    float visible=1.-S(.0,1.1*pxUI(),dist);
    vec2 uv=local/wh;
    bool paper=restingAlpha>=0.;
    if(paper){
        // Fade the held, sharp portrait into white before drawing the controls.
        // Only alpha changes. The image never passes through a blur kernel.
        float opacity=mix(1.,restingAlpha,paced(.445,2.303,u));
        color=mix(vec3(1.),clamp(color,0.,1.),opacity);
    } else {
        float overlay=paced(.252,.986,u);
        float shadow=pow(S(.533,1.09,uv.y),1.35);
        float midshadow=gc((uv-vec2(.50,.762))*vec2(.93,1.54),.137);
        float amount=overlay*(.355*shadow+.414*midshadow);
        color=mix(color,vec3(.044,.047,.188),amount);
        color=mix(color,vec3(.054,.058,.18),.24*bar*g(uv.y,.165)*S(.64,.979,uv.x));
    }
    if(fullWindow==1){
        // Keep the portrait registered to the window, even under the sidebar
        // and title bar. Their two tints share a single plane at top left.
        float fade=paced(.445,2.303,u);
        float strip=S(1.,-.2,local.y);
        float tint=mix(.529,.245,fade)+.046*strip;
        float wash=tint-.035*S(.19,.48,pt.y/desktopSize.y);
        chrome=mix(color,vec3(.992,.993,1.),wash);
        chrome+=vec3(.045)*g(local.x+.75,.745)*bar;
        sidebarInk*=1.-strip;
    }
    chrome=over(over(chrome,sidebarInk),barInk);
    vec3 c=mix(chrome,color,visible);
    if(visible<.00002)return c;
    float ready=paper?paced(.485,1.058,u):paced(.372,.921,u);
    float field=landing(sat((u-.477)/.643));
    float press=g(T-click-.036,.050);
    vec2 greeting=vec2(middle,typeY-65.+(1.-ready)*16.);
    vec2 textbox=vec2(middle,typeY+25.*(1.-field)+1.27*press);
    vec2 delta=pt-textbox;
    vec2 query=delta/((.958+.042*field)*(1.-.004*press));
    vec4 icons=layer(buttons,pt-vec2(1720.,origin.y),vec2(90.,48.));
    vec4 title=layer(heading,(pt-greeting)+vec2(200.,42.),vec2(400.,84.));
    if(paper){
        // The two glyph layers contain white ink above a navy shadow. Recover
        // the ink coverage alone so the light theme has clean, dark glyphs.
        vec3 ink=vec3(.092,.103,.129);
        float mask=sat((title.r-.08235*title.a)/.91765);
        c=mix(c,ink,icons.r*S(1.245,1.722,u));
        c=mix(c,vec3(1.),(title.a-mask)*ready*.90);
        c=mix(c,ink,mask*ready);
    } else {
        c=over(c,icons*S(.30,.702,u));
        c=over(c,title*ready);
    }
    float edge=rectDistance(query,vec2(321.,23.),23.);
    float focus=S(-.023,.164,T-click);
    c=mix(c,vec3(.67,.756,1.),(.40*focus+.046)*g(max(.0,edge),6.)*field);
    c=over(c,layer(composer,query+vec2(380.,67.),vec2(760.,134.))*S(.011,.81,field));
    float aperture=S(.002,.13,T-click)*S(.59,.10,T-click);
    c=mix(c,vec3(.581,.533,.994),g(edge-1.4,1.53)*.58*aperture);
    float blink=mod(max(.0,T-click),1.044);
    float beam=S(-.012,.03,T-click)*S(.594,.53,blink);
    c=mix(c,vec3(.056,.065,.089),beam*outline(rectDistance(query+vec2(280.,.13),vec2(.59,8.94),.32)));
    return c;
}
void main(){
    vec2 pt=uv*desktopSize;
    float u=T-start;
    float progress=paced(.005,.861,u);
    float top=paced(.055,.679,u);
    vec2 origin=vec2(railW*progress,barH*top);
    vec2 wh=desktopSize-origin;
    vec2 local=pt-origin;
    // Keep the final smile planted in the interface. Change only the viewport
    // as the window chrome arrives. The celestial image remains proportional.
    float extent=max(wh.y,wh.x/A);
    vec2 imageSize=extent*aspect;
    vec2 overhang=imageSize-wh;
    vec2 backdrop=(local+overhang*vec2(.589,.182))/imageSize;
    if(fullWindow==1)backdrop=uv;
    vec3 c=texture(screen,backdrop).rgb;
    float sub=S(10.001,10.132,T)*S(11.686,11.456,T);
    if(sub>0.){
        float under=S(.714,1.,uv.y);
        c=mix(c,vec3(.022,.014,.079),sub*(.515*under+.211*gc((uv-vec2(.5,.893))*vec2(1.25,1.6),.226)));
        vec2 subAt=vec2(904.,captionY+5.*(1.-sub));
        c=over(c,layer(subtitles,pt-subAt+vec2(360.,65.),vec2(720.,130.))*sub);
    }
    if(u>-.05){
        vec2 r=backdrop*aspect-vec2(.2641*A,.6417);
        float beat=g(u-.215,.142);
        float glisten=.36+.34*pow(.5+.5*sin((u+.08)*4.3),2.);
        // The glint is part of the illustration and fades with it.
        c+=star4(r,.113+.078*beat,.168*sin(u*4.14))*(beat*.26+glisten*.108)*S(-.052,.152,u)*(1.-S(.49,1.13,u));
        c+=vec3(.152,.095,.035)*g(length(r)-.302*(1.-exp(-max(u,.0)*3.61)),.0024)*S(.015,.149,u)*S(.738,.12,u);
        if(u>0.)c=newChat(c,pt,local,origin,wh);
    }
    if(u>1.02){
        float pose=paced(1.08,2.078,u);
        float touch=S(1.06,1.277,u);
        vec2 pointer=handmove(vec2(1460.,944.),vec2(1270.,911.),vec2(1079.,795.),vec2(941.,834.),pose);
        vec2 r=pt-pointer;
        float press=g(T-click-.032,.046);
        float writing=S(1219.,1204.,pointer.x)*S(855.,851.,pointer.y);
        float away=paced(2.58,3.297,u);
        pointer+=vec2(276.,77.)*away;
        r=pt-pointer;
        writing*=S(861.,855.,pointer.y);
        touch*=S(3.46,3.05,u);
        c=arrowPointer(c,pt,pointer,touch*(1.-writing),.877);
        if(writing>.001){
            float d=iBeam(r/(1.-press*.14));
            c=mix(c,vec3(1.),touch*writing*outline(d-.82));
            c=mix(c,vec3(.077,.088,.121),touch*writing*outline(d));
        }
    }
    frag=vec4(c,1.);
}
