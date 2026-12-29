// Low camera approaching an orbital plane on a reflecting lake.
const float impact=1.022;
const float F=1.05;
float age,hit,D,H,hor,dive,starY,starX,rebirth;
vec2 starP,center;
float px;
float dropHeight(float time){
    float t=sat(time/impact);
    return .606*(1.-.346*t-.654*t*t*t);
}
float drift(float time){
    float t=sat(time/impact);
    return (-.071+.16*t)*sq(1.-t);
}
void camera(float time) {
    age=time-impact;
    hit=S(-.006,.008,age);
    dive=pow(S(.61,1.50,age),2.);
    D=1.325-.235*time-.095*dive;
    H=.318-.020*time-.021*dive;
    hor=.531-.16*S(.05,1.9,time)-.081*dive;
    center=vec2(0.,hor+F*H/D);
    rebirth=S(.26,1.47,age);
    starY=dropHeight(time)+.277*rebirth;
    starX=drift(time);
    starP=center+vec2(starX,-starY)*F/D;
    px=1./resolution.y;
}
vec2 projectPt(vec3 r) {
    return vec2(0.,hor)+F*vec2(r.x,H-r.y)/(D+r.z);
}
vec3 heavens(vec2 coord,float lod){
    // The painted vault is a panoramic environment shared with its water reflection.
    float x=coord.x*.511+.507-.019*T+.015*dive;
    float v=1.-coord.y/(.548+.015*T);
    vec2 tex=vec2(x,v);
    vec3 a=textureLod(sky,clamp(tex,vec2(.002),vec2(.998)),lod).rgb;
    a=mix(a,vec3(.008,.021,.102),S(.02,-.48,v));
    vec3 color=radiance(a);
    float light=S(-.07,.72,age);
    float cloud=1.-S(.08,.43,coord.y);
    color*=mix(vec3(.185,.246,.425),vec3(.609,.535,.65),light);
    color+=vec3(.005,.002,.025)*S(.0,.25,coord.y);
    color=mix(color,vec3(.005,.005,.034),.27*S(.03,.5,coord.y));
    color+=cloud*vec3(.026,.007,.034);
    color+=mix(rose,peach,light)*g(coord.y,.027)*(.035+.115*light);
    color+=mix(rose,peach,light)*g(coord.y,.088)*g(coord.x,.3)*(.05+.235*light);
    color*=1.-.055*sat(length(coord)*1.5);
    return color;
}
