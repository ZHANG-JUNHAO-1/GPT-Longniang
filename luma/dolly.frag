#version 430
#include shared.glsl
uniform sampler2D animation;
uniform float phase,zoom;
uniform vec2 anchor;
uniform int relight;
in vec2 uv;
out vec4 frag;
#include fill.glsl
void main(){
    vec2 coords=anchor+(uv-anchor)/zoom;
    vec3 c=texture(animation,coords).rgb;
    if(relight==1&&phase<.5)c=sqrt(max(morningLight(coords,c*c),vec3(0.)));
    frag=vec4(clamp(c,0.,1.),1.);
}
