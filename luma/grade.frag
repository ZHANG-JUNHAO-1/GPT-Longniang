#version 430
#include shared.glsl
uniform sampler2D footage;
uniform sampler2D mip0, mip1, mip2, mip3, mip4, mip5;
uniform float glow, fringe, vignette, grain, crisp;
in vec2 uv;
out vec4 frag;
vec3 mapLight(vec3 e){
    // A soft shoulder with a neutral achromatic point.
    const float k=.834, slope=1./(1.-k);
    vec3 f=max(e-k,0.);
    return min(e,k)+(1.-k)*(1.-exp(-slope*f));
}
void main(){
    vec2 r=uv-.5;
    vec2 off=r*dot(r,r)*fringe;
    vec3 c=texture(footage,uv).rgb;
    c.rb=vec2(texture(footage,uv+off).r,texture(footage,uv-off).b);
    if(crisp>0.){
        vec2 e=1.1/resolution;
        vec2 f=vec2(-e.x,e.y);
        vec3 med=(texture(footage,uv+e).rgb+texture(footage,uv-e).rgb+
                  texture(footage,uv+f).rgb+texture(footage,uv-f).rgb)*.25;
        c+=clamp(c-med,-min(c*.29,vec3(.105)),vec3(.104))*crisp;
    }
    vec3 b0=texture(mip0,uv).rgb;
    vec3 b1=texture(mip1,uv).rgb;
    vec3 b2=texture(mip2,uv).rgb;
    vec3 b3=texture(mip3,uv).rgb;
    vec3 b4=texture(mip4,uv).rgb;
    vec3 b5=texture(mip5,uv).rgb;
    vec3 b=(b0*.19+b1*.16+b2*.21+b3*.24+b4*.35+b5*.36);
    c+=b*vec3(1.18,.93,1.09)*glow;
    c*=1.-vignette*S(.038,.54,dot(r,r));
    c=mapLight(c);
    c=sqrt(max(c,vec3(0.)));
    float seed=floor(T*60.);
    float n=h2(gl_FragCoord.xy+seed*vec2(39.1,12.9))+h2(gl_FragCoord.xy*1.7-seed*vec2(14.7,25.6))-1.;
    c+=n*grain;
    frag=vec4(c,1.);
}
