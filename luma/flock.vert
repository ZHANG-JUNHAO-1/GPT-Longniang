#version 430
#include shared.glsl
#include lake.glsl
#include stamp.glsl
uniform int flock;
uniform float amount,localTime;
uniform vec2 source;
out vec2 local;
flat out vec4 tone;
flat out vec4 art;
void main(){
    camera(T);
    float i=float(gl_InstanceID);
    vec3 j=h3(31.1+i*1.054);
    vec3 k=h3(i+396.74);
    vec3 m=h3(i*3.14+612.41);
    local=vec2(gl_VertexID&1,(gl_VertexID>>1)&1)*2.-1.;
    vec2 pos=vec2(0.);
    vec2 size=vec2(.01);
    vec3 light=mix(peach,pearl,k.r);
    float power=0.,angle=0.,alpha=0.,kind=0.,focus=0.;
    float pulse=.69+.31*cos(j.x*8.+T*(3.+5.*m.x));
    if(flock==0){
        // Sparks left behind the light's flight path; they inherit a little of its velocity.
        float spawn=.073+.94*pow(j.x,.74);
        float life=.25+.58*m.y;
        float dt=max(T-spawn,0.);
        float v=dt/life;
        float z=.025*dt*(k.z-.5);
        float x=drift(spawn)+(.11+.1*spawn)*(j.y-.5)*dt+.004*sin(21.*dt+j.z*8.)*dt;
        float y=dropHeight(spawn)-(.114+.197*sq(spawn))*(j.z-.35)*dt-.047*dt*dt;
        pos=projectPt(vec3(x,max(.0,y),z));
        power=S(0.,.022,v)*S(1.,.02,v)*S(.0,.044,y);
        size=vec2((.00185+.0058*pow(k.x,3.9))*1.11/D);
        kind=m.x>.86?1.:0.;
        angle=.27*(j.y-.5);
        power*=(.58+2.4*m.z)*pulse;
        light=mix(mix(peach,gold,k.x),lavender,S(.84,1.,k.y));
    }else if(flock==1){
        // Sixteen jets, each evolving into individual drops under gravity and air drag.
        float spoke=floor(i/20.);
        vec3 ra=h3(spoke+871.3);
        float a=TAU*(spoke+.46*ra.y)/16.+.19*(j.y-.5);
        float speed=(.27+.62*ra.y)*(.59+.41*k.x);
        float g=4.13;
        float dt=max(0.,age-.022*j.z-.035*k.y);
        float v0=(.61+.93*ra.z)*(.48+.58*j.x);
        float y=dt*(v0-.5*g*dt)+.001;
        float r=.017+speed*dt/(1.+.38*dt);
        vec3 point=vec3(r*cos(a),y,r*sin(a));
        pos=projectPt(point);
        vec2 vel=projectPt(point+vec3(speed*cos(a),v0-g*dt,speed*sin(a))*.015)-pos;
        angle=atan(vel.y,vel.x);
        float bokeh=smoothstep(.03,.31,abs(point.z));
        float rad=(.00145+.0056*pow(k.z,4.))*(1.+bokeh*1.2)/(D+point.z);
        size=vec2(rad+.31*length(vel),rad);
        float cohere=1.-bokeh*.51;
        power=(.54+2.68*m.z)*S(0.,.016,dt)*S(.0,.04,y)*cohere;
        light=mix(mix(lavender,cyan,.36),pearl,k.x);
        kind=4.;
        focus=bokeh;
    }else if(flock==2){
        // A second, lighter spray rises above the water.
        float t=age-(.12+.53*sq(k.z));
        float dt=max(t,0.);
        float phase=j.y*TAU;
        float r=dt*(.31+1.1*j.z);
        float a=phase+dt*(.36+m.x*.53);
        vec3 point=vec3(cos(a)*r,dt*(.11+.62*k.x+.16*dt),sin(a)*r*.7+.048);
        pos=projectPt(point);
        float z=D+point.z;
        float bokeh=S(.22,.05,z);
        size=vec2(min(.038,(.002+.0053*pow(j.x,4.))/(max(.15,z))));
        light=mix(mix(rose,pearl,m.z),gold,k.y);
        power=S(.002,.239,dt)*(1.-bokeh)*(.19+2.1*m.z)*pulse*S(.1,.41,z)*S(1.3,.63,dt);
        angle=(k.z-.5)*.8;
        kind=m.y>.78?1.:0.;
    }else if(flock==3){
        // Floating points occupy several planes with different circle-of-confusion radii.
        float d=j.z*1.72+.55;
        float z=d-.25*T;
        vec3 b=vec3((j.x-.5)*2.85+.075*sin(m.z*77.+T*.74)+T*.016,
                   .01+k.y*.76+.115*T*k.x+sin(T*1.16+41.*k.z)*.039,z-D);
        pos=projectPt(b);
        float coc=S(.19,.75,abs(z-D));
        size=vec2((.0022+.007*m.y*m.y+.016*coc*coc)/max(z,.22));
        power=(.05+.28*sq(k.x))*(1.-.88*coc)*S(.035,.33,z)*pulse;
        light=mix(lavender,peach,m.y);
        focus=coc;
        kind=3.;
    }
    if(flock==7){
        float a=j.x*TAU;
        float t=T-chime;
        float time=max(.0,t+.117-.2*m.z);
        float z=.62+m.x*1.26;
        float r=(.063+.32*j.y+.17*k.y)*(1.-exp(-3.7*time))/z;
        pos=vec2(iconX,.5)+r*vec2(cos(a+.42*time),sin(a+.24*time))+vec2(.13,-.036)*time;
        float safe=S(.10,.169,abs(pos.y-.5))+S(.256,.359,abs(pos.x));
        power=S(.021,.157,time)*S(.72+.72*j.z,.26,time)*(.26+.93*pulse)*sat(safe);
        light=mix(lavender,pearl,k.y);
        size=vec2((.001+.0049*pow(k.z,3.))/z);
        angle=k.y*.14-.21;
        kind=k.x>.91?1.:0.;
    }
    if(flock==8){
        float ageCurve=.744*j.y;
        float dt=T-chime+.055-ageCurve;
        vec2 at=flarePath(chime-.055+ageCurve);
        vec2 v=flarePath(chime-.055+ageCurve+.01)-at;
        pos=at+v*3.89*dt+vec2(j.x-.57,j.z-.54)*(.004+dt*.193)+vec2(.0,.011*dt*dt);
        size=vec2(.0014+.0053*pow(k.z,3.));
        power=S(.001,.041,dt)*S(.26+.57*m.z,.022,dt)*(.37+1.4*k.y)*S(.73,.36,ageCurve);
        light=mix(peach,pearl,m.y);
        angle=.48*(m.y-.5);
        kind=k.x>.84?1.:0.;
    }
    if(flock==9){
        float t=T-chime;
        float z=.44+1.62*j.x;
        float s=1.+.045*t;
        vec2 v=vec2((j.y-.5)*2.14,j.z-.5);
        v+=vec2(.010*t+.011*sin(1.32*t+41.*k.x),-.014*t-.036*t*k.y)/z;
        pos=v*s+vec2(0.,.5);
        float safe=S(.147,.29,length(v*vec2(.49,1.)));
        float focus0=sq(S(.21,.77,abs(z-1.)));
        size=vec2((.0023+.006*pow(k.y,3.)+.012*focus0*sq(m.y))/z);
        power=pulse*(.044+.793*sq(m.x))*safe/(1.+12.*focus0);
        light=mix(lavender,gold,k.z);
        angle=.039+.23*(m.y-.5);
        kind=focus0>.15?3.:(k.z>.64?1.:0.);
        focus=focus0;
    }
    #include choreo.glsl
    if(power*amount<=.001||size.x<=.00001||size.y<=.00001){gl_Position=vec4(-2.,-2.,-2.,1.);return;}
    vec2 adjusted=pos+rot(size*local,angle);
    gl_Position=vec4(adjusted.x*2./A,adjusted.y*2.-1.,0.,1.);
    tone=vec4(light*power,alpha)*amount;
    art=vec4(kind,focus,k.x,m.z);
}
