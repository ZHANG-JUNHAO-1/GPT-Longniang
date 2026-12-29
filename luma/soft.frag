#version 430
uniform sampler2D src;
uniform int first;
in vec2 uv;
out vec4 frag;
vec3 sampleAt(vec2 x){
    vec3 c=texture(src,x).rgb;
    if(first==1){
        float m=max(c.x,max(c.y,c.z));
        return c*smoothstep(.37,1.41,m)*min(1.,6.9/(.001+m));
    }
    return c;
}
void main(){
    vec2 o=1./vec2(textureSize(src,0));
    vec2 a=vec2(1.,1.)*o;
    vec2 b=vec2(-1.,1.)*o;
    vec2 x=vec2(2.*o.x,0.), y=vec2(0.,2.*o.y);
    vec3 c=.125*(sampleAt(uv+a)+sampleAt(uv-a)+sampleAt(uv+b)+sampleAt(uv-b)+sampleAt(uv));
    c+=.0625*(sampleAt(uv+x)+sampleAt(uv-x)+sampleAt(uv+y)+sampleAt(uv-y));
    c+=.03125*(sampleAt(uv+a*2.)+sampleAt(uv-a*2.)+sampleAt(uv+b*2.)+sampleAt(uv-b*2.));
    frag=vec4(c,1.);
}
