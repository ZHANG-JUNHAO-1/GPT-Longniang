#version 430
#include shared.glsl
// Skin the original color pass in perspective, in two passes for the
// body and the foreshortened hand. All points are in optical camera space.
uniform mat4 headM,claspM,thoraxM,otherM,upperM,foreM,handM,fingerM;
uniform vec4 breath;
uniform vec2 lightTravel;
uniform int hand;
uniform vec4 grid;
out vec2 uv;
out vec4 fabric;
const float focalLength=2680.;
const vec2 principal=vec2(1280.,720.);
vec3 camera(vec2 p,float z){return vec3((p-principal)*z/focalLength,z);}
vec3 pose(mat4 M,vec3 v){return (M*vec4(v,1.)).xyz;}
float dome(vec2 x,vec2 center,vec2 extent){
    vec2 p=(x-center)/extent;
    return exp(-dot(p,p));
}
vec3 forePart(vec2 p){
    // Thumb, pad, and curled tips sit at different distances from camera.
    float x=p.x,y=p.y;
    float digits=S(1012.,1153.,y)*S(658.,470.,x+.09*(y-1125.));
    float z=1475.+236.*S(267.,947.,x)-87.*digits+
        23.*S(1120.,1280.,y)+37.*S(760.,889.,x);
    vec3 rest=camera(p,z);
    vec3 limb=mix(pose(handM,rest),pose(fingerM,rest),digits);
    limb=mix(limb,pose(foreM,rest),.39*S(766.,910.,x));
    fabric=vec4(0.,.0023*breath.w,0.,0.);
    return limb;
}
vec3 standing(vec2 p){
    float x=p.x,y=p.y;
    float V=breath.x;
    // Lower ribs move a little toward camera. The collar and shoulder blades
    // rotate independently on the thorax. Embroidery rides with the fabric.
    float ribSide=(x-1724.-.18*(y-1100.))/436.;
    float ribH=S(839.,1127.,y)*S(1584.,1363.,y);
    float torso=S(685.,903.,y)*S(930.,1390.,x)*S(2270.,1985.,x);
    float radius=sqrt(max(.0,1.-min(1.,ribSide*ribSide)));
    float convex=radius*(.51+.49*exp(-sq((y-1200.)/280.)));
    float birth=V*convex*torso*ribH;
    float zWall=2632.-(190.+155.*ribH)*convex;
    vec3 wall=camera(p,zWall);
    vec3 live=wall+vec3(2.91*ribSide,-1.73,-4.1)*birth;
    vec3 chest=mix(pose(claspM,wall),pose(thoraxM,live),S(883.,1122.,y));
    vec3 moved=chest;
    float z=zWall;
    float far=S(1910.,2147.,x+.09*(1085.-y));
    float zFar=2652.-57.*S(990.,1280.,y);
    moved=mix(moved,pose(otherM,camera(p,zFar)),far);
    z=mix(z,zFar,far);
    // A very short upper arm in projection, then the forearm in deep
    // perspective. The cuff rides the far end of the radius and ulna.
    float near=1.-S(1260.,1445.,x-.14*(y-923.));
    float toElbow=S(940.,1240.,y-.36*(x-1132.));
    float toCuff=S(1180.,866.,x+.06*(y-1167.));
    float distance=mix(2680.,2160.,toElbow);
    distance=mix(distance,1720.,toCuff);
    vec3 arm=camera(p,distance);
    vec3 sleeve=mix(pose(upperM,arm),pose(foreM,arm),toCuff);
    float fold=S(1017.,1291.,y)*S(750.,1127.,x)*S(1420.,1215.,x);
    sleeve+=vec3(.61*(breath.z-breath.x),-.65*(breath.z-breath.y),-.33*V)*fold;
    moved=mix(moved,sleeve,near);
    z=mix(z,distance,near);
    // Camera-facing curved head with the exposed face supported rigidly
    // from the neck. The loose locks have their own delayed wind pass.
    float mask=S(835.,1098.,x)*S(2330.,2054.,x);
    float collarLine=805.+27.*S(1311.,1625.,x);
    float front=S(collarLine+70.,collarLine-28.,y);
    float curls=S(1022.,744.,y)*.67;
    float hairline=max(mask*front,
                       max(curls*S(765.,1115.,x)*S(2597.,1957.,x),
                           .68*S(1087.,1331.,x)*S(1564.,1399.,x)*S(1034.,747.,y)));
    float domeZ=dome(p,vec2(1507.,548.),vec2(402.,429.));
    float hairZ=2580.-249.*domeZ;
    vec3 head=pose(headM,camera(p,hairZ));
    moved=mix(moved,head,hairline);
    z=mix(z,hairZ,hairline);
    // Weights pin the sky, wing, and base of the dress. No camera shake.
    float leftEdge=1008.-63.*S(480.,907.,y);
    float upper=S(leftEdge-124.,leftEdge+62.,x)*S(2410.,2104.,x);
    float onSleeve=S(1011.,1133.,y)*S(694.,825.,x);
    float armline=1081.-.29*(x-703.);
    armline=min(armline,1344.-.49*(x-239.));
    float cloth=S(armline-40.,armline+32.,y)*S(711.,936.,x)*S(2457.,2178.,x);
    float below=S(1440.,1307.,y)*S(2364.,2091.,x)*max(cloth,onSleeve);
    float character=max(below,upper*S(1450.,1314.,y));
    character=max(character,.47*S(1198.,1369.,y)*S(221.,530.,x)*S(930.,631.,x)*S(1440.,1351.,y));
    float keepStar=1.-S(55.,137.,length((p-vec2(676.,924.))*vec2(1.10,.85)));
    vec3 rest=camera(p,z);
    vec3 result=mix(rest,moved,character);
    result.xy+=lightTravel*(result.z/focalLength)*keepStar;
    // Small change of diffuse and specular response across the material,
    // keyed to the chest normals rather than the brightness of the image.
    float sheen=birth*(.0038-.0031*ribSide)+V*torso*.0022;
    fabric=vec4(sheen*character,fold*.0018*breath.y,character,keepStar);
    return result;
}
void main(){
    int id=gl_VertexID;
    vec2 xy=vec2(id%int(grid.z),id/int(grid.z))*grid.w+grid.xy;
    uv=xy;
    vec3 q=hand==1?forePart(xy):standing(xy);
    gl_Position=vec4(2.*focalLength*q.xy/resolution,0.,q.z);
}
