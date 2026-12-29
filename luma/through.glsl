// Single world-space point followed across water, eyelash and reflected iris.
vec2 threadPath(float t){
    float s=S(1.66,2.991,t);
    float x=-.328*s+.018*g(t-2.196,.28);
    float y=.66-.303*S(1.65,2.297,t)+.188*S(2.292,2.899,t)-.044*S(2.936,3.28,t);
    return vec2(x,y);
}
vec3 threadLight(vec2 p){
    float t=T;
    vec2 track=threadPath(t);
    vec2 d=p-track;
    float turn=S(1.83,2.31,t);
    float down=S(2.14,2.966,t);
    float pulse=g(t-2.074,.16);
    float radius=.184+.071*pulse-.136*down;
    float fade=S(3.403,3.03,t);
    vec3 col=star4(d,radius,-.294+.51*turn-.135*down)*(.82+.259*pulse-.56*down);
    col+=lens(p,track,.64+.41*pulse)*(.582+.048*pulse-.501*down);
    col+=.134*gold*gc(d,.237)*g(t-2.19,.308);
    col+=.15*peach*g(d.y+.063*d.x,.014)*g(d.x,.641)*pulse;
    // A short trail is attached to the travelling light rather than to a cut.
    for(int k=1;k<15;k++){
        float z=float(k)/15.;
        vec2 p0=threadPath(t-.208*z);
        col+=mix(peach,lavender,z)*(.013*(1.-z))*gc(p-p0,.012+z*.005)*g(t-2.48,.379);
    }
    return col*fade;
}
