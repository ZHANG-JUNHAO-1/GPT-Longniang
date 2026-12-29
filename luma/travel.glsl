// Light moves from the water into her gaze and from her palms to the wings.
// Global time is continuous across all motion sources.
#include through.glsl
vec3 changes(vec3 c,vec2 p){
    if(T<4.586){
        float morning=S(2.608,3.76,T);
        float strength=S(2.93,3.34,T)*S(3.852,3.576,T);
        vec3 daylight=mix(vec3(1.,.989,.991),vec3(1.),S(3.88,4.54,T));
        c*=mix(vec3(.585,.604,.769),daylight,morning);
        // A pinprick of light in each iris before we pull back.
        vec2 pupils[2]=vec2[2](highlights.xy,highlights.zw);
        for(int k=0;k<2;k++){
            vec2 r=p-pupils[k];
            float strength2=g(T-3.542-.058*float(k),.078);
            vec3 gleam0=star4(r,.044+.042*strength2,.041*sin(6.*T+float(k)));
            c+=strength*(gleam0*(.12+.32*strength2)+.092*lavender*gc(r,.043)
                +.051*gold*strength2*g(r.y,.002)*g(r.x,.108));
        }
        if(T<3.405)c+=threadLight(p);
    }
    if(T>3.9&&T<7.99){
        // This light is tracked in the actual footage, not on the lens.
        float beat=g(T-5.434,.162)+1.1*g(T-7.381,.119);
        float cosT=cos(T*7.1);
        float v=shine*(.65+.08*cosT+.17*beat);
        vec3 point=star4(p-source,.143+.061*beat,.112*cos(T*2.37));
        c+=v*(point+.397*lens(p,source,.39)+peach*.092*gc(p-source,.24));
    }
    if(T>6.94&&T<9.46){
        float burst=g(T-7.543,.17);
        c+=.101*peach*g(p.y-.433+.14*p.x,.023)*g(p.x,.502)*burst;
        c+=.024*pearl*gc(p-vec2(.0,.44),.454)*burst;
        c+=reprise(p,S(7.093,8.77,T))*S(9.12,8.41,T);
    }
    if(T>8.67){
        float f=S(9.48,9.96,T);
        c+=.049*vec3(.97,.55,.6)*gc(p-vec2(.59,.691),.419)*g(T-9.49,.321)*S(9.965,9.592,T);
        c+=f*shine*star4(p-source,.128,.128*sin(3.*T));
        c+=f*shine*.41*lens(p,source,.469);
        c+=.23*prism(p,9.953,vec2(-.27,.63),1.3);
    }
    return c;
}
