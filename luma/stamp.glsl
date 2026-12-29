// Shared path of the star travelling from the outstretched palm into the title shot.
const float chime=11.802;
const float slate=11.62;
const float logoWidth=.590;
const float iconX=logoWidth*(-.5+200.5/1686.);
vec2 launch(float t){
    float u=S(11.215,11.809,t);
    return mix(vec2(-.397,.661),vec2(iconX,.5),u)+vec2(-.024,-.038)*sin(PI*u);
}
float trailTime(float t){return clamp((t-chime+.055)/.825,0.,1.);}
vec2 flarePath(float t){
    float u=trailTime(t);float a=u*u*(3.-2.*u);
    return vec2(mix(iconX,.652,a),.5-.217*sin(a*TAU*.84)-.18*a);
}
vec3 disperse(vec2 p){
    vec2 anchor=launch(T);
    float t=T-chime;
    float outburst=S(11.175,11.627,T)*S(11.965,11.62,T);
    float wash=g(T-slate,.141);
    float ring=length((p-anchor)*vec2(.78,.91));
    float size=.12+.54*outburst;
    vec3 c=(.057+1.99*outburst)*star4(p-anchor,size,.22-.76*outburst);
    c+=lens(p,anchor,.58+outburst*1.45)*(.34+outburst);
    c+= (1.05*pearl*gc(p-anchor,.48)+.17*lavender+peach*.12)*wash;
    c+= .169*rose*g(ring-.488,.088)*outburst;
    c+= .131*gold*g(ring-.528,.022)*outburst;
    return c;
}
