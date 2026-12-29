uniform vec3 breeze,trailing;
uniform vec2 hinge;
uniform sampler2D chainArt;
const vec2 mount=vec2(1789.,347.);
vec2 worldFromPin(vec2 q){return mount+rot(q,-.305);}
vec2 pinFromWorld(vec2 p){return rot(p-mount,.305);}
vec2 sides(float y){return textureLod(chainArt,vec2((.5+y)/401.,.5),0.).xy;}
float hemline(float x){return textureLod(chainArt,vec2((x+90.5)/401.,.5),0.).z;}
float jewelDist(vec2 q){
    vec2 x=sides(q.y);
    return max(max(x.x-q.x,q.x-x.y),q.y-hemline(q.x));
}
vec3 pendant(vec3 base,vec2 p){
    vec2 q=pinFromWorld(p);
    if(q.y<26.||q.y>360.||abs(q.x)>80.)return base;
    // Rigid silver chain and an independent fabric hinge beneath the jewel.
    vec2 a=vec2(3.,31.),b=vec2(10.,128.);
    vec2 r=a+rot(q-a,-hinge.x);
    vec2 n=b+rot(r-b,(hinge.x-hinge.y)*S(119.,161.,r.y));
    float fade=S(26.,55.,q.y);
    float newD=jewelDist(n);
    float oldD=jewelDist(q);
    if(min(newD,oldD)>11.)return base;
    vec3 c=base;
    // Reconstruct only the thin crescent of ear and hair uncovered on a swing.
    // Edge sampling follows the ear's slanted outline, not the tassel's angle.
    if(oldD<4.&&newD> -2.7){
        vec2 e=sides(q.y);
        float h=hemline(q.x);
        float dx=min(q.x-e.x,e.y-q.x);
        bool fromL=q.x<(e.x+e.y)*.5;
        float nearX=fromL?e.x-4.5:e.y+5.8;
        float deltaX=q.x-nearX;
        float slope=.08*g(q.y-90.,23.)-.52*g(q.y-194.,21.);
        vec2 probe=vec2(nearX,q.y-slope*deltaX);
        vec2 yprobe=vec2(q.x,h+5.0);
        vec3 edgeX=original(worldFromPin(probe));
        vec3 edgeY=original(worldFromPin(yprobe));
        vec3 back=mix(edgeX,edgeY,S(-6.,4.,dx-h+q.y));
        float amount=S(4.,-.55,oldD)*S(0.,1.57,length(q-n));
        c=mix(c,back,amount);
    }
    // A faint moving contact shadow and a thin specular thread on the silk.
    c*=1.-.068*(g(newD-2.1,5.6)-g(oldD-2.1,5.6))*S(-.3,2.,newD);
    vec3 silk=original(worldFromPin(n));
    float spec=hinge.y*38.;
    silk+=vec3(.042,.032,.025)*spec*g(n.x+6.+.097*(n.y-230.)+.03*sq((n.y-239.)*.05),9.)*g(n.y-235.,83.);
    silk+=vec3(.081,.076,.042)*spec*gc(n-vec2(7.,105.),8.);
    return mix(base,mix(c,silk,S(2.15,-1.37,newD)),fade);
}
// Local co-ordinates of each loose lock. Two pins at the temples, none on
// the pupils or smile. The leading edges trail the roots by a few frames.
float lobe(vec2 p,vec2 centre,vec2 radii,float tilt){
    vec2 d=rot(p-centre,-tilt)/radii;
    return exp(-dot(d,d));
}
vec3 locks(vec3 base,vec2 p){
    vec2 d=vec2(0.);
    float sheen=0.;
    if(p.x<1224. && p.x>686. && p.y>304. && p.y<1080.){
        float pin=S(1150.,984.,p.x)*S(697.,768.,p.x)*S(314.,437.,p.y)*S(1071.,980.,p.y);
        // The short upturned strand, two flyaways and the long lower curl.
        float s1=lobe(p,vec2(906.,519.),vec2(180.,82.),.27);
        float s2=lobe(p,vec2(808.,757.),vec2(205.,102.),-.39);
        float s3=lobe(p,vec2(765.,858.),vec2(133.,59.),1.12);
        float s4=lobe(p,vec2(904.,917.),vec2(142.,68.),-.99);
        float s5=lobe(p,vec2(981.,742.),vec2(145.,52.),0.);
        d+=vec2(2.8,-6.7)*s1*mix(breeze.x,breeze.z,S(1043.,842.,p.x));
        d+=vec2(2.9,-6.8)*s2*breeze.y+vec2(4.7,-1.6)*s3*breeze.z;
        d+=vec2(3.5,2.1)*s4*trailing.x-vec2(.1,3.5)*s5*breeze.x;
        d*=pin;
        sheen=.014*(s1*breeze.z+s2*breeze.y+s4*trailing.x)*pin;
    } else if(p.x>1865.){
        float pin=S(1932.,2135.,p.x)*S(1268.,1078.,p.y);
        float tip=S(2040.,2520.,p.x);
        float wave=mix(breeze.x,breeze.y,tip);
        float far=mix(trailing.x,trailing.z,tip);
        float s1=lobe(p,vec2(2131.,275.),vec2(223.,105.),.10);
        float s2=lobe(p,vec2(2432.,172.),vec2(265.,108.),-.84);
        float s3=lobe(p,vec2(2212.,490.),vec2(234.,115.),-.35);
        float s4=lobe(p,vec2(2334.,610.),vec2(255.,87.),-.52);
        float s5=lobe(p,vec2(2241.,867.),vec2(297.,119.),.18);
        float s6=lobe(p,vec2(2367.,1086.),vec2(177.,95.),-.63);
        float wisp=lobe(p,vec2(2071.,357.),vec2(106.,56.),-.30);
        d+=vec2(2.3,-6.1)*s1*wave+vec2(3.3,-5.3)*s2*breeze.z;
        d+=vec2(1.7,-5.5)*s3*trailing.x+vec2(3.8,6.45)*s4*far;
        d+=vec2(.94,5.64)*s5*trailing.y+vec2(4.8,3.84)*s6*trailing.z;
        d+=vec2(1.3,-5.94)*wisp*breeze.z;
        d*=pin;
        sheen=.016*(s1*wave+s2*breeze.z+s4*far-s5*trailing.y)*pin;
    }
    if(dot(d,d)<1.e-5)return base;
    vec3 c=original(p-d);
    c+=vec3(.92,.8,.64)*sheen*S(.42,.95,c.g);
    return c;
}
