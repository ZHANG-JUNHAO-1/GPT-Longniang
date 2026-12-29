#version 430
#include shared.glsl
uniform sampler2D plate,handField;
uniform vec2 lid;
uniform vec4 breath;
uniform int hand;
in vec2 uv;
in vec4 fabric;
out vec4 frag;
// 9-tap bicubic reconstruction for subpixel motion. The plate and eye
// artwork always come straight from the original lossless greeting take.
vec3 texel(vec2 p){
    return textureLod(plate,p/resolution,0.).rgb;
}
vec3 original(vec2 p){
    vec2 pc=floor(p-.5)+.5;
    vec2 f=p-pc;
    vec2 a=f*(-.5+f*(1.-.5*f));
    vec2 b=1.+f*f*(-2.5+1.5*f);
    vec2 c=f*(.5+f*(2.-1.5*f));
    vec2 d=f*f*(-.5+.5*f);
    vec2 ab=b+c;
    vec2 h=pc+c/ab;
    vec2 lo=pc-1.,hi=pc+2.;
    vec3 center=texel(h);
    vec3 row0=texel(lo)*a.x+texel(vec2(h.x,lo.y))*ab.x+texel(vec2(hi.x,lo.y))*d.x;
    vec3 row1=texel(vec2(lo.x,h.y))*a.x+center*ab.x+texel(vec2(hi.x,h.y))*d.x;
    vec3 row2=texel(vec2(lo.x,hi.y))*a.x+texel(vec2(h.x,hi.y))*ab.x+texel(hi)*d.x;
    return clamp(row0*a.y+row1*ab.y+row2*d.y,0.,1.);
}
#include afterglow.glsl
vec3 measureSurface(vec2 p){
    return textureLod(handField,(p-vec2(175.,860.))/vec2(760.,530.),0.).rgb;
}
vec3 beneathHand(vec2 p,vec3 col){
    if(p.x<180. || p.x>914. || p.y<894. || p.y>1372.)return col;
    vec3 edge=measureSurface(p);
    float d=edge.x;
    if(d>8. || d< -24.)return col;
    vec2 n=edge.yz;
    vec2 v=p+(7.35-d)*n;
    vec2 across=vec2(n.y,-n.x);
    vec3 c=texel(v);
    // Continue the folds and far sky toward the former contour. The visible
    // strip is at most a few pixels, subsequent finger paint is opaque.
    float gap=clamp(.25*(2.-d),0.,3.1);
    vec3 far=texel(v+4.7*n);
    vec3 sample1=texel(v+3.3*n+2.6*across);
    vec3 sample2=texel(v+3.3*n-2.6*across);
    float filterWidth=S(0.,-8.,d);
    vec3 under=mix(c,(c*2.+sample1+sample2)*.25,filterWidth*.67)
               +clamp(c-far,vec3(-.014),vec3(.014))*min(gap,1.3);
    float trim=S(348.,394.,p.x)*S(447.,424.,p.x)*S(1206.,1232.,p.y);
    vec2 continuing=p+vec2(-1.81,1.)*max(.0,9.-d)*.898;
    under=mix(under,original(continuing),trim);
    return mix(col,under,clamp(S(7.8,3.8,d)*S(.0,.168,max(breath.y,breath.w)),0.,1.));
}
void main(){
    vec2 p=uv;
    if(hand==1){
        vec3 edge=measureSurface(p);
        if(edge.x>5.45)discard;
        float alpha=S(5.3,1.34,edge.x);
        vec3 c=original(p);
        // Warm bounce from the palm changes by less than one code value.
        c+=vec3(.81,.72,.61)*fabric.y*gc(p-vec2(581.,1117.),259.);
        frag=vec4(c*alpha,alpha);
        return;
    }
    vec3 c=original(p);
    c=beneathHand(p,c);
    c=wake(p,c,T-11.6);
    c+=vec3(.98,.916,.962)*(fabric.x+fabric.y)*S(.24,.90,c.g);
    frag=vec4(c,1.);
}
