const vec2 desktopSize=vec2(1808.,1017.);
uniform sampler2D cursor,screen;
float pxUI(){return 1017./resolution.y;}
float rectDistance(vec2 p,vec2 halfsize,float radius) {
    vec2 q=abs(p)-halfsize+radius;
    return length(max(q,0.))+min(0.,max(q.x,q.y))-radius;
}
float outline(float d) {
    return 1.-smoothstep(-.65*pxUI(),.65*pxUI(),d);
}
// All UI textures are premultiplied for clean subpixel text and edges.
vec4 layer(sampler2D img, vec2 q,vec2 wh){
    vec2 v=q/wh;
    if(min(v.x,v.y)<0.||max(v.x,v.y)>1.)return vec4(0.);
    vec2 natural=vec2(textureSize(img,0));
    vec2 stepv=pxUI()/wh;
    vec2 off=stepv*.222;
    float level=max(0.,log2(stepv.y*natural.y*.459));
    vec2 diag=off*vec2(-1.,1.);
    vec4 color=textureLod(img,v+off,level)+textureLod(img,v-off,level)
              +textureLod(img,v+diag,level)+textureLod(img,v-diag,level);
    return .25*color;
}
vec3 over(vec3 back,vec4 front){return back*(1.-front.a)+front.rgb;}
float soft(float t){return t*t*t*(10.+t*(6.*t-15.));}
float paced(float a,float b,float t){return soft(sat((t-a)/(b-a)));}
float glide(float t){return t*t*(3.-2.*t);}
float landing(float s){
    return 1.-pow(1.-s,3.8);
}
vec2 handmove(vec2 a,vec2 b,vec2 c,vec2 d,float t){
    vec2 u=mix(a,b,t),v=mix(b,c,t),w=mix(c,d,t);
    return mix(mix(u,v,t),mix(v,w,t),t);
}
vec3 arrowPointer(vec3 c,vec2 p,vec2 pos,float opacity,float scale){
    vec2 pt=(p-pos)/scale+vec2(6.,5.);
    vec4 ico=layer(cursor,pt,vec2(32.,36.));
    return over(c,ico*opacity);
}
