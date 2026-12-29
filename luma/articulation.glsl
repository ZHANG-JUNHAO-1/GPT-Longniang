// Local coordinates follow the projected jaw and original head turn.
// Reconstruct only the footprint of the old paint from undisturbed skin
// immediately above / below it, following the gradient on the moving cheek.
vec3 cleanLip(vec3 c,vec2 z){
    float q=z.x/pose.w;
    float k=1.-S(.22,.69,abs(q));
    float lo=-10.7-9.*k;
    float hi=23.+32.*k;
    float mask=S(lo,lo+7.,z.y)*S(hi,hi-9.,z.y)*S(.675,.541,abs(q));
    if(mask<=.00001)return c;
    vec3 a=original(pose.xy+rot(vec2(z.x,lo),pose.z));
    vec3 b=original(pose.xy+rot(vec2(z.x,hi),pose.z));
    float u=sat((z.y-lo)/(hi-lo));
    vec3 base=mix(a,b,u)+vec3(.001,-.0013,-.0008)*sin(PI*u);
    return mix(c,base,mask);
}
// Multiple independently animated cel layers: cheek, inner lip, tongue,
// soft tooth band, mouth corners, line weight and reflected lower-lip light.
vec3 speak(vec2 p,vec3 before){
    vec2 z=rot(p-pose.xy,-pose.z);
    vec3 c=cleanLip(before,z);
    float W=pose.w, size=W/97.;
    float halfw=.5*W*vowel.x;
    float H=vowel.y*W;
    float pursed=vowel.z, teeth=vowel.w, touch=expr.x, smile=expr.y;
    float opening=S(.0,.095,vowel.y);
    float wide=S(.025,.345,vowel.y);
    z-=size*vec2(-2.1*pursed,4.1*pursed+.35*wide);
    float u=z.x/halfw;
    float a=abs(u);
    float q=sat(1.-u*u);
    float corner=1.-smoothstep(halfw-1.6,halfw+1.34,abs(z.x));
    float form=pow(max(.000001,q),mix(.855,.46,pursed));
    float y=z.y;
    float bow=W*smile*(.065-.031*wide-.016*pursed)*q;
    bow-=W*.0041*q*(1.2*u+cos(5.1*u));
    bow+=.8*size*sin(u*4.4+.61)*q*(1.-wide);
    float top=bow-H*(.264+.14*pursed)*form-.017*H*pow(q,4.);
    float floorY=bow+H*(.736-.14*pursed)*form*(.953+.062*q-.023*u);
    float light=exp(-sq((u-.035)/.33));
    float lower=y-floorY;
    vec3 warmth=vec3(.978,.548,.589);
    c=mix(c,warmth,(.225+.075*wide)*g(lower-3.6*size,6.2*size)*g(u,.59));
    c=mix(c,vec3(.99,.62,.67),.065*g(y-top+1.,3.)*g(u,.76));
    float a1=S(top-1.,top+.8,y)*S(floorY+1.,floorY-.75,y)*corner;
    float ph=sat((y-top)/max(H,.01));
    vec3 cave=mix(vec3(.64,.181,.283),vec3(.915,.444,.544),S(.07,.695,ph));
    cave=mix(cave,vec3(.486,.114,.205),.62*pow(a,3.)*q+.26*pursed);
    cave+=vec3(.063,.015,.014)*sat(1.-.9*a)*g(ph-.30,.32);
    float tip=(.491+.222*sq(u+.15)-.069*u);
    tip=mix(tip,.17+.77*sq(u+.09),touch);
    float tongue=S(tip-.087,tip+.084,ph)*(1.-.74*pursed);
    vec3 pink=mix(vec3(.93,.485,.61),vec3(.987,.674,.736),S(.40,.85,ph));
    pink+=vec3(.041,.07,.054)*touch*g(u+.09,.35);
    pink*=1.-.117*sq(u);
    cave=mix(cave,pink,tongue);
    // Rounded top arch; the enamel disappears for the initial glide.
    float band=min(size*(5.65+1.57*(1.-wide)),H*.64)*teeth;
    float arch=top+band*pow(q,.44)*(1.-.17*cos(4.5*u));
    float edge=1.-S(arch-.95,arch+.81,y);
    vec3 enamel=mix(vec3(.976,.934,.997),vec3(.834,.676,.726),S(.5,1.,a));
    enamel-=vec3(.03,.052,.039)*smoothstep(.6,1.,sat((y-top)/max(.2,band)));
    cave*=1.-.236*g(y-arch-.9,1.84)*teeth;
    cave=mix(cave,enamel,edge*S(.25,1.5,band));
    cave=mix(cave,vec3(.596,.15,.237),.34*S(.61,1.,a));
    c=mix(c,cave,a1*opening);
    float ink=(1.-.38*opening)*(.74+.38*S(.64,1.,a));
    float upperStroke=g(y-top,size*(1.06+.13*a)+.19)*corner;
    float lowerStroke=g(y-floorY,1.01*size+.17)*corner;
    vec3 inkTop=mix(vec3(.871,.285,.33),vec3(.978,.568,.624),opening*.88);
    inkTop=mix(inkTop,vec3(.662,.217,.233),S(.26,.998,a)*.83);
    float strength=sat(ink*(.905-.208*g(u,.35)*(1.-opening))+.24*opening);
    c=mix(c,inkTop,upperStroke*strength);
    c=mix(c,mix(vec3(.947,.442,.519),vec3(.647,.157,.231),S(.49,1.,a)),lowerStroke*opening*.72);
    c=mix(c,vec3(.634,.142,.193),(.63-.44*pursed)*g(abs(z.x)-halfw+1.23,1.79)*g(y-.31,1.12));
    // A short, asymmetric glint leaves both corners legible.
    float lobe=lower/size-4.78+.8*u;
    float gloss=g(lobe,2.26)*g((z.x+.36*size)/size,3.92+1.97*wide);
    gloss+=.44*g(lobe-.22,1.57)*g((z.x+2.4*size)/size,2.1);
    c=mix(c,vec3(.999,.979,.974),sat(.769*gloss));
    return mix(before,c,S(4.,6.,expr.z)*S(90.,86.,expr.z));
}
