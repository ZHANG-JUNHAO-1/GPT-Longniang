// Match the cool skylight in the folded-wing key drawing. The second half
// of the original performance has its own daylight, so release this key.
vec3 morningLight(vec2 v,vec3 color){
    float power=S(.489,.005,phase);
    vec3 c=sqrt(max(color,vec3(0.)));
    vec2 px=1./vec2(textureSize(animation,0));
    vec2 f=(v-vec2(.493,.147))*vec2(1.778,1.);
    float face=gc(f,.078);
    float hair=gc(f,.148);
    float s=clamp(c.r-.29*c.b+.05,.0,1.);
    float skin=S(.02,.2,c.r-c.b)*S(.4,.7,c.r);
    float back=S(.18,.54,abs(v.x-.5))+.6*S(.77,.928,v.y);
    float y=dot(c,vec3(.216,.716,.068));
    // Open up the blue and green midtones. Keep the night shades dark
    // and the ink in the eyes and jewellery clear.
    vec3 lift=vec3(-.022+.038*s+.016*back,.099+.066*back,.118+.101*back);
    lift+=vec3(-.045,.001,.052)*(1.-S(.12,.429,y));
    lift+=vec3(.002,.008,.018)*hair;
    lift+=vec3(.003,.005,.017)*face;
    lift.b-=.041*skin;
    vec3 w=vec3(.41,.43,.38)+.6*sin(PI*clamp(c*.94,vec3(.0),vec3(1.)));
    w*=1.-smoothstep(vec3(.73),vec3(1.09),c);
    vec3 sky=c+lift*w;
    sky.g+=.015*back;
    sky-=vec3(.026,.014,.005)*S(.24,.32,c.b-c.r)*S(.47,.15,s);
    sky+=.65*vec3(.047,.024,.011)*S(.34,.7,y);
    float guard=S(.089,.37,y);
    vec3 surface=mix(c,sky,mix(.81,1.,guard));
    vec3 soft=(texture(animation,v+vec2(2.*px.x,.0)).rgb+texture(animation,v-vec2(2.*px.x,.0)).rgb
         +texture(animation,v+vec2(.0,2.*px.y)).rgb+texture(animation,v-vec2(.0,2.*px.y)).rgb)*.25;
    surface+=clamp((c-soft)*face*.64,vec3(-.118),vec3(.066));
    surface-=vec3(.122,.134,.132)*face*S(.58,.21,y);
    float energy=S(.027,.113,phase)*S(.47,.215,phase);
    float protect=.87*face+.52*gc((v-vec2(.493,.292))*vec2(1.78,1.),.23);
    surface-=energy*protect*vec3(.019,.059,.008)*S(.413,.932,y);
    surface=mix(surface,c,energy*protect*.364);
    surface-=face*vec3(.02,.028,.012)*S(.33,.81,y);
    vec3 lit=radiance(max(surface,vec3(0.)));
    lit+=vec3(.12,.129,.214)*g(v.y-.866,.046)*g(v.x-.5,.15);
    return mix(color,lit,power);
}
