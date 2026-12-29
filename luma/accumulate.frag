#version 430
in vec2 uv;
out vec4 frag;
uniform sampler2D textureIn;
uniform float gain;
void main(){
    frag=texture(textureIn,uv)*gain;
}
