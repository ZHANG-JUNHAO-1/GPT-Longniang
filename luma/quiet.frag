#version 430
#include shared.glsl
uniform sampler2D plate;
uniform vec4 pose,vowel;
uniform vec3 expr;
uniform vec2 lid;
in vec2 uv;
out vec4 frag;
vec3 original(vec2 p){return textureLod(plate,p/resolution,0.).rgb;}
#include articulation.glsl
#include afterglow.glsl
void main(){
    vec2 p=uv*resolution;
    vec3 c=original(p);
    if(T<11.6 && expr.z>4. && expr.z<90. && abs(p.x-pose.x)<95. && abs(p.y-pose.y)<90.)
        c=speak(p,c);
    if(T>11.60)c=wake(p,c,T-11.6);
    frag=vec4(c,1.);
}
