vec3 afterglow(vec2 p, float t){
    float push=exp(-1.392*max(.0,t+.235));
    vec2 r=p-vec2(0.,.5);
    float ar=.95+push*.15;
    vec2 q=r/ar;
    float h=.892+.009*push;
    vec2 id=vec2(q.x*.466+.508-.0049*t,.47+q.y*.91);
    float clear=S(.027,.532,length(q*vec2(.8,1.71)));
    vec3 env=textureLod(sky,id,.82+2.7*push).rgb;
    vec3 twilight=vec3(.0035,.0048,.024)+vec3(.0015,.002,.015)*g(r.y,.27);
    twilight+=vec3(.003,.006,.014)*gc(q-vec2(.26,-.25),.29);
    vec3 c=twilight + env*env*vec3(.043,.046,.142)*(.36+.64*clear);
    vec2 v=q+vec2(-t*.0046,0.);
    c+=(stars(v,9.4,.39,87.)+stars(v*1.7,17.,.105,17.)+stars(v,39.,.094,34.))*clear*S(.391,.23,q.y);
    // A reflected strip of blue under the distant clouds.
    float y=p.y-h;
    vec2 atlas=vec2(.46*q.x+.51,.999-abs(y)*1.4);
    vec2 wpos=vec2(p.x*18.,p.y*429.)+t*vec2(.3,-1.9);
    float w=nv(wpos)-.5;
    float grain=nv(wpos*vec2(1.67,.55)+.281*t);
    if(y>.0)atlas+=vec2(.021*w,.011*grain);
    vec3 deck=textureLod(sky,atlas,1.89+push*2.).rgb;
    float horizon=g(q.x,.519)*g(y,.14);
    vec3 outc=deck*deck*vec3(.047,.031,.075);
    vec3 sun=vec3(.036,.019,.033)*g(y,.034)*g(q.x,.331);
    float wet=S(-.0,.008,y);
    outc*=mix(1.,.65+.32*w,wet);
    outc+=wet*(.013*lavender*grain+.16*peach*g(q.x+.05*w,.069)*pow(grain,6.))*g(y,.111);
    c+=outc*(.94-.34*clear)*S(-.263,-.069,y)+sun;
    c+=lavender*.0096*g(y,.195)*g(q.x,.54);
    c+=vec3(.014,.014,.027)*g(y,.0018)*g(q.x,.32);
    c+=vec3(.0025,.011,.038)*gc(q+vec2(.382,.22),.338);
    c+=vec3(.021,.0055,.027)*gc(q-vec2(.4,.17),.33);
    c*=.86-.21*length(r);
    return c;
}
