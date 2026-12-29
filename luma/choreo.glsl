// Motion layers for the character and title.
if(flock==10){
    // Flecks close to the lens and farther away in the air, with natural parallax.
    float z=.51+1.41*j.z;
    float c0=S(.14,.79,abs(z-1.13));
    float f0=fract(k.x-.057*T+.124*sin(.87*T+4.*m.y));
    float f1=fract(j.x+T*(.034+.07*m.x)/z+.058*sin(1.19*T+41.*k.z));
    pos=vec2((f1-.5)*2.18,f0*1.31-.16);
    float a=.00178+.0036*sq(k.y)+.031*c0*c0*pow(m.z,3.);
    size=vec2(a/z);
    float mask=S(.16,.421,abs(pos.x))+S(.17,.358,abs(pos.y-.401));
    power=pulse*(.048+.51*pow(j.y,2.2))/(1.+11.*c0)*sat(mask+.12);
    light=mix(mix(rose,pearl,m.y),lavender,.47*k.x);
    angle=m.x*1.105-.42;
    focus=c0;
    kind=c0>.35?3.:(m.z>.71?1.:0.);
}
if(flock==11){
    // Light lifting away from the hands.
    float dt=fract(T*(1.04+.62*m.x)-k.x);
    float theta=TAU*j.y+1.21*dt;
    float r=(.026+.149*m.z)*dt;
    vec2 d=vec2(cos(theta)*r+dt*dt*.055,-dt*(.085+.298*m.y)+.012*sin(theta));
    pos=source+d;
    power=S(.0,.218,dt)*S(1.,.267,dt)*pulse*(.27+1.24*k.z);
    light=mix(peach,pearl,k.y);
    kind=j.x>.73?1.:0.;
    angle=.15*(k.z-.5);
    size=vec2(.0025+.0042*j.z*j.z);
}
if(flock==12){
    // Splinters of light carried on the pressure front from the wing stroke.
    float dt=max(.0,T-7.51-.35*k.x);
    float a=TAU*j.y;
    float z=1.44-.25*j.z-(.075+.41*k.y)*dt;
    float velocity=.446+1.16*j.x;
    float r=.143*dt+velocity*(1.-exp(-1.78*dt))*.39;
    float h=.306-.037*dt+.032*sin(3.52*dt+k.y*19.);
    vec2 direction=vec2(cos(a),.67*sin(a));
    pos=r*direction/max(.11,z)+vec2(0.,h);
    float safe=sat(S(.069,.233,abs(pos.x))+S(.051,.147,abs(pos.y-.142)));
    size=vec2(.0025+.004*pow(k.z,3.9),.0018+.0021*m.z)/max(z,.32);
    light=mix(mix(lavender,pearl,j.x),gold,m.x);
    angle=a;
    power=S(.0,.082,dt)*S(1.31+.77*k.y,.19,dt)*safe*(.25+1.7*m.z)*pulse;
    kind=m.z>.87?1.:0.;
}
if(flock==13){
    // Thin folded petals in three-dimensional gusts from the front edge of both wings.
    float side=j.x>.53?1.:-1.;
    float dt=T-7.59-.91*pow(k.y,1.47);
    float x0=side*(.13+.352*m.x);
    float z0=.84+.76*j.z;
    float z=z0-dt*(.225+.267*k.x);
    float safez=max(z,.107);
    float wind=sin(2.41*dt+TAU*j.y);
    float y=.871-.36*k.x-(.304+.47*m.y)*dt+.157*dt*dt+.046*wind;
    float x=x0+side*(.141+.14*m.z)*dt+.179*sin(1.69*dt+TAU*k.z);
    pos=vec2(x,y-.5)/safez+vec2(0.,.5);
    angle=side*(-.861+j.y*.796+dt*(1.+2.*m.z)+.337*wind);
    float turn=.23+.74*abs(sin(T*(2.67+1.96*j.z)+k.x*21.));
    focus=smoothstep(.23,.84,abs(z-1.13));
    float w=.0073+.012*pow(m.x,3.);
    size=w*vec2(1.12,.49*turn)/safez*(1.+.46*focus);
    light=mix(vec3(.84,.526,1.),vec3(1.,.79,.677),m.z);
    float safe=sat(S(.112,.259,abs(pos.x))+S(.049,.22,abs(pos.y-.155)));
    float shade=S(.0,.26,dt)*S(.127,.57,z)*safe*S(10.33,9.816,T);
    power=shade*(.89+turn*.29)*(.81-.43*focus);
    alpha=shade*(.718-.44*focus);
    kind=2.;
}
if(flock==14){
    // Light fragments dissolve off the palms just before the return to night.
    float dt=T-(11.25+.252*k.x);
    float a=j.y*TAU;
    float z=.7+.58*k.z-.613*dt;
    vec2 unit=vec2(cos(a),sin(a));
    pos=source+unit*(.005+max(0.,dt)*(.21+.816*sq(m.z)))/max(.16,z)+vec2(.217,-.136)*dt;
    size=vec2(.0019+.0062*sq(m.y))/max(.19,z);
    angle=.41*(j.x-.5);
    light=mix(peach,pearl,m.x);
    power=(.32+2.*k.y)*S(.002,.13,dt)*S(.622,.202,dt)*pulse;
    kind=k.y>.85?1.:0.;
}
