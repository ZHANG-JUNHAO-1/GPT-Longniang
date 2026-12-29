// Both eyelid splines run from the outside corner to the inside. The cornea
// and painted catchlights stay still behind the moving, opaque upper lids.
uniform sampler2D margin;
vec2 onFace(vec2 st, bool r){
    return (r?vec2(1560.,516.):vec2(1296.,624.))+rot(vec2(r?155.-st.x:st.x,st.y),-.345);
}
vec4 pointAt(float x,bool r){
    return textureLod(margin,vec2((2.*(x+40.)+.5)/481.,r?.625:.125),0.);
}
float upperLimit(float x,bool r){
    return textureLod(margin,vec2((2.*(x+40.)+.5)/481.,r?.875:.375),0.).x;
}
// A curved, tapered lash. The lengths vary along the outside margin.
float lash(float x,float y,float foot,float span,float h,float b,float width){
    float t=sat((foot-x)/span);
    float ht=t*(h+b*(1.-t));
    float w=width*pow(1.-t,.72);
    return S(w+1.11,w-.89,abs(y-ht))*S(foot+1.44,foot-.12,x)*S(foot-span-.49,foot-span+1.21,x);
}
vec3 wink(vec2 p,vec3 base,bool r,float shut){
    vec2 st=rot(p-(r?vec2(1560.,516.):vec2(1296.,624.)),.345);
    float x=r?155.-st.x:st.x;
    float y=st.y;
    float L=r?155.:151.;
    if(x< -31. || x>L+7. || y< -56. || y>47. || shut<.0005)return base;
    vec4 m=pointAt(x,r);
    float begin=upperLimit(x,r);
    float edge=1.-S(L-5.,L+3.,x);
    float outer=S(-.45,12.5,x);
    float s=outer*edge;
    float k=S(.0,.125,shut);
    float roll=S(.11,.958,shut);
    float arc=sat(x/L);
    float bent=sin(PI*arc);
    float high=m.y;
    float low=m.z;
    float seam=m.w;
    float U=mix(high,seam+1.5,shut)+.75*bent*sin(PI*shut);
    float B=mix(low,seam-.57,shut*shut*.6+shut*.4);
    float top=mix(m.x,seam+1.5-(15.1-7.5*arc)*pow(sat(1.-pow(arc,3.)),.77),shut);
    float thickness=max(.62,U-top);
    // Slightly warmer where the reflected peach light reaches the left lid.
    vec3 skin=mix(r?vec3(.942,.718,.768):vec3(.971,.78,.777),r?vec3(.971,.846,.858):vec3(.982,.851,.871),S(1.,128.,x));
    skin+=vec3(.003,.019,.025)*g(y+17.,26.);
    skin-=vec3(.018,.084,.055)*g(y-top+3.2,7.)*g(x-77.,74.);
    skin+=vec3(.018,.045,.049)*g((y-top+7.4),2.65)*g(x-77.,22.)*shut;
    vec3 blush=mix(r?vec3(.943,.724,.783):vec3(.974,.788,.781),r?vec3(.971,.823,.861):vec3(.98,.833,.858),S(7.,121.,x));
    if(!r)blush=mix(blush,vec3(.993,.88,.83),g(x-23.,13.));
    vec3 c=base;
    // The lower lid lifts only slightly. Its ink line stays with the rim.
    float warm=S(B-1.1,B+1.0,y)*S(low+9.,low+.95,y)*S(.0,.3,shut)*s;
    c=mix(c,blush,warm);
    c=mix(c,vec3(.765,.331,.422),.42*g(y-B,1.12)*s*k*S(.9,.45,shut)*(.25+.75*g(x-62.,47.)));
    c*=1.-.082*g(y-U,6.)*k*s*S(1.,.5,shut);
    // Paint the advancing eyelid and its crease. Preserve the eyebrows,
    // overlying hair tips, tear duct, and the soft highlight on the cheek.
    float apron=1.-S(L-.5,L+4.65,x);
    float mask=S(begin-3.5,begin+1.8,y)*S(U+1.32,U-.7,y)*outer*apron;
    float fold=mix(begin-.7,top-5.4-.96*bent,S(.0,.96,shut));
    skin=mix(skin,vec3(.806,.371,.437),.48*g(y-fold,1.04)*g(x-78.,52.)*roll);
    skin=mix(skin,vec3(.972,.933,.913),.5*g(y-fold-2.,1.47)*g(x-97.,28.)*roll);
    c=mix(c,skin,mask);
    // A separate narrow ribbon for the dark eyeliner. Its violet glints are
    // sampled from the original pigment along each lash root.
    float v=sat((y-top)/thickness);
    float nativeY=mix(m.x,m.y,v);
    vec3 natural=original(onFace(vec2(x,nativeY),r));
    vec3 ink=mix(vec3(.427,.165,.263),vec3(.183,.087,.193),S(.08,.6,v));
    ink=mix(ink,vec3(.395,.153,.249),S(.79,1.,v)*.66);
    ink=mix(ink,vec3(.578,.268,.334),.82*S(.67,1.,arc));
    ink+=vec3(.127,.115,.24)*g(v-.28,.123)*g(x-58.,47.);
    ink+=vec3(.154,.106,.271)*g(v-.26,.124)*g(x-83.,8.5);
    ink=mix(natural,ink,roll*.91);
    float inkMask=S(top-1.23,top+.88,y)*S(U+1.64,U-.5,y)*edge*S(-2.,6.,x);
    c=mix(c,ink,inkMask*(1.-roll*.72*S(L-9.,L+1.,x)));
    // Densely spaced short strands and a few long individual curled tips.
    float v2=y-U+1.5;
    float z=0.;
    z=max(z,lash(x,v2,25.,31.,6.,3.,2.72));
    z=max(z,lash(x,v2,38.,30.,10.,4.,2.85));
    z=max(z,lash(x,v2,51.,29.,12.8,3.3,2.35));
    z=max(z,lash(x,v2,61.,19.,8.6,2.5,1.92));
    z=max(z,lash(x,v2,69.,23.,12.,4.,2.14));
    z=max(z,lash(x,v2,83.,18.,11.,3.,1.81));
    z=max(z,lash(x,v2,88.,10.,7.,2.6,1.47));
    z=max(z,lash(x,v2,99.,12.,8.,1.,1.64));
    z=max(z,lash(x,v2,110.,7.,6.,1.65,1.2));
    z=max(z,lash(x,v2,123.,5.8,5.,.6,1.));
    c=mix(c,mix(vec3(.217,.091,.182),vec3(.442,.189,.245),arc),z*roll*.935);
    float u=y-top+.38;
    float j=max(lash(x,u,35.,23.,-4.7,-5.,2.65),lash(x,u,56.,15.,-8.1,.64,2.2));
    j=max(j,lash(x,u,91.,8.,-6.,1.9,1.45));
    c=mix(c,vec3(.351,.142,.201),j*(1.-roll)*.865);
    return mix(base,c,k);
}
