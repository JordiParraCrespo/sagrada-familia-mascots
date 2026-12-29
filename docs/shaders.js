// GLSL used by every surface. All colours the page shows are display-referred: the photographs are already graded.
export const COUNT = matchMedia('(pointer: coarse)').matches ? 4 : 6; // photographs blended at a time
const each = (f, n = COUNT) => Array.from({length: n}, (_, i) => f(i)).join('\n');

const HEAD = `precision highp float;precision highp int;precision highp sampler2D;precision highp sampler3D;precision highp sampler2DShadow;\n`;

// The grain of a camera's sensor: different from pixel to pixel without any pattern, and a little soft, because each pixel borrows from its neighbours when the picture is put together
const GRAIN = `float speck(uvec2 p,uint k){uint h=p.x*1973u+p.y*9277u+k*26699u;h=(h^61u)^(h>>16);h*=9u;h^=h>>4;h*=668265261u;h^=h>>15;return float(h&65535u)/65535.-.5;}
float specks(float seed){uvec2 p=uvec2(gl_FragCoord.xy);uint k=uint(max(seed,0.));return 1.085*(speck(p,k)+.55*(speck(p+uvec2(1u,0u),k)+speck(p+uvec2(0u,1u),k))+.30*speck(p+uvec2(1u,1u),k));}\n`;

// exposure of the current view, the print curve of the stills, and a trace of film grain
// Looking towards the sun, its light also scatters in the lens and eats into the edges of whatever stands before it.
// uGlare: where the sun is, as the camera sees it, and how much of it is not hidden; uLens: middle of the picture and focal length in pixels;
// uEdge: middle of the screen and one over the square of the way to its corners, towards which a lens lets through less light
const FILM = GRAIN + `uniform float uGain,uSeed,uOpen;uniform vec4 uGlare;uniform vec3 uLens;uniform vec4 uEdge;
float sunny=0.; // stone that lies in the sun: dark as it may be with soot, it is no shade. (Its light is known from corner to corner of a face only: what is darker than soot in the sun is a shadow all the same)
vec3 film(vec3 c){c=1.-pow(max(1.-c,0.),vec3(uGain));if(uSeed<0.)return c;
  vec2 m=gl_FragCoord.xy-uEdge.xy;float dim=.22*pow(min(dot(m,m)*uEdge.z,1.),1.1);c*=(1.-dim)/(1.-dim*c); // less light, not less colour: the tone curve undone, darkened, and laid on again
  if(uGlare.w>.002){float a=degrees(acos(clamp(dot(normalize(vec3(gl_FragCoord.xy-uLens.xy,uLens.z)),uGlare.xyz),-1.,1.)));c=1.-(1.-c)*(1.-uGlare.w*vec3(1.,.955,.87)*(.52*exp(-a*.40)+.20*exp(-a*.11)));}
  c=mix(c,c*c*(3.-2.*c),.10+uEdge.w);c=mix(vec3(dot(c,vec3(.25,.65,.10))),c,1.05);
  // open shade is lit by the blue sky; the brightest things reach the white of the paper
  float l=dot(c,vec3(.25,.65,.10));float leafy=smoothstep(.10,.28,(c.g-c.b)/max(l,.05))*smoothstep(.90,1.,c.g/max(c.r,.01)),sun=sunny*smoothstep(.11,.25,l);c+=smoothstep(0.,.16,l)*(1.-smoothstep(.26,.62,l))*(1.-smoothstep(-.05,.10,c.b-c.r))*0.35*(1.-.9*max(leafy,sun))*vec3(-.022,.010,.062);c*=1.+.075*smoothstep(.55,.95,l);
  // and what is stone there loses the brown of the evening sun; plush and paint, which are far more colourful, keep theirs
  l=dot(c,vec3(.25,.65,.10));float hi=max(c.r,max(c.g,c.b)),pale=1.-min(c.r,min(c.g,c.b))/max(hi,.004);c=mix(c,l*vec3(1.08,.985,.90),.62*(1.-.85*sun)*smoothstep(.60,.44,pale)*smoothstep(.10,.24,pale)*smoothstep(.0,.05,l)*(1.-smoothstep(.20,.42,l))*step(c.b,c.g)*step(c.g,c.r));
  // deep shade is opened up, as the picture processor of a camera does, and it is never quite black; on phones all at once, elsewhere most of it follows when the picture is developed. uOpen: further still where one looks down into the streets
  l=dot(c,vec3(.25,.65,.10));float later=step(999.,uSeed);c=c*(1.+(mix(.42,.20,later)+uOpen)*exp(-7.*l)*mix(vec3(.96,1.,1.10),vec3(1.03,1.,.92),leafy))+(mix(.75,.40,later)+uOpen)*vec3(.010,.013,.019)*exp(-14.*l);l=dot(c,vec3(.25,.65,.10));
  if(uSeed>999.)return sun>0.?clamp(mix(vec3(l),c,1.+.42*sun*smoothstep(.42,.26,l)),0.,1.):c; // (when the picture is developed, dark places are made cooler, being mostly shade: soot in the sun gets that back beforehand.) The grain comes last, on top of the finished picture
  return c+specks(uSeed)*.022*(1.-abs(c.g*2.-1.)*.55);}\n`;

// Vertex stage. Positions arrive as 16-bit fractions of a box; modelMatrix scales them back to metres.
export const VERT = HEAD + `
in vec4 position; in vec4 tone;
uniform mat4 modelMatrix, viewMatrix, projectionMatrix; uniform float uBare;
// Smoothed edges: the middle of a pixel can lie outside the face it shows, for a far roof seen edge-on by hundreds of metres.
// What is looked up at a place is therefore taken from the covered part (centroid); only the slope of the face comes from vW
out vec3 vW; centroid out vec3 vC, vR, vAlb; centroid out vec2 vVis;
invariant gl_Position; // the depth pass and the colours must agree to the last bit
#ifdef BONES
in vec4 nrm; uniform sampler2D tBone; uniform float uRest; centroid out vec3 vN;
flat out vec4 vLid; out float vEye; flat out float vFelt,vShine; // how far the lid is closed and the way to the fur beside the eye; height within the eye
uniform sampler2D tTurn; uniform vec3 uSun; out vec3 vPile,vPileN; flat out vec4 vPileSun; // place, direction and light as the plush of this part sees them, in the mascot's own units; and its size
vec3 back(vec4 q,vec3 v){return v-2.*cross(q.xyz,q.w*v-cross(q.xyz,v));}
#endif
#ifdef SMOOTH
in vec4 nrm; centroid out vec3 vN; out float vGround,vFold; uniform float uTime,uRest,uClip; uniform vec3 uSun,cameraPosition;
// the folds of the flag on the raft: how far the cloth stands out, and its slope along and up, at the moment t (0: when the photographs were taken)
vec4 fold(vec2 a,float t){
  float g=t>0.?1.+.30*sin(t*.53)*sin(t*.21):1.,x=7.6*a.x+2.6*a.y+.5-5.6*t,y=17.*a.x-6.*a.y-10.7*t,u=.17*g*sin(x)+.055*sin(y);
  return vec4(u*a.x,u+a.x*(1.292*g*cos(x)+.935*cos(y)),a.x*(.442*g*cos(x)-.33*cos(y)),.045*a.x*sin(x+1.1));
}
#endif
#ifdef BLOCK
in vec4 inst; // x, y, angle, sun bit
out float vHouse;
#endif
#ifdef BONES
uniform float uFoc;uniform vec3 cameraPosition;
#ifdef FUZZ
uniform float uShell;out float vS,vThin;flat out float vLock;out vec4 vTo; // the way to the viewer as this part sees it, and a number of the mascot's own
#else
out float vRope;flat out float vBar;
#endif
#endif
vec3 lin(vec3 c){return mix(c/12.92,pow((c+.055)/1.055,vec3(2.4)),step(.04045,c));}
vec3 unit(vec3 v){return v/max(length(v),1e-6);} // a few corners have no direction: normalize() would be undefined there
void main(){
  vec3 p=(modelMatrix*vec4(position.xyz,1.)).xyz,q=p;
  float pk=floor(tone.a*255.+.5);
#ifdef SMOOTH
  vN=nrm.xyz;vGround=mod(floor(tone.b*255.+.5),2.);vFold=1.;
  if(uRest<.5&&p.z>2.9&&p.z<4.27&&p.y<-175.66&&p.y>-176.25&&p.x>-.46&&p.x<.86){ // the flag flies in the wind, and light and shade run along it with the folds
    const vec3 along=vec3(.995,.0998,0.),out_=vec3(-.0998,.995,0.);float s=(1.-sqrt(1.-.52*clamp((p.x+.4568)/1.4428,0.,.87)))/.26;vec2 a=vec2(s,(p.z-3.2+.22*s*s+.03*sin(6.*s))/.92);a.y-=.049*s*sin(7.6*s+2.6*a.y+1.6);
    float k=1.45*(1.-.26*s);vec4 f0=fold(a,0.),f1=fold(a,uTime);vec3 n0=normalize(along*f0.y/k+vec3(0.,0.,f0.z/.92)-out_),n1=normalize(along*f1.y/k+vec3(0.,0.,f1.z/.92)-out_);
    q+=out_*(f1.x-f0.x);q.z+=f1.w-f0.w;vFold=(.3+max(dot(n1,uSun),0.))/(.3+max(dot(n0,uSun),0.));if(dot(n0,vN)<0.)n1=-n1;vN=n1;
  }
  // the mirror picture of the pond is taken from under the water: the bank seen from below is out of its way, or waves close to the edge would show its darkness instead of the sky
  if(uClip>-1e8&&vGround>.5){vec3 g=vN.z<0.?-vN:vN;if(g.z>.9||dot(g,cameraPosition-q)<0.)q.z=uClip-1.;}
#endif
#ifdef BONES
  vN=unit(nrm.xyz);
  int b=int(position.w*65535.+.5);
  bvec3 mark=equal(mod(floor(tone.rgb*255.+.5),4.),vec3(2.,1.,3.));vFelt=all(mark)?1.:0.;vShine=all(equal(mod(floor(tone.rgb*255.+.5),4.),vec3(1.,3.,2.)))?1.:0.;vLid=vec4(0.);vEye=0.;
  vPile=vPileN=vec3(0.);vPileSun=vec4(0.);
  vec4 own=vec4(0.,0.,0.,1.);vec3 home=vec3(0.);
  if(vFelt>.5){ivec2 i=ivec2(b%256*2,b/256);vec4 t=own=texelFetch(tTurn,i,0),o=texelFetch(tTurn,i+ivec2(1,0),0);float z=o.w;home=o.xyz;vPile=back(t,p-o.xyz)/z;vPileN=back(t,vN);vPileSun=vec4(back(t,uSun),z);}
  if(vFelt>.5){p+=vN*.085*nrm.w;q=p;} // the pile of the plush is as good as solid that far out from the cloth
  if(b>3&&(b-4)%8==5&&uRest<.5){vLid=texelFetch(tBone,ivec2((b-4)/8,textureSize(tBone,0).y-1),0);vLid.yzw*=sign(nrm.w);vEye=(abs(nrm.w)-.1)/.9;}
  if(b>0&&uRest<.5){ivec2 t=ivec2((b%256)*3,b/256);vec4 r0=texelFetch(tBone,t,0),r1=texelFetch(tBone,t+ivec2(1,0),0),r2=texelFetch(tBone,t+ivec2(2,0),0);
    vec4 h=vec4(p,1.);q=vec3(dot(r0,h),dot(r1,h),dot(r2,h));vN=unit(vec3(dot(r0.xyz,vN),dot(r1.xyz,vN),dot(r2.xyz,vN)));
#ifdef FUZZ
    vec3 to=cameraPosition-q;vTo.xyz=back(own,r0.xyz*to.x+r1.xyz*to.y+r2.xyz*to.z);
  }else vTo.xyz=back(own,cameraPosition-q);vTo.w=fract(float((b-4)/8)*.618);
#else
  }
#endif
#ifndef FUZZ
  // a rope, pipe or bar thinner than a pixel would break up into dashes: it is drawn a pixel wide instead, and see-through to the same degree
  vRope=1.;vBar=0.;if(b<4&&nrm.w>0.){vBar=nrm.w*.1016;if(uRest<.5){float r=nrm.w*.1016,w=max(r,.6*distance(q,cameraPosition)/uFoc);q+=vN*(w-r)*1.1;vRope=r/w;}}
#endif
#endif
#ifdef BLOCK
  float c=cos(inst.z),s=sin(inst.z);p=q=vec3(p.x*c-p.y*s+inst.x,p.x*s+p.y*c+inst.y,p.z);
  int bits=int(pk);vVis=vec2(float(bits>>4)/15.,float((bits>>int(inst.w+.5))&1));vHouse=mod(floor(tone.b*255.+.5),2.);
#else
  vVis=vec2(floor(pk/8.)/31.,mod(pk,8.)/7.);
#endif
#if !defined(BLOCK)&&!defined(BONES)
  // what lies about on the scaffolds and in the yard is not in the photographs of the carver, the beam and the crown: left out wherever those are in use
  if(uBare>.5&&abs(p.x+28.)<70.&&abs(p.y+10.)<57.&&p.z<186.&&all(equal(mod(floor(tone.rgb*255.+.5),4.),vec3(3.,3.,0.)))){gl_Position=vec4(0.,0.,-9.,1.);return;}
#endif
#ifdef FUZZ
  // the tips of the pile: the felt again, a little further out, drawn only where that is large enough to be seen
  // from further away single tufts melt into locks, and it is these that make an outline shaggy: each step twice as coarse, one number for the whole mascot
  float tuft=.036*nrm.w*uFoc/max(distance(home,cameraPosition),1.);vLock=tuft>2.6?1.:tuft>1.3?2.:tuft>.5?4.:1.;
  float up=uShell*nrm.w*(vLock>3.?2.2:vLock>1.?1.6:1.),px=up*uFoc/distance(q,cameraPosition);vS=nrm.w;vThin=smoothstep(.35,.6,px);
  if(px<(uShell>.03?1.2:.15)||nrm.w<=0.||vFelt<.5){gl_Position=vec4(0.,0.,-9.,1.);return;}
  q+=vN*up;
#endif
  vW=vC=q;vR=p;vAlb=lin(tone.rgb);
  gl_Position=projectionMatrix*viewMatrix*vec4(q,1.);
}`;

export const DEPTH_FRAG = HEAD + 'out vec4 o;void main(){o=vec4(1.);}';

const CURVE = '6.861'; // x/(1+x) with x = CURVE * light follows the tone curve of the stills to within a hundredth
// Daylight without photographs: baked sky and sun visibility, measured sky colours, haze and Blender's tone curve
// No lawn in a park is one even green: there are dry and trodden places, lush hollows, and clover. Only what is green already is changed. c: as the tone curve leaves it
const TURF = `float knot(vec2 i){return fract(sin(dot(i,vec2(127.1,311.7)))*43758.5453);}
float patchy(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(knot(i),knot(i+vec2(1.,0.)),f.x),mix(knot(i+vec2(0.,1.)),knot(i+vec2(1.,1.)),f.x),f.y);}
vec3 turf(vec3 c,vec2 p,float near){ // near: 1 where a tuft is several pixels wide, 0 where it is lost in one
  vec3 x=min(c,.985);x/=1.-x;float k=smoothstep(1.18,1.05,x.r/max(x.g,1e-4))*smoothstep(.66,.48,x.b/max(x.g,1e-4));if(k<.01)return c;
  vec2 q=mat2(.8,.6,-.6,.8)*p;float v=(patchy(q*.105)+.55*patchy(q*.29+7.)+.3*patchy(q*.83+3.))/1.85,dry=smoothstep(.52,.74,v),lush=smoothstep(.47,.25,v),clover=smoothstep(.62,.76,.68*patchy(q*1.6+11.)+.32*patchy(q*4.7));
  float tuft=(.55*patchy(q*2.9+5.)+.45*patchy(q*6.7+9.)-.5)*2.*near,bare=smoothstep(.73,.86,v+.16*(patchy(q*3.7+2.)-.5)+.08*(patchy(q*11.)-.5)*near)*.85;
  x*=mix(vec3(1.),mix(vec3(1.),vec3(1.52,1.22,1.04),dry)*mix(vec3(1.),vec3(.72,.86,.62),lush)*mix(vec3(1.),vec3(.76,.90,.72),clover*(1.-.7*dry))*(1.+vec3(.26,.22,.20)*tuft),k);
  x=mix(x,(.55*dot(x,vec3(.25,.65,.10))+.45*x.g)*vec3(1.42,1.00,.56),bare*k);return x/(1.+x);}\n`;
// leaves of the plane trees on the lawn: a few to the square metre where the wind has left them, fewer elsewhere; blades stand up through them
const FALLEN = `vec3 fallen(vec3 c,vec2 p){
  vec3 x=min(c,.985);x/=1.-x;float k=smoothstep(1.24,1.08,x.r/max(x.g,1e-4))*smoothstep(.70,.50,x.b/max(x.g,1e-4));if(k<.01)return c;
  vec2 a=dFdx(p),b=dFdy(p);float px=max(length(a),length(b)),drift=.10+.52*smoothstep(.40,.72,patchy(p*.31+21.));if(px>.35)return c;float y=dot(x,vec3(.25,.65,.10));
  for(int i=0;i<3;i++){
    float s=i<1?.47:i<2?.61:.83;vec2 g=p/s+float(i)*17.3,n=floor(g);float h=knot(n+3.1),e=knot(n+9.7);if(knot(n)>drift)continue;
    vec2 d=(g-n-vec2(.22+.56*h,.22+.56*e))*s;float t=e*6.283,R=.048+.034*knot(n+5.3);mat2 M=mat2(cos(t),sin(t),-sin(t),cos(t));vec2 S=vec2(1.25,1.),A=M*a*S,B=M*b*S;d=M*d*S;
    float r=length(d),o=atan(d.y,d.x),l=R*(.66+.24*cos(o*5.)+.10*cos(o*2.+h*6.));if(r>R*1.15+px)continue;
    vec2 u=d/max(r,1e-4);float w=max(.7*(abs(dot(u,A))+abs(dot(u,B))),.003),m=smoothstep(w,-w,r-l)*min(1.,2.2*R/px);m*=.35+.65*smoothstep(.30,.62,patchy(p*vec2(95.,41.)));
    vec3 z=mix(mix(vec3(4.6,3.05,1.25),vec3(2.5,1.40,.62),smoothstep(.2,.8,h)),vec3(4.7,3.7,1.00),step(.80,e))*(.82+.36*smoothstep(-R,R,d.y))*(1.-.25*smoothstep(.006,.0,abs(d.y)));x=mix(x,z*max(y,.02),m*k);
  }
  return x/(1.+x);}\n`;
export const LIGHT = `
uniform vec3 uSH[9],uSun,uSunE;uniform float uBeta,uExp,uClear,uFacing;uniform sampler2D tAir;uniform sampler3D tTone;
vec3 sky(vec3 n){return max(uSH[0]+uSH[1]*n.y+uSH[2]*n.z+uSH[3]*n.x+uSH[4]*n.x*n.y+uSH[5]*n.y*n.z+uSH[6]*(3.*n.z*n.z-1.)+uSH[7]*n.x*n.z+uSH[8]*(n.x*n.x-n.y*n.y),0.);}
vec3 graded(vec3 l){vec3 t=(log2(max(l*uExp,1e-6))+12.)/19.;return textureLod(tTone,clamp((1.+t*63.)/64.,0.,1.)*(32./33.)+.5/33.,0.).rgb;}
vec3 air(vec3 d){return textureLod(tAir,vec2(atan(d.y,d.x)/6.2831853,.25),0.).rgb;}
float thin(float D){return 1.-uClear*(1.-smoothstep(500.,1100.,D));} // the haze slider: the pictures from the air were developed with half of the near veil taken out, and what the page draws itself must match (patina.clear)
float veiled(float D){return 1.-uClear*(1.-.30*uFacing)*(1.-smoothstep(500.,1100.,D));} // what the viewer sees of it: towards the sun more of the veil stays, glowing; but what stands close by keeps its depth
vec3 hazed(vec3 l,vec3 w){vec3 d=w-cameraPosition;float D=length(d);float f=1.-exp(-D*exp(-max(w.z,0.)/420.)*uBeta);return l*(1.-f)+air(d)*f*veiled(D);}
// Clouds as in this sky shade a third of the land. Their shadows lie over the quarters further off and over the hills: there the sun is gone, and what is left is the even light of the sky
float nimbus(vec2 i){return fract(sin(dot(i,vec2(127.1,311.7)))*43758.5453);}
float puff(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(nimbus(i),nimbus(i+vec2(1.,0.)),f.x),mix(nimbus(i+vec2(0.,1.)),nimbus(i+vec2(1.,1.)),f.x),f.y);}
vec3 clouded(vec3 c,vec3 w,vec3 d){
  float r=length(w.xy);if(r<700.)return c;
  vec2 h=normalize(uSun.xy),p=w.xy-uSun.xy/uSun.z*max(w.z,0.);p=vec2(dot(p,h)*.6,h.x*p.y-h.y*p.x); // the sun is low: the shadows are drawn out along its light
  float s=smoothstep(.53,.64,.56*puff(p/980.+17.39)+.27*puff(mat2(.8,.6,-.6,.8)*p/370.+1.7)+.17*puff(mat2(.36,.93,-.93,.36)*p/140.))*smoothstep(700.,1200.,r);if(s<.01)return c;
  float D=length(d),t=exp(-D*exp(-max(w.z,0.)/420.)*uBeta);vec3 a=${CURVE}*air(d)*(1.-t)*veiled(D),x=min(c,.985);x/=1.-x;x=max(x-a,x*.15)/t;
  float y=max(dot(x,vec3(.25,.65,.10)),1e-3),q=y<.3?y*.88:.264*pow(y/.3,.60);x*=mix(vec3(1.),vec3(.92,.99,1.13)*q/y,s);x=x*t+a*(1.-.12*s);return x/(1.+x); // white walls stay whiter than red roofs
}
// the winter air over the city and the sea: what lies kilometres away fades into the colour of the sky just above the horizon (second row of tAir)
// On the landward side the last houses dissolve in the haze that lies on the plain, and the hills rise out of it
// The sea keeps its own colour out to the horizon and ends there in a soft line, darker than the sky above it; wind draws long bands across it
vec3 distant(vec3 c,vec3 w){vec3 d=w-cameraPosition;
  if(w.x<-2700.&&w.z<-1.){float L=length(d);vec3 x=min(c,.985);x/=1.-x;x*=1.+(.030*sin(w.x*.0021+1.7*sin(w.y*.00052))+.022*sin(w.x*.0057+2.3*sin(w.y*.00031+w.x*.0007)))*exp(-L/9000.);
    x=mix(x,textureLod(tAir,vec2(atan(d.y,d.x)/6.2831853,.75),0.).rgb,.40*smoothstep(9000.,46000.,L));return x/(1.+x);}
  float e=max(length(d)-450.,0.)*1.40e-4*exp(-max(w.z,0.)/300.);
  e+=.46*smoothstep(1500.,5700.,length(w.xy)*(1.+.10*sin(w.x*.0011+1.7*sin(w.y*.0008))))*smoothstep(-2700.,-1300.,w.x)*exp(-max(w.z,0.)/55.);c=clouded(c,w,d);float f=1.-exp(-e-e*e);if(f<.004)return c;
  vec3 x=min(c,.985);x=mix(x/(1.-x),textureLod(tAir,vec2(atan(d.y,d.x)/6.2831853,.75),0.).rgb,f);return x/(1.+x);}
float gloss=0.; // paint and metal also mirror a little of the sky, whatever their own colour
// orange cloth in full sun is not bleached to pink: the photographs are finished the same way (felt.py)
vec3 rich(vec3 c){const vec3 Y=vec3(.25,.65,.10);float l=dot(c,Y),h=smoothstep(.42,.78,l);c=(l+(c-l)*(1.+.34*h))*(1.-.12*h);float r=max(c.r-c.b,.02),y=dot(c,Y);c.g=min(c.b+mix((c.g-c.b)/r,.31,.45)*r,.84*c.r);c.b=min(c.b,.70*c.r);c=min(c*(y/max(dot(c,Y),.01)),1.);
  // in full sun the pile stays as deep an orange as in the photographs: the light worked out here bleaches it to salmon
  float b=c.b/max(c.r,.02),t=(c.g-c.b)/max(c.r-c.b,.02);b=mix(b,min(b,.32+.2*max(b-.32,0.)),smoothstep(.38,.52,l));return c.r*vec3(1.,b+t*(1.-b),b);}
// paint, varnish and dyed cloth have the strength of colour they have in the photographs; white, grey, black and brown stay as they are
vec3 paint(vec3 c){float M=max(c.r,max(c.g,c.b)),m=min(c.r,min(c.g,c.b)),q=c.g/max(c.r,.02),s=(M-m)/max(M,.02),k=c.b>c.r?.30:mix(mix(.27,.14,smoothstep(.55,.75,q)),-.18,smoothstep(.88,.96,q));return max(M-(M-c)*(1.+k*smoothstep(.45,.70,M)*smoothstep(.30,.46,s)*(1.-.6*smoothstep(.62,.72,s))),0.);}
vec3 daylight(vec3 alb,vec3 n,vec2 vis,vec3 w){
  // light from the ground and the walls around: a few hundredths of the sun, less in deep hollows (measured in the photographs)
  // light that has found its way into a hollow has bounced off its walls, and has their colour
  vec3 own=alb/max(max(alb.r,max(alb.g,alb.b)),.02);
  vec3 e=sky(n)*vis.x+uSunE*(max(dot(n,uSun),0.)*vis.y+(.022+.03*(1.-exp(-vis.x/.06)))*mix(own,vec3(1.),smoothstep(.0,.15,vis.x)));
#ifdef BLOCK
  e*=mix(vec3(1.),vec3(.40,.45,.52),smoothstep(.2,.75,-n.z)); // the underside of a cornice or a balcony looks down into a street that lies in the shade
#endif
  return graded(hazed(alb*e+gloss*vis.x*vec3(.009,.014,.030),w));}
`;

// The quarters that climb the foot of the hills. Every house stands in a cell of its own on the slope, in rows one behind the other, and the line of sight is followed back from the ground
// to the first one in its way. Near the plain they stand wall to wall, higher up among gardens and pines, and the last ones are villas in the woods
const SUBURB = `
vec4 lot(vec3 p){vec4 q=fract(p.xyzx*vec4(.1031,.1030,.0973,.1099));q+=dot(q,q.wzxy+33.33);return fract((q.xxyz+q.yzzw)*q.zywx);}
vec3 suburb(vec3 c,vec3 w,vec3 n,float px){
  float r=length(w.xy);if(r<4050.||r>16000.||w.x<-900.||w.z>330.)return c;
  vec3 v=w-cameraPosition;float far=length(v.xy);vec2 d=v.xy/far,rt=vec2(d.y,-d.x);
  float g=-dot(n.xy,d)/max(n.z,.2),G=clamp(g-v.z/far,.05,1.2),L=floor(2.*log2(r/4040.)),R=4040.*exp2(.5*L+.25);
  const float D=36.,B=36.;float k0=floor(r/D);
  for(int j=5;j>=0;j--){
    float k=k0-float(j),back=r-(k+.12+.4*nimbus(vec2(k,L)))*D;if(back<0.)continue;vec2 at=w.xy-d*back;
    float s=atan(at.y,at.x)*R,x=s/B+17.*nimbus(vec2(k,L+3.7)),i=floor(x);vec4 h=lot(vec3(i+400.,k,L+1.)),y=lot(vec3(k,i+90.,L+7.)); // its place is where it stands, not where the line of sight meets the ground behind it
    float up=back*G;if(up>32.)continue;
    float base=w.z-back*g,quarter=puff(vec2(s/430.+L*7.3,base/85.+3.)),high=smoothstep(45.,255.,base+(quarter-.5)*170.),p=.98*pow(1.-high,1.6)+.02*step(base,290.);
    float f=(fract(x)-.5)*B,wide=B*mix(1.,.40,min(1.,1.6*high))*(.70+.30*h.z),mid=(h.w-.5)*(B-wide),tall=mix(16.5,7.,min(1.,1.5*high))*(.66+.68*y.x*y.x);
    // a tree or two before the house
    vec2 t=vec2(f-(y.w-.5)*B*.9,up-3.6)/vec2(3.6+2.6*h.y,4.2);if(dot(t,t)<1.&&h.y<.30+.6*high)return daylight(vec3(.040,.055,.021)*(.7+.6*y.y),normalize(vec3(-d*.55+rt*t.x*.6,.75+.3*t.y)),vec2(.55,.75),w);
    if(y.y>p||abs(f-mid)>.5*wide||up>tall)continue;
    float a=y.z<.36?0.:y.z<.56?1.:y.z<.72?2.:y.z<.88?3.:4.,o=.25+1.05*h.z,cut=cos(o)/(cos(o)+.75*sin(o)),q=(mid+.5*wide-f)/wide; // seen at an angle, a house shows two of its sides; q runs from left to right
    vec3 al=a<.5?vec3(.58,.51,.41):a<1.5?vec3(.64,.62,.57):a<2.5?vec3(.40,.24,.17):a<3.5?vec3(.50,.41,.30):vec3(.41,.40,.39);
    bool right=q>1.-cut;vec3 m=vec3(right?-d*cos(o)+rt*sin(o):-d*sin(o)-rt*cos(o),0.);
    float win=step(.34,fract(up/3.1+.1))*step(.42,fract(f/3.3+h.y));al*=1.-.62*mix(win,.38,smoothstep(.9,2.4,px));
    if(high>.25&&y.w<.55&&up>tall-2.6){al=vec3(.40,.20,.12);m=normalize(m+vec3(0.,0.,1.1));} // tiled roof of a villa
    return daylight(al*(.85+.3*h.w),m,vec2(mix(.22,.62,smoothstep(0.,14.,up)),smoothstep(1.,7.,up+20.*high)),w);
  }
  return c;}
`;

// Projects the chosen photographs onto the surface point r (where it was when the pictures were taken)
const photo = n => `
#ifndef SOFT
#define SOFT 0.
#endif
#ifdef BLOCK
#define STREAK 1.
#else
#define STREAK 1.6
#endif
#ifdef BONES
#define DRAWN 1.4
#else
#define DRAWN .8
#endif
${each(i => `uniform sampler2D tP${i};uniform sampler2DShadow tD${i};`, n)}
// how far to trust a photograph is kept in its transparency, in the upper half of the range: browsers may multiply the colours by it on their way here, and with little trust nothing would be left of them
float trust(float a){return max(a*2.007874-1.007874,0.);}
uniform mat4 mP[${COUNT}];uniform vec4 pP[${COUNT}];uniform vec4 qP[${COUNT}];uniform float uFoc;
vec3 acc;float sw,sure,fine; // colour, weight, how far to trust it, and photo pixels per screen pixel (log2)
#ifdef OUTLINES
float bar=0.,thick=0.,held; // 1 for a thin bar or rope, and its radius; and how far a photograph from this very spot shows it in front of something it knows
vec4 dusk; // the colours round a place that no photograph sees
vec4 second; // and the second choice: photographs in which something that moves stood right beside this place
#endif
#ifdef STRETCH
float stretch;
#endif
#ifdef CLEAR
// a photograph shows the haze between its own position and this place. Take that away and put in the haze between here and the viewer
vec4 veil;float murk; // the viewer's haze: its light, and what it lets through; how dense it is at this height
vec3 cleared(vec3 c,vec3 d,float L){
  float t=exp(-L*murk),k=veil.w/t;vec3 x=min(c,.985);x/=1.-x;
  x=max(x*k+${CURVE}*(veil.rgb-air(-d)*(1.-t)*thin(L)*k),x*.12);return x/(1.+x);
}
#endif
// an enlarged photograph stays crisp when each point is taken from sixteen pixels instead of four: a cubic curve through them, with five samples (the corners hardly count)
vec3 crisp(sampler2D t,vec2 u){
  vec2 z=vec2(textureSize(t,0)),p=u*z,m=floor(p-.5)+.5,f=p-m,g=1.-f,a=-.75*f*g*g,d=-.75*f*f*g,c=(1.25*g-2.25)*g*g+1.,b=(1.25*f-2.25)*f*f+1.,k=b+c;
  vec2 A=(m-1.)/z,K=(m+c/k)/z,D=(m+2.)/z;vec4 w=vec4(k.x*a.y,a.x*k.y,d.x*k.y,k.x*d.y);
  return(textureLod(t,vec2(K.x,A.y),0.).rgb*w.x+textureLod(t,vec2(A.x,K.y),0.).rgb*w.y+textureLod(t,vec2(D.x,K.y),0.).rgb*w.z+textureLod(t,vec2(K.x,D.y),0.).rgb*w.w+textureLod(t,K,0.).rgb*(k.x*k.y))/(w.x+w.y+w.z+w.w+k.x*k.y);
}
// how much a photograph counts. On plush the best one gives nearly all of the colour: two of them laid over each other would show every curl twice, like brush strokes
float rank(float crispness,float pen){float k=pen*pen;k=crispness/(k*k+1e-6);
#ifdef BONES
  if(vFelt>.5)k*=k*sqrt(k);
#endif
  return k;}
void shot(sampler2D tc,sampler2DShadow td,mat4 M,vec4 P,vec4 Q,vec3 r,vec3 n,vec3 v,float lc){
  if(P.w<=0.)return;
  vec3 d=P.xyz-r;float L=length(d);d/=L;float cs=dot(n,d),ct=abs(cs);
  vec4 h=M*vec4(r+d*(.05+L*.0024/max(ct,.15)),1.),g=M*vec4(r,1.);if(g.w<=max(.1,Q.w))return;
  vec3 s=h.xyz/h.w*.5+.5;vec2 uv=g.xy/g.w*.5+.5;vec2 e=min(uv,1.-uv);float b=min(e.x,e.y);if(b<=0.)return;
  float res=log2((Q.x/L)/(uFoc/lc));if(res<-3.)return;     // photo pixels per screen pixel; stretched too far, a photograph is only a blur
  // from the very spot where it was taken a photograph is right everywhere; from elsewhere only where it saw the surface itself
  float here=1.-smoothstep(.0015,.010,length(r+v*lc-P.xyz)*Q.z);
  // a photograph that saw the surface much more edge-on than the viewer does is a smear: any squarer one is better
  float q=ct/max(dot(n,v),.02),face=mix(smoothstep(.10,.65,q),1.,here),side=1.;
#ifdef OUTLINES
  side=mix(smoothstep(-.10,-.02,cs),1.,here); // the far side of a solid thing
#endif
  if(face*side<=0.)return;
  float turn=acos(clamp(dot(v,d),-1.,1.)); // between the viewer's line of sight and the camera's: where the two agree, as they do far away, a flat angle does no harm
  float pen=turn+.10*clamp(-res-.3,0.,4.)+.45*(1.-smoothstep(.04,.34,ct))*smoothstep(0.,.06,turn)+Q.y,crispness=exp2(3.*clamp(res,-3.,1.5)),little=1.;
  // the photographs come in the order of how well they suit the view: once a place is known, those that could hardly change its colour are not even looked at
  if(sure>.99){little=smoothstep(.01,.03,P.w*rank(crispness,pen)/sw);if(little<=0.)return;}
  float vis=textureLod(td,s,0.),zf=s.z;vec2 G=vec2(0.);
#ifdef BLOCK
  // houses are made of flat faces, so it is known exactly how deep each pixel of the depth map has to lie. A margin wide enough for walls seen nearly edge-on would print a parapet on the wall behind it
  if(here<=0.&&ct>.01){
    vec3 t=normalize(cross(n,abs(n.z)<.8?vec3(0.,0.,1.):vec3(1.,0.,0.)));vec4 a=M*vec4(t,0.),b=M*vec4(cross(n,t),0.),k=M*vec4(r+d*(.12+L*.0009),1.);vec3 p=a.xyz*g.w-g.xyz*a.w,q=b.xyz*g.w-g.xyz*b.w;
    G=vec2(p.z*q.y-q.z*p.y,p.x*q.z-q.x*p.z)/(p.x*q.y-p.y*q.x);zf=k.z/k.w*.5+.5;
    vec2 z=vec2(textureSize(td,0)),m=uv*z-.5,f=fract(m);m=floor(m)+.5;vis=0.;for(int j=0;j<4;j++){vec2 o=vec2(j&1,j>>1),u=(m+o)/z,w=mix(1.-f,f,o);vis+=w.x*w.y*textureLod(td,vec3(u,zf+dot(G,u-uv)),0.);}
  }
#endif
#ifdef OUTLINES
  // a crack between two outlines, thinner than the photograph's pixels: right beside it the photograph shows this very surface
  if(vis<=0.&&here>0.){
    vec4 k=M*vec4(r-d*(.12+L*.003/max(ct,.15)),1.);float zb=k.z/k.w*.5+.5;vec2 z=1.5/vec2(textureSize(td,0)),at=uv;
    for(int j=0;j<4;j++){vec2 u=uv+vec2((j&1)*2-1,(j>>1)*2-1)*z;float a=textureLod(td,vec3(u,s.z),0.)*(1.-textureLod(td,vec3(u,zb),0.));if(a>vis){vis=a;at=u;}}
    uv=at;
  }
  // far slivers of stone that no depth map is fine enough for: from the very spot the photograph is right all the same. From elsewhere it at least tells how bright it is thereabouts
  float last=0.;
  if(vis<=0.&&L>14.){
    last=here;
    if(last<=0.){ // only if what stands in its way lies right beside this place: something far in front says nothing about it
      vec4 j=M*vec4(r+d*(L*.08+.5),1.);if(textureLod(td,vec3(uv,j.z/j.w*.5+.5),0.)<=0.)return;
      float k=exp2(20.*(dot(v,d)-1.));dusk+=vec4(textureLod(tc,uv,max(res,0.)+4.).rgb,1.)*(k*P.w);return;
    }
    vis=1.;
  }
#endif
  if(vis<=0.)return;
  // where the photograph saw the surface more edge-on than the viewer does, each of its pixels is drawn out into a streak. That is lost sharpness like any other: it is read coarser, until its pixels are as wide
  // as they are long, and the page's own grain and pile come in
  float drawn=max(-log2(max(q,.05))-DRAWN,0.)*(1.-here),free=smoothstep(.25,.95,vis),lod=max(max(res-.5,0.),drawn)+SOFT,keep=here;
#ifdef OUTLINES
  // even from that very spot not beside something near the camera that stood well in front of this surface: a mascot has moved since, and its old outline would stay behind
  if(here>0.){vec4 j=M*vec4(P.xyz-d*min(L*.988-.5,14.),1.);keep*=smoothstep(.98,.999,textureLod(td,j.xyz/j.w*.5+.5,0.));free=max(free,keep);}
  if(keep<1.){
    vec4 k=M*vec4(r-d*(G==vec2(0.)?.12+L*.003/max(ct,.15):.15+L*.0012),1.);float zb=k.z/k.w*.5+.5;
    if(vis<1.||textureLod(td,vec3(uv,zb),0.)>0.){ // an outline runs between the photograph's pixels here: only those that show this very surface lend their colour
      vec2 z=vec2(textureSize(td,0)),m=uv*z-.5,f=fract(m),at=vec2(0.);m=floor(m)+.5;float W=0.;vec3 no=vec3(0.);
      for(int j=0;j<4;j++){vec2 o=vec2(j&1,j>>1),u=(m+o)/z,a=mix(1.-f,f,o);float e=dot(G,u-uv),y=textureLod(td,vec3(u,zf+e),0.)*(1.-textureLod(td,vec3(u,zb+e),0.)),w=a.x*a.y*y;at+=u*w;W+=w;no+=vec3(u,1.)*(1.-y);}
      if(W>.01){
        at/=W;if(no.z>.5){vec2 a=at+(at-no.xy/no.z)*.9;float e=dot(G,a-uv);if(textureLod(td,vec3(a,zf+e),0.)*(1.-textureLod(td,vec3(a,zb+e),0.))>.7)at=a;} // a step further in: the colour of what lies beyond an outline reaches a little over it
        uv=mix(at,uv,keep);free=mix(smoothstep(.01,.12,W),free,keep);lod*=keep;} // ropes and wires are thinner than a pixel; they keep whatever the photograph shows there
    }
  }
#endif
  if(Q.w>0.)free*=smoothstep(Q.w,Q.w*1.08,g.w); // background only: everything nearer was left out of the picture
#ifdef BACKED
  vec4 bk=M*vec4(r-d*(BACKED),1.);free*=1.-smoothstep(.2,.7,textureLod(td,bk.xyz/bk.w*.5+.5,0.)); // a point in the air has a colour only if something lies close behind it
#endif
  if(free<=0.)return;
  vec4 c=textureLod(tc,uv,lod);c.a=trust(c.a);
#ifdef OUTLINES
  // .03 marks the ring beside something that moves: known, but only a second choice, and so is every place that such a pixel touches
  float ring=0.;
  if(c.a<.9){
    ivec2 t=textureSize(tc,0)-1,m=ivec2(floor(uv*vec2(t+1)-.5));float e=1.,g=0.;for(int j=0;j<4;j++){float a=trust(texelFetch(tc,clamp(m+ivec2(j&1,j>>1),ivec2(0),t),0).a);e=min(e,a);g=max(g,a);}
    if(g<.012&&L<40.)return; // nothing here that the photograph could vouch for: a rope too thin for it, or something that stands elsewhere by now
    if(e<.05){ring=1.-here;c.a=here;} // from its own spot it is the first choice even so: glass and glazed tiles look different from everywhere else, and another photograph's colour drew a pale line round the figure
  }
#define EDGE keep*(1.-bar) // against the sky the photograph holds no colour of its own for a thin bar
#else
#define EDGE keep
#endif
  float seen=free*side*smoothstep(-3.,-2.1,res)*mix(smoothstep(.45,.9,c.a),smoothstep(.01,.06,c.a),EDGE);
#ifdef OUTLINES
  float slim=thick>0.?smoothstep(3.6,4.4,2.*thick*Q.x/L):1.;seen*=slim; // only three pixels across a rope: they show its dark and its bright side in turns, and it would look like a dashed line
#endif
  float conf=seen*face;
  float on=P.w*smoothstep(0.,mix(.05,.003,here),b);pen+=.5*(1.-conf);float w=on*conf*little*rank(crispness,pen); // between photographs from nearly the same direction the finer one wins
#ifdef OUTLINES
  w*=mix(mix(.02,1.,smoothstep(.90,.97,c.a)),1.,keep); // beside an outline any other photograph that sees the place clearly is better
  if(last>0.){seen=last*keep;w=on*seen;} // counts only where nothing else is known
  if(ring>0.){float k=slim*on*ring*free*side*face*smoothstep(-3.,-2.1,res)/(pen*pen*pen*pen+1e-3);vec3 q=c.rgb;
#ifdef CLEAR
    q=cleared(q,d,L);
#endif
    second+=vec4(q,1.)*k;}
#endif
  if(lod<=0.&&w>sw*.1)c.rgb=mix(c.rgb,clamp(crisp(tc,uv),0.,1.),free*(1.-smoothstep(0.,.5,res)));
#ifdef CLEAR
  c.rgb=cleared(c.rgb,d,L);
#endif
#ifdef OUTLINES
  held=max(held,conf*on*keep);
#endif
  acc+=c.rgb*w;sw+=w;fine+=(res-drawn)*w;// a face that the photograph saw nearly edge-on is drawn out into streaks, unless the picture has pixels to spare: better none than those
  float plain=1.;
#ifdef BLOCK
  {float has=Q.x/L*ct,needs=uFoc/lc*max(dot(n,v),.02);plain=1.-smoothstep(1.5,2.3,needs/max(has,1e-3))*(1.-smoothstep(.9,1.5,has))*(1.-here);} // pixels for each metre of a front, there and here: with hardly one to a window its floors run together, and the plain windows of the light model look better
#endif
  sure=max(sure,on*seen*plain*mix(smoothstep(.10,.24,q)*smoothstep(-STREAK-1.2,-STREAK,res+log2(max(q,.01))),1.,here));
#ifdef STRETCH
  if(w>0.)stretch=min(stretch,acos(clamp(dot(v,d),-1.,1.))+.12*max(-res,0.)); // how differently the best photograph saw this place
#endif
}
void photos(vec3 r,vec3 n,vec3 v,float lc){acc=vec3(0.);sw=0.;sure=0.;fine=0.;
#ifdef OUTLINES
  held=0.;dusk=second=vec4(0.);
#endif
#ifdef STRETCH
  stretch=9.;
#endif
#ifdef CLEAR
  murk=uBeta*exp(-max(cameraPosition.z-v.z*lc,0.)/420.);veil.w=exp(-lc*murk);veil.rgb=air(-v)*(1.-veil.w)*veiled(lc);
#endif
${each(i => `  shot(tP${i},tD${i},mP[${i}],pP[${i}],qP[${i}],r,n,v,lc);`, n)}
  acc/=max(sw,1e-6);fine/=max(sw,1e-6);sure*=sw/(sw+.008);
#ifdef OUTLINES
  if(second.w>0.&&sure<.99){acc=mix(second.rgb/second.w,acc,sure);sure=max(sure,second.w/(second.w+.05));}
#endif
}`;
export const PHOTO = photo(COUNT);

export const FRAG = HEAD + `#ifdef TOUCH
#define NIGH .28,.55
#else
#define NIGH .03,.11
#endif
#define CLEAR
#define OUTLINES
in vec3 vW;centroid in vec3 vC,vR,vAlb;centroid in vec2 vVis;out vec4 o;
#if defined(BONES)||defined(SMOOTH)
centroid in vec3 vN;
#endif
#ifdef BONES
flat in vec4 vLid;in float vEye;flat in float vFelt,vShine;in float vRope;flat in float vBar;
in vec3 vPile,vPileN;flat in vec4 vPileSun;uniform sampler2D tPlush;uniform float uTime;
// One face of the plush. The sample shows real pile, path traced under light from above, lower left and lower right: how bright each fibre
// is against the average. Any other direction of light lies between the three. y: only what a photograph with pixels this wide leaves out
vec2 nap(vec2 u,vec2 a,vec2 b,vec2 sun,float lit,float wide){
  float l=length(sun);sun/=max(l,1e-3);vec3 w=mix(vec3(1./3.),(1.+2.*vec3(sun.y,dot(sun,vec2(-.866,-.5)),dot(sun,vec2(.866,-.5))))/3.,lit*smoothstep(0.,.35,l));
  float r=dot(textureGrad(tPlush,u,a,b).rgb,w)*4.5;return vec2(r,r/max(dot(textureLod(tPlush,u,wide).rgb,w)*4.5,.2));
}
vec2 plush(vec3 p,vec3 n,vec3 a,vec3 b,vec3 s,float lit,float wide){
  vec3 k=n*n;k*=k;k*=k;k=max(k/(k.x+k.y+k.z)-.04,0.);k/=k.x+k.y+k.z;vec2 o=vec2(0.);p/=3.;a/=3.;b/=3.;vec3 g=sign(n);
  if(k.x>0.)o+=k.x*nap(vec2(p.y*g.x,p.z),vec2(a.y*g.x,a.z),vec2(b.y*g.x,b.z),vec2(s.y*g.x,s.z),lit,wide);
  if(k.y>0.)o+=k.y*nap(vec2(-p.x*g.y,p.z)+.37,vec2(-a.x*g.y,a.z),vec2(-b.x*g.y,b.z),vec2(-s.x*g.y,s.z),lit,wide);
  if(k.z>0.)o+=k.z*nap(p.xy+.71,a.xy,b.xy,s.xy,lit,wide);
  return o;
}
#endif
uniform vec3 cameraPosition;
#ifdef SMOOTH
in float vGround,vFold;uniform sampler2D tFloor,tGround;uniform vec4 uFloor,uGround,uNear,uShore[3];uniform float uPond; // from straight above: the building site, without what stands on it, and all the ground round the church. While the viewer is at the pond, the four trodden places of its shore take the place of the building site: their corners, their size
#define STRETCH
// what is finer than a pixel of the ground picture: a sample of the ground at 2 mm a pixel, against itself at the sharpness of that picture
vec3 stones(vec2 p,vec2 dx,vec2 dy,float kind,float sharp){
  vec2 z=vec2(textureSize(tFloor,0));float A=dot(dx,dx),B=dot(dy,dy),lod=.5*log2(max(max(max(A,B)/64.,min(A,B)),1e-12))+log2(500.);
  vec2 u=(fract(p/1.024)*512.+32.+vec2(576.*kind,0.))/z;
  return mix(textureGrad(tFloor,u,dx*500./z,dy*500./z).rgb/max(textureLod(tFloor,u,sharp).rgb,.05),vec3(1.),smoothstep(sharp-1.2,sharp-.2,lod));
}
#endif
#ifndef BLOCK
float dice(vec3 p){p=fract(p*.3183099+.1);p*=17.;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));}
const mat3 SKEW=mat3(0.,.8,.6,-.8,.36,-.48,-.6,-.48,.64); // turned out of the axes of the walls, or its cells would look like tiles
// smooth noise and its slope
vec4 grain(vec3 x){vec3 p=floor(x),w=fract(x),u=w*w*(3.-2.*w),k=6.*w*(1.-w);vec2 o=vec2(0.,1.);
  float a=dice(p),b=dice(p+o.yxx),c=dice(p+o.xyx),d=dice(p+o.yyx),e=dice(p+o.xxy),f=dice(p+o.yxy),g=dice(p+o.xyy),h=dice(p+o.yyy);
  float q=a-b-c+d,r=a-c-e+g,s=a-b-e+f,t=h-a+b+c-d+e-f-g;
  return vec4(a+(b-a)*u.x+(c-a)*u.y+(e-a)*u.z+q*u.x*u.y+r*u.y*u.z+s*u.z*u.x+t*u.x*u.y*u.z-.5,k*vec3(b-a+q*u.y+s*u.z+t*u.y*u.z,c-a+r*u.z+q*u.x+t*u.z*u.x,e-a+s*u.x+r*u.y+t*u.x*u.y));}
#endif
${FILM}${LIGHT}${PHOTO}
#ifdef SMOOTH
${SUBURB}
#endif
#ifdef SMOOTH
${TURF}${FALLEN}
#endif
#if !defined(BLOCK)&&!defined(TOUCH)
#define BESIDE
// A narrow place that a paw or a tool hides from the photographs: they show the very same face right beside it. Three rings of places on that
// face, the nearest first; what lies further forward or back, or has another colour, is another thing. The colour found, and how sure it is
vec4 beside(sampler2D tc,sampler2DShadow td,mat4 M,vec4 P,vec4 Q,vec3 r,vec3 n,vec3 al,float lc){
  if(P.w<=0.||Q.w>0.)return vec4(0.);
  vec3 d=P.xyz-r;float L=length(d);d/=L;float ct=dot(n,d);if(ct<.1)return vec4(0.);
  vec3 a=normalize(cross(n,abs(n.z)<.8?vec3(0.,0.,1.):vec3(1.,0.,0.))),b=cross(n,a),hue=al/max(al.r+al.g+al.b,1e-3);
  float px=max(L/Q.x,lc/uFoc),lod=max(log2((Q.x/L)/(uFoc/lc))-.5,0.)+1.,slack=L*.0016/max(ct,.2);vec4 s=vec4(0.);
  for(int i=0;i<3;i++){
    float R=px*(i==0?4.:i==1?11.:28.);vec4 t=vec4(0.);
    for(int j=0;j<8;j++){
      float w=float(j)*.7854+float(i)*.39;vec3 u=r+(a*cos(w)+b*sin(w))*R;
      vec4 h=M*vec4(u+d*(.015+R*.10+slack),1.),k=M*vec4(u-d*(.03+R*.15+slack),1.);vec3 q=h.xyz/h.w*.5+.5;
      if(min(min(q.x,q.y),min(1.-q.x,1.-q.y))<=0.)continue;
      float o=textureLod(td,q,0.);if(o<=.4)continue;o*=1.-textureLod(td,vec3(q.xy,k.z/k.w*.5+.5),0.);if(o<=.4)continue;
      vec4 c=textureLod(tc,q.xy,lod);c.a=trust(c.a);vec3 x=min(c.rgb,.985);x/=1.-x;
      t+=vec4(c.rgb,1.)*(o*smoothstep(.5,.9,c.a)*(1.-smoothstep(.14,.26,distance(x/max(x.r+x.g+x.b,1e-3),hue))));
    }
    if(t.w>.01)s+=vec4(t.rgb/t.w,1.)*(min(t.w/2.5,1.)*(i==0?1.:i==1?.92:.75)*(1.-s.w));
    if(s.w>.9)break;
  }
  return s;
}
#endif
#ifdef BLOCK
in float vHouse;uniform sampler2D tShade,tYard;uniform vec4 uShade,uYard; // for every place in the city, up to which height the shadow of the basilica reaches
float sunlit(vec3 w){
  vec2 u=(w.xy-uShade.xy)/uShade.zw;if(min(min(u.x,u.y),min(1.-u.x,1.-u.y))<=0.)return 1.;
  float h=textureLod(tShade,u,0.).r*191.25;return h<1.?1.:smoothstep(-1.5,1.,w.z-h);
}
float hash(vec2 p){return fract(sin(dot(p,vec2(41.3,289.1)))*43758.55);}
float band(float x,float a,float b,float w){return smoothstep(a-w,a+w,x)*(1.-smoothstep(b-w,b+w,x));}
// windows and balconies for house fronts that no photograph shows; the average colour of the wall stays what it was
vec3 house(vec3 a,vec3 w,vec3 n,vec3 dx,vec3 dy){
  float l=max(length(n.xy),1e-3);vec2 u=vec2(-n.y,n.x)/l;float s=dot(w.xy,u)/2.9,f=(w.z-3.95)/3.35;vec2 e=vec2((abs(dot(dx.xy,u))+abs(dot(dy.xy,u)))/2.9,(abs(dx.z)+abs(dy.z))/3.35)*.6;
  float side=floor(dot(w.xy,n.xy)/l/3.7+.304); // tells the walls apart; none of them stands where this number changes, or the draw below would differ from pixel to pixel
  float k=vHouse*smoothstep(.8,.95,l)*(1.-smoothstep(.25,.8,max(e.x,e.y)))*step(.22,hash(vec2(floor(s/5.),side)));if(k<=0.)return a;
  float x=fract(s),y=fract(f),h=hash(vec2(floor(s),floor(f)+side*7.)),up=step(0.,f);
  float win=band(x,.29,.71,e.x)*band(y,.13,.77,e.y),rail=band(x,.19,.81,e.x)*band(y,.05,.34,e.y)*step(.35,hash(vec2(floor(f),3.)))*.45,slab=band(x,.17,.83,e.x)*band(y,.0,.05,e.y);
  if(up<.5){x=fract(s/1.6);win=band(x,.10,.90,e.x)*band(w.z,.35,3.05,e.y*3.35);rail=slab=0.;}
  vec3 g=mix(vec3(.045,.05,.055),vec3(.34,.31,.27),step(.72,h)*.8)*(.75+.5*y);vec3 m=max(a*1.22-.022,a*.6);
  vec3 c=mix(m,g,win);c=mix(c,vec3(.03),rail);c=mix(c,m*1.12,slab*up);return mix(a,c,k);
}
#endif
void main(){
#ifdef THICK
  if(vRope<.999)discard;
#endif
#ifdef THIN
  if(vRope>=.999)discard;
#endif
  vec3 a=dFdx(vW),b=dFdy(vW),n=cross(a,b);float nl=length(n);vec3 c=cameraPosition-vC;float lc=length(c);c/=lc;
  n=nl>0.?n/nl:c;if(dot(n,c)<0.)n=-n;
  vec3 at=vR,al=vAlb;float lid=0.;
#ifdef BONES
  // a closing eyelid is the fur beside the eye
  if(vLid.x>0.){float y=vEye-mix(1.06,.13,vLid.x);if(y>0.){at+=vLid.yzw;al=vec3(.58,.205,.10);lid=mix(.5,1.,smoothstep(0.,.14,y));}}
#endif
#ifdef BONES
  thick=vBar;bar=vBar>0.?1.:0.;gloss=vFelt>.5?0.:max(1.4*bar,.15); // varnish and plastic mirror the sky faintly, plush does not
#endif
  vec3 bare=al;photos(at,n,c,lc);if(lid>0.){acc*=lid;al*=lid;}
#ifdef SMOOTH
  if(abs(vFold-1.)>.004){vec3 x=min(acc,.985);x/=1.-x;x*=vFold;acc=x/(1.+x);al*=vFold;}
#endif
#ifdef BONES
  if(vC.z<.70&&vC.y<-160.){ // whoever stands in the pond drips just above the water and is damp for a forearm more, in ragged tufts, and it laps against them
    float up=vC.z-.070-.014*sin(at.x*17.+uTime*1.7)*sin(at.y*13.-uTime*1.3)-.04*dice(floor(at*55.))-.07*dice(floor(at*21.)+5.)-.09*dice(floor(at*8.)+2.);
    float soaked=1.-smoothstep(.0,.15,up),damp=1.-smoothstep(.05,.42,up),wet=mix(1.,.70,damp)*mix(1.,.70,soaked);
    bool fur=vFelt>.5;float rich=1.+(fur?.10:.16)*damp;vec3 x=min(acc,.985),brown=(fur?mix(vec3(1.),vec3(.98,.90,.84),damp):vec3(1.))*wet;x/=1.-x;x=max(mix(vec3(dot(x,vec3(.25,.65,.10))),x,rich),0.)*brown;acc=x/(1.+x);al=max(mix(vec3(dot(al,vec3(.25,.65,.10))),al,rich),0.)*brown;
  }
#endif
#ifdef BONES
  sure*=max(smoothstep(.5,1.,vRope),held); // photographs from elsewhere show a thin bar mixed with what is behind it
#endif
#ifdef SMOOTH
  // away from where the photographs were taken, the ground of the building site is shown by its own picture
  vec2 fu=(vC.xy-uFloor.xy)/uFloor.zw,fe=min(fu,1.-fu);float laid=vC.z<.195&&abs(n.z)>.9?smoothstep(0.,.05,min(fe.x,fe.y))*(1.-smoothstep(30.,60.,lc)):0.;
  // and at the mason's feet by one that is sharper still
  vec2 nu=(vC.xy-uNear.xy)/max(uNear.zw,1e-3),ne=min(nu,1.-nu);float nigh=uNear.z>0.?smoothstep(0.,.06,min(ne.x,ne.y)):0.;sure*=1.-laid*mix(smoothstep(.07,.2,stretch),smoothstep(NIGH,stretch),nigh);
  // so is the trodden mud at the water's edge, which lies so flat before the viewer that a photograph from somewhere else would be drawn out into streaks
  vec2 su=vec2(0.);float shore=0.;
  if(uShore[2].x>0.&&vC.y<-180.&&vC.z<.3&&n.z>.3&&lc<45.)for(int i=0;i<4;i++){
    vec4 c=uShore[i>>1];vec2 q=(vC.xy-((i&1)==0?c.xy:c.zw))/uShore[2].xy;
    if(min(q.x,q.y)>.003&&max(q.x,q.y)<.997){su=(q+vec2(i&1,i>>1))*.5;shore=textureLod(tFloor,su,0.).a*(1.-smoothstep(32.,45.,lc));sure*=1.-shore*smoothstep(.03,.11,stretch);break;}
  }
#endif
#ifndef BLOCK
  // grain and small hollows of sand-coloured stone and earth, and fibres: where no photograph helps, and where one is enlarged
  // beyond its own sharpness. Glazed white tiles, painted steel and wood stay smooth, and new pale stone is cut smoother than old
  float px=nl>0.?sqrt(nl):1.,pp=px*exp2(-fine);
#ifdef BONES
  // the pile of the plush: where no photograph helps, and in place of what one is too coarse to show. Dark between the fibres is red, their tips are pale
  vec3 pa=dFdx(vPile),pb=dFdy(vPile);
  if(vFelt>.5&&lc<90.&&(sure<.99||pp>.002)){
    // the threads let light through: a gap is not black but a deeper red, a tip not white but paler. So much of a change in brightness reaches red, green and blue
    vec2 r=log(clamp(plush(vPile,normalize(vPileN),pa,pb,vPileSun.xyz,vVis.y,log2(max(2.6*pp/vPileSun.w*341.,1.))),.12,3.5));const vec3 hue=vec3(.67,1.52,1.98);
    vec3 x=min(acc,.985);x/=1.-x;x*=exp(r.y*hue*smoothstep(.002,.006,pp)*smoothstep(.1,.7,-fine));acc=x/(1.+x);al*=exp(r.x*hue);
  }
#else
  float tex=0.;vec3 slope=vec3(0.),s3=max(uSun-n*dot(n,uSun),-1.)*vVis.y;
  if(lc<150.&&dot(vC.xy,vC.xy)<9e6&&(sure<.99||fine<1.4)){
    const int layers=3;float s=(al.r-al.b)/max(al.r,1e-3),k=smoothstep(.15,.30,s)*(1.-smoothstep(.65,.82,s))*smoothstep(.06,.18,al.r),br=al.b/max(al.r,1e-3);k*=1.-smoothstep(.40,.48,al.r)*(.65*smoothstep(.388,.414,br)+.25*smoothstep(.44,.50,br));vec3 cell=vec3(.37,.107,.032),hi=vec3(.30,.34,.30),bump=vec3(.16,.30,.22);
    vec3 on=k*(1.-smoothstep(cell*.32,cell*1.1,vec3(px))),over=on*max(smoothstep(cell*.2,cell*.5,vec3(pp))*smoothstep(.2,.9,-fine),.60*smoothstep(1.4,.2,fine)*smoothstep(cell*.09,cell*.20,vec3(px)));float d=0.; // the second part: the photographs were cleaned of their noise, and the finest roughness of the stone went with it
    for(int i=0;i<layers;i++)if(max(on[i]*(1.-sure),over[i]*sure)>.01){vec4 g=grain(SKEW*at/cell[i]);g.yzw=g.yzw*SKEW;slope+=g.yzw*bump[i]*on[i];tex+=g.x*hi[i]*on[i];d+=(g.x*hi[i]-dot(g.yzw,s3)*bump[i]*.5)*over[i];}
    acc*=1.+d*.8;
  }
#endif
#endif
  vec3 col=acc;
#ifdef BESIDE
  vec4 by=vec4(0.);
  if(sure<.9&&lc<60.
#ifdef BONES
    &&vRope>=.999
#endif
#ifdef SMOOTH
    &&laid+shore<.5
#endif
  ){${[0, 1, 2].map(i => `if(by.w<.9)by+=(1.-by.w)*beside(tP${i},tD${i},mP[${i}],pP[${i}],qP[${i}],at,n,bare,lc);`).join('')}}
#endif
#ifdef BONES
  if(sure<.99||vRope<.999){
#else
  if(sure<.99){
#endif
#ifdef BONES
    float f=length(vN);vec3 m=f>.1?vN/f:n;bool inner=dot(m,c)<-.2;if(inner&&vRope<1.){inner=false;m=normalize(m-c*dot(m,c));}if(inner)m=n; // the inside of something hollow, such as a hat
#else
    vec3 m=n;
#endif
#if !defined(BLOCK)&&!defined(BONES)
    al*=1.+tex;
#endif
#ifdef SMOOTH
    // carved stone is rounded, but the edges of blocks and beams stay sharp
    float f=length(vN);if(f>.1){vec3 s=vN/f;if(dot(s,n)<0.)s=-s;m=normalize(mix(n,s,smoothstep(.5,.8,dot(s,n))));}
    if(dot(vC.xy,vC.xy)>9e6){
      if(n.z>.35)m=normalize(vec3(n.xy*.2,n.z)); // the shading of the hills is in their colour
      float up=smoothstep(12.,60.,vC.z);if(up>0.){ // woods on their slopes, with clearings
        float t=grain(vC/150.).x*.9+grain(vC/41.).x*.8+grain(vC/13.).x*.5,k=smoothstep(.16,.24,grain(vC/420.).x*.75+grain(vC/90.).x*.4);
        al=mix(al,mix(vec3(.044,.059,.021)*(1.+1.2*t),vec3(.27,.23,.12)*(1.+.6*t),k),up*.85);
      }
    }
#endif
#if !defined(BLOCK)&&!defined(BONES)
    m=normalize(m-slope+m*dot(slope,m));
#endif
#ifdef BLOCK
    al=house(al,vC,n,a,b);
#endif
    vec2 vis=vVis;
#ifdef BONES
    if(inner)vis=vec2(0.); // no daylight gets in there
    else if(vFelt>.5)vis*=vec2(1.15,.9); // the sun sinks into the deep pile, which catches light from all sides (measured in the photographs)
#endif
#ifdef BLOCK
    vis.y*=sunlit(vC);
#endif
    vec3 low=daylight(al,m,vis,vC);
#ifdef BONES
    low=vFelt>.5?rich(low):paint(low);
#endif
#ifdef BLOCK
    if(n.z>.7&&uYard.z>0.){ // roofs, courtyards and streets as they look from straight above, wherever that picture shows something at this height
      vec2 q=(vC.xy-uYard.xy)/uYard.zw,e=min(q,1.-q);float h=textureLod(tYard,q,0.).a*255.,k=step(100.,h)*(1.-smoothstep(.7,1.5,abs((h-128.)*.3-vC.z)))*smoothstep(0.,.02,min(e.x,e.y));
      if(k>0.){vec3 g=textureGrad(tYard,q,a.xy/uYard.zw,b.xy/uYard.zw).rgb;low=mix(low,graded(hazed(g*g*g*1.6,vC)),k);}
    }
#endif
#ifndef BONES
    // a sliver between two far things that no photograph shows is not brighter than what they show round it
    if(dusk.a>.02){const vec3 Y=vec3(.25,.65,.10);low*=mix(1.,min(1.,(dot(dusk.rgb,Y)/dusk.a*1.6+.012)/max(dot(low,Y),1e-4)),smoothstep(.02,.35,dusk.a));}
#endif
#ifdef BONES
#endif
#ifdef BESIDE
    if(by.w>.01)low=mix(low,by.rgb/by.w,min(by.w*1.1,1.));
#endif
#ifdef BONES
    // a rope thinner than a pixel can slip between the pixels of the photograph; where that shows what hangs behind it, the rope has its own colour
    if(vRope<.999){vec3 e=abs(acc-low);sure*=1.-smoothstep(.10,.22,max(e.r,max(e.g,e.b)));}
#endif
#ifdef SMOOTH
    if(vGround>.5&&vC.z<.4&&uGround.z>0.&&uPond<1.){ // ground that none of these photographs shows: all of them together, seen from above, show nearly all of it
      vec2 gu=(vC.xy-uGround.xy)/uGround.zw,ge=min(gu,1.-gu);
      if(min(ge.x,ge.y)>0.){vec4 g=textureGrad(tGround,gu,a.xy/uGround.zw,b.xy/uGround.zw);low=mix(low,graded(hazed(pow(g.rgb,vec3(2.2))*.32*(1.+tex),vC)),g.a*(1.-uPond)*smoothstep(0.,.01,min(ge.x,ge.y)));}
    }
    if(laid>0.){ // uv: that picture is square, below it lie the two samples
      vec2 z=vec2(textureSize(tFloor,0)),k=vec2(1.,z.x/z.y),dx=a.xy/uFloor.zw,dy=b.xy/uFloor.zw;vec4 g=textureGrad(tFloor,vec2(fu.x,1.-(1.-fu.y)*k.y),dx*k,dy*k);
      float sharp=log2(uFloor.z/z.x*500.);vec3 lie=vec3(0.);
      if(nigh<1.)lie=g.rgb*mix(stones(at.xy,a.xy,b.xy,0.,sharp),stones(at.xy,a.xy,b.xy,1.,sharp),g.a*2.-1.);
      if(nigh>0.){float rows=z.y-z.x-576.;vec2 e=vec2(1.,rows/z.y);vec3 near=textureGrad(tFloor,vec2(nu.x,1.-(z.x+(1.-nu.y)*rows)/z.y),a.xy/uNear.zw*e,b.xy/uNear.zw*e).rgb;sharp=log2(uNear.z/z.x*500.); // that picture lies between the square one and the samples, and on phones it is too coarse for single grains as well
        lie=mix(lie,near*mix(stones(at.xy,a.xy,b.xy,0.,sharp),stones(at.xy,a.xy,b.xy,1.,sharp),g.a*2.-1.),nigh);}
      low=mix(low,lie,laid);
    }
    if(shore>0.)low=mix(low,textureGrad(tFloor,su,a.xy*.5/uShore[2].xy,b.xy*.5/uShore[2].xy).rgb,shore);
#endif
    col=mix(low,acc,sure);
  }
#ifdef SMOOTH
  if(vGround>.5&&vC.z<1.2&&dot(vC.xy,vC.xy)<9e4){float wide=max(length(dFdx(vC.xy)),length(dFdy(vC.xy)));col=fallen(turf(col,vC.xy,smoothstep(.16,.03,wide)),vC.xy);}
#endif
#ifdef BONES
  { // varnished helmets, eyes and enamel carry one tiny, burnt-out image of the sun, which wanders with the viewer
    float f=length(vN);vec3 m=f>.1?vN/f:n;float w=max(.017,1.1*max(length(dFdx(m)),length(dFdy(m)))),d=2.-2.*dot(m,normalize(uSun+c));
    if(vShine>.5&&vVis.y>.1&&dot(m,uSun)>.05){vec3 x=min(col,.985);x/=1.-x;x+=vec3(1.,.93,.82)*vVis.y*(min(9.,.026/(w*w))*exp(-d/(w*w))+.12*exp(-d*90.));col=x/(1.+x);}
  }
#endif
#ifdef SMOOTH
  if(dot(vC.xy,vC.xy)>1.6e7)col=suburb(col,vC,length(vN)>.1?normalize(vN)*sign(dot(vN,n)):n,length(vC-cameraPosition)/uFoc);
#endif
#ifndef BONES
  col=distant(col,vC);
#endif
#if !defined(BONES)&&!defined(BLOCK)
  {float f=length(vN);vec3 s=f>.1?vN/f:n;if(dot(s,n)<0.)s=-s;sunny=step(vGround,.5)*smoothstep(.25,.75,vVis.y)*smoothstep(.03,.25,dot(s,normalize(uSun)));}
#endif
  o=vec4(film(col),1.);
#ifdef BONES
  o.a=vRope;
#endif
}`;

// The graphics card knows only quarters of a pixel: a twig a tenth of a pixel wide would be missing from every picture, and a fringe of hair would end in steps. With a throw of the
// dice it is there in one picture of a few, and in the stack of them (REST_FRAG) as faint as it should be. uToss: number of the picture in the stack, 0 without one; how this card counts quarters
export const TOSS = `uniform vec4 uToss;float tossed(float a){return uToss.x<.5||a>.985?a:clamp(a*uToss.y+fract(52.9829189*fract(dot(gl_FragCoord.xy+5.588238*uToss.x,vec2(.06711056,.00583715))))*uToss.z+uToss.w,0.,1.);}\n`;
// Soft rim of loose fibres round a mascot
export const FUZZ_FRAG = HEAD + `
centroid in vec3 vC,vR,vAlb,vN;centroid in vec2 vVis;in float vS,vThin;flat in float vLock;in vec3 vPile;in vec4 vTo;flat in float vFelt;out vec4 o;uniform vec3 cameraPosition;uniform float uClip,uShell;
#define BACKED vS*.45
${FILM}${LIGHT}${PHOTO}${TOSS}
float hash(vec3 p){p=fract(p*.3183099+.1);p*=17.;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));}
vec4 knot(vec3 p){vec4 q=fract(p.xyzx*vec4(.1031,.1030,.0973,.1099));q+=dot(q,q.wzxy+33.33);return fract((q.xxyz+q.yzzw)*q.zywx);}
void main(){
  vec3 c=cameraPosition-vC;float lc=length(c);c/=lc;vec3 n=normalize(vN);float f=abs(dot(n,c));
  // loose tufts stand out where the body curves away from the viewer: those that reach beyond its outline, which they do the sooner the less the side is bent. A flat side seen at a slant is no outline: there they would only veil its pile
  vec3 na=dFdx(n),nb=dFdy(n),ra=dFdx(vR),rb=dFdy(vR);float bend=vS*max(length(na)/max(length(ra),1e-6),length(nb)/max(length(rb),1e-6)),low=sqrt(2.2*uShell*(vLock>3.?2.2:vLock>1.?1.6:1.)*min(bend,1.));
  float rim=(1.-smoothstep(low,low+.13*min(1.,1.5*bend),f))*smoothstep(.07,.17,bend);if(rim<.02)discard;
  // Each tuft has its own place, reach and lean. Along an outline the coat is seen edge-on, one tuft behind the other, and only the tallest shows: the pattern
  // therefore runs through in the direction of view. That direction is taken in steps of 15 degrees, or the tufts would creep over the body while the viewer goes round it
  const float STEP=.2618;float CELL=.036*vLock,all=.85*exp(-26.*uShell),a=all,lock=1.,px=CELL*vS*uFoc/lc;
  if(px>1.){
    vec3 e=normalize(vTo.xyz);float r=.1*(hash(vC*911.7)-.5),A=floor(atan(e.y,e.x)/STEP+vTo.w+.5+r),E=floor(asin(clamp(e.z,-1.,1.))/STEP+vTo.w+.5+r),seed=A*7.+E*31.+vTo.w*97.;A=(A-vTo.w)*STEP;E=clamp((E-vTo.w)*STEP,-1.5,1.5);
    vec3 d=vec3(cos(E)*vec2(cos(A),sin(A)),sin(E)),u=vec3(-sin(A),cos(A),0.);vec2 g=vec2(dot(vPile,u),dot(vPile,cross(d,u)))/CELL,b=floor(g-.5);a=0.;
    vec2 own=vec2(0.);float tall=1.;
    float close=smoothstep(3.,8.,px); // from further away single tufts melt together: what still shows are the places where the coat is ruffled, and those where it lies flat
    for(int j=0;j<4;j++){vec2 i=b+vec2(j&1,j>>1);vec4 q=knot(vec3(i,seed));float z0=knot(vec3(floor(i*.21),seed+3.)).x;float w=1.-uShell/((.019+.058*q.w*q.w)*mix(.28+1.35*z0,.55+.9*z0,close));if(w<=0.)continue;vec2 k=i+q.xy+(q.yz-.5)*uShell*16.-g;float z=(.62+.34*q.z)*sqrt(w),t=1.-smoothstep(z*.5-.04,z,length(k));if(t>a){a=t;own=k+q.zw*7.;tall=w;lock=.60+.75*q.y;}}
    // seen from close by a tuft is a bundle of threads, which part towards their ends
    if(px>4.&&a>0.){vec2 h=own*3.1,i=floor(h);vec4 q=knot(vec3(i,seed+11.));float z=(.40+.22*q.z)*sqrt(tall);a*=mix(1.,1.-smoothstep(z-.16,z+.10,length(h-i-.5-(q.xy-.5)*.34)),smoothstep(4.,9.,px)*smoothstep(.95,.55,tall));}
    a=mix(all,a,smoothstep(1.,2.2,px));
    lock=mix(1.,lock*mix(.72,1.1,smoothstep(0.,.03,uShell)),smoothstep(1.,3.,px)); // no two of them catch the light alike, and it is darker at their roots: with one colour for all the rim looked like the white edge of a sticker
  }
  a*=rim*vThin;if(a<.05)discard;
  // a tuft has the colour of the felt just inside the outline: photographs are not to be trusted on the outline itself. Where they show something else there,
  // the ground, a vest, a helmet, it is looked for further in; and where no photograph shows any felt, under a belt or a brim, no tufts stick out either
  vec3 t=normalize(n+2.*c);
  for(int j=0;j<2;j++){
    vec3 off=(j<1?c*.18-n*.09:c*.26-n*.24)*vS,e=c*lc-off;float le=length(e);photos(vR+off,n,e/le,le);float g=acc.g/max(acc.r,1e-3),s=(acc.r-acc.b)/max(acc.r,1e-3);
    sure*=smoothstep(.16,.30,s)*(1.-smoothstep(.75,.81,g))*(1.-smoothstep(.62,.70,g)*smoothstep(.45,.62,s)); // felt is orange, in the shade as well, and pale at its tips; never yellow like a brim.
    if(sure>.5)break;
  }
  a*=smoothstep(.15,.6,sure);if(a<.05)discard;
  vec3 col=mix(rich(daylight(vAlb,t,vVis*vec2(1.15,.9),vC)),acc,smoothstep(.1,.45,sure)); // in the shade of the body the light worked out here would make bright specks
  // the felt further in may lie in the sun while the outline is turned away from it: bright flakes there would float in front of the shade
  // (All of this on the light itself, before the tone curve: in the shade plush turns to a deeper orange, not to grey)
  {const vec3 Y=vec3(.30,.59,.11);vec3 own=min(daylight(vAlb,normalize(n+.6*c),vVis*vec2(1.15,1.),vC),.985);col=min(max(col,0.),.985);own/=1.-own;col/=1.-col;float k=clamp(1.5*dot(own,Y)/max(dot(col,Y),1e-3),.22,1.);
    // the stored light is coarse: beside the shadow of a brim it takes sunlit pile for shade. Where a photograph shows the pile of this very place, that decides
    if(k<.8){photos(vR,n,c,lc);float g=acc.g/max(acc.r,1e-3),s=(acc.r-acc.b)/max(acc.r,1e-3);sure*=smoothstep(.16,.30,s)*(1.-smoothstep(.75,.81,g))*(1.-smoothstep(.62,.70,g)*smoothstep(.45,.62,s));vec3 x=min(max(acc,0.),.985);x/=1.-x;k=mix(k,clamp(1.15*dot(x,Y)/max(dot(col,Y),1e-3),.22,1.),smoothstep(.2,.6,sure));}
    // against the light the sun shines through the tufts that stand out beyond the outline, and they glow
    float thru=smoothstep(-.10,.70,dot(-c,uSun))*smoothstep(-.35,.10,dot(n,uSun))*smoothstep(.05,.45,vVis.y)*smoothstep(-.005,.030,uShell);vec3 lit=min(daylight(vAlb,uSun,vec2(1.),vC),.985);
    col*=lock*k;col=mix(col,max(col,lit/(1.-lit)*vec3(1.08,.86,.70)*lock),.85*thru);col/=1.+col;}
  if(vC.z<.70&&vC.y<-160.){float up=vC.z-.16,soaked=1.-smoothstep(0.,.12,up),damp=1.-smoothstep(.04,.34,up);if(soaked>.4&&uShell>.02||damp>.6&&uShell>.05)discard;col*=mix(1.,.74,damp)*mix(1.,.74,soaked);} // soaked pile lies flat
  o=vec4(film(col*(1.+min(4.*uShell,.2)*smoothstep(3.,1.,px))),tossed(a));
}`;

export const SKY_VERT = HEAD + `in vec3 position;out vec2 p;void main(){p=position.xy;gl_Position=vec4(position.xy,1.,1.);}`;
export const SKY_FRAG = HEAD + `
in vec2 p;out vec4 o;uniform sampler2D tSky,tAir;uniform mat4 uInv;uniform vec3 uSun;
${FILM}
// The clouds twice as sharp: eight pictures round the horizon, 3 to 48 degrees high, as far as they have arrived. Each has one pixel of its neighbours round it
uniform sampler2D tFine[8];uniform float uFine[8];
vec3 fine(vec3 c,float u,float el){
  float y=((1.-(el+2.)/92.)*2093.-955.)/1024.;if(y<=0.||y>=1.)return c; // counted from the top
  float k=fract(u)*8.,w;int i=int(k);vec2 q=vec2((1.+(k-float(i))*2048.)/2050.,1.-(1.+y*2048.)/2050.); // on phones the same pictures at half the size
  vec3 f;
  ${[0, 1, 2, 3, 4, 5, 6, 7].map(i => `if(i==${i}){f=textureLod(tFine[${i}],q,0.).rgb;w=uFine[${i}];}`).join('else ')}
  return mix(c,f,w*smoothstep(0.,.05,y)*smoothstep(1.,.95,y));
}
void main(){vec4 a=uInv*vec4(p,1.,1.);vec3 d=normalize(a.xyz/a.w);float el=asin(clamp(d.z,-1.,1.))*57.29578,u=atan(d.y,d.x)/6.2831853;
  vec3 c=fine(textureLod(tSky,vec2(u,clamp((el+2.)/92.,.001,.999)),0.).rgb,u,el);
  // haze over the horizon, the same that hides the far city and the sea
  vec3 h=textureLod(tAir,vec2(atan(d.y,d.x)/6.2831853,.75),0.).rgb;c=mix(c,h/(1.+h),exp(-max(el,0.)*.8));
  // under the sun the haze itself shines, and higher up than elsewhere
  float ga=degrees(acos(clamp(dot(normalize(d.xy+vec2(1e-5,0.)),normalize(uSun.xy)),-1.,1.)));c=1.-(1.-c)*(1.-vec3(1.,.955,.87)*.34*exp(-ga*ga/700.)*exp(-max(el,0.)*.16));
  // a little glare of the lens around the photographed sun
  float a1=acos(clamp(dot(d,vec3(normalize(uSun.xy)*.97494,.22246)),-1.,1.))*57.29578;c=1.-(1.-c)*(1.-vec3(1.,.97,.90)*.30*exp(-a1*.22))*(1.-vec3(1.,.985,.955)*min(1.,1.15*exp(-a1*.15)));o=vec4(film(c),1.);}`; // the second one: the sky itself is bright round the sun, so that nobody sees where the film gave up

// The panes of the cross. What a window mirrors depends on where one stands, so no photograph can know it: the sky is the page's own, and the city comes from a picture all the way round,
// put together from the photographs taken up there. Where the cross or the scaffold stand before a pane, the photographs keep theirs
export const PANE_VERT = HEAD + `
in vec3 position,turned;in vec4 open;uniform mat4 viewMatrix,projectionMatrix;out vec3 vP,vN;out vec4 vO;
void main(){vP=position;vN=turned;vO=open;gl_Position=projectionMatrix*viewMatrix*vec4(position,1.);}`;
export const PANE_FRAG = HEAD + `
in vec3 vP,vN;in vec4 vO;out vec4 o;uniform vec3 cameraPosition,uSun;uniform sampler2D tSky,tAir,tAround;
${FILM}
vec3 light(vec3 c){c=pow(clamp(c,0.,1.),vec3(2.2));return c/(1.-.72*c);} // a photograph holds the bright things back; before a part of them is mirrored they get their strength again
vec3 beyond(vec3 r){
  float el=asin(clamp(r.z,-1.,1.))*57.29578,u=atan(r.y,r.x)/6.2831853;vec2 q=vec2(u,(el+60.)/68.),a=dFdx(q),b=dFdy(q);a.x-=round(a.x);b.x-=round(b.x); // once round, and on
  vec4 city=textureGrad(tAround,vec2(q.x,clamp(q.y,.002,.998)),a,b);vec3 sky=textureLod(tSky,vec2(u,clamp((el+2.)/92.,.001,.999)),0.).rgb,h=textureLod(tAir,vec2(u,.75),0.).rgb;
  sky=mix(sky,h/(1.+h),exp(-max(el,0.)*.8));return mix(light(sky),light(city.rgb),el<7.9?city.a:0.);
}
void main(){
  vec3 c=normalize(cameraPosition-vP),n=normalize(vN);float k=dot(c,n);vec3 r=2.*k*n-c,x=beyond(r);if(k<.03)discard;
  float seen=smoothstep(-.10,.14,dot(r,normalize(vO.xyz))-(1.-vO.w))*smoothstep(.58,.80,vO.w),f=.20+.80*pow(1.-k,5.),w=max(.012,length(fwidth(r))),d=2.-2.*dot(r,uSun);
  x=vec3(.0085,.0110,.0130)+f*(x*vec3(.94,1.,1.01)+vec3(1.,.93,.82)*min(60.,.05/(w*w))*exp(-d/(w*w)));x/=1.+.72*x; // a dark room behind it; and the sun, when it meets the eye
  if(seen<.01)discard;o=vec4(film(min(pow(x,vec3(1./2.2)),1.)),seen);
}`;

// An open lens: every point off the plane of focus becomes a small disc of light. Each pixel gathers the discs that reach it
export const LENS_FRAG = HEAD + `
out vec4 o;uniform sampler2D tPicture,tDepth;uniform float uTurn;uniform vec4 uOpen; // two numbers of the projection, distance in focus, and the disc of something infinitely far away, in pixels
float away(ivec2 p){return uOpen.y/(texelFetch(tDepth,p,0).r*2.-1.+uOpen.x);}
float disc(float D){return clamp(abs(1.-uOpen.z/D)*1.06-.06,0.,1.)*uOpen.w;}
vec3 light(vec3 c){c*=min(1.,.93/max(max(c.r,c.g),max(c.b,.01)));return c/(1.-c);} // the brightest things are much brighter than they can be shown: their discs stand out. But a glint one pixel wide must not: too few of the samples below would meet it, and it would fall apart into specks
vec3 shown(vec3 l){return l/(1.+l);}
const ivec2 ROUND[8]=ivec2[8](ivec2(1,0),ivec2(0,1),ivec2(-1,0),ivec2(0,-1),ivec2(1,1),ivec2(-1,1),ivec2(-1,-1),ivec2(1,-1));
// The outline of one thing in front of another, where it comes in steps: the ends of the step on either side tell how much of this pixel lies beyond it
float grey(ivec2 p){return dot(texelFetch(tPicture,p,0).rgb,vec3(.30,.59,.11));}
vec3 outline(ivec2 p,ivec2 z,vec3 c,float D){
  if(min(min(p.x,p.y),min(z.x-p.x,z.y-p.y))<10)return c;
  vec4 e=abs(vec4(away(p+ivec2(0,1)),away(p-ivec2(0,1)),away(p+ivec2(1,0)),away(p-ivec2(1,0)))-D);if(max(max(e.x,e.y),max(e.z,e.w))<D*.004)return c;
  bool flat_=max(e.x,e.y)>=max(e.z,e.w);if(min(max(e.x,e.y),max(e.z,e.w))>D*.004){float h=abs(grey(p+ivec2(0,1))-grey(p-ivec2(0,1))),v=abs(grey(p+ivec2(1,0))-grey(p-ivec2(1,0)));flat_=h>=v;}
  ivec2 to=flat_?ivec2(0,1):ivec2(1,0),along=to.yx;float M=dot(c,vec3(.30,.59,.11)),a=grey(p+to),b=grey(p-to);if(abs(b-M)>abs(a-M)){to=-to;a=b;}
  float d=abs(a-M);if(d<.05)return c;float mid=.5*(a+M),l=9.,m=9.,u=0.,w=0.;
  for(int i=1;i<9;i++){float v=.5*(grey(p+along*i)+grey(p+along*i+to))-mid;if(abs(v)>d*.25){l=float(i);u=v;break;}}
  for(int i=1;i<9;i++){float v=.5*(grey(p-along*i)+grey(p-along*i+to))-mid;if(abs(v)>d*.25){m=float(i);w=v;break;}}
  float end=l<m?u:w;if((M<mid)==(end<0.)||end==0.)return c;
  return mix(c,texelFetch(tPicture,p+to,0).rgb,clamp(.5-(min(l,m)-.5)/(l+m-1.),0.,.5));
}
void main(){
  ivec2 z=textureSize(tPicture,0)-1,p=ivec2(gl_FragCoord.xy);vec3 c=texelFetch(tPicture,p,0).rgb;float D=away(p),r=disc(D);c=outline(p,z,c,D);
  float n=fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715)))+uTurn),R=max(r,uOpen.w*.35);
  // the soft outline of something sharp in front of a blurred background: how much of it is in this pixel. That share stays, the rest is blurred
  vec3 O=c,own=c;float share=0.;
  if(r>.35){
    float limit=D*.985-.03;ivec2 g=ivec2(0),d=g;
    for(int i=0;i<8;i++){float E=away(clamp(p+ROUND[i],ivec2(0),z));if(E<limit&&disc(E)<1.5){g+=ROUND[i];d=ROUND[i];}}
    if(d!=ivec2(0)){
      d=g==ivec2(0)?d*2:ivec2(round(normalize(vec2(g))*2.));ivec2 q=clamp(p+d,ivec2(0),z);
      if(away(q)<limit){O=texelFetch(tPicture,q,0).rgb;vec3 B=texelFetch(tPicture,clamp(p-d,ivec2(0),z),0).rgb,v=O-B;float l=dot(v,v);share=l<.01?0.:clamp(dot(c-B,v)/l,0.,1.);own=mix(c,B,share);}
    }
  }
  vec3 s=light(own);float w=1.,wide=r;int many=uOpen.w<4.?12:32; // a small disc covers but a few pixels
  for(int i=0;i<many;i++){
    float q=sqrt((float(i)+.5)/float(many))*R,a=float(i)*2.39996+n*6.2831853;ivec2 t=clamp(p+ivec2(floor(vec2(cos(a),sin(a))*q+.5)),ivec2(0),z);
    float E=away(t),e=disc(E);if(E>D)e=min(e,r); // what lies behind something sharp does not spill over it
    float k=smoothstep(q-.7,q+.7,e);if(k>0.){s+=light(texelFetch(tPicture,t,0).rgb)*k;w+=k;wide+=e*k;}
  }
  vec3 b=shown(s/w);float k=smoothstep(.3,.9,max(r,(w-1.)*.25));o=vec4(mix(mix(c,b,k),O,share),k*(1.-share)*smoothstep(.8,2.2,wide/w)); // and how much the pass below may smooth here: only where the discs are wider than a pixel
}`;
// While the camera flies from one place to the next, everything is drawn out along its way across the picture for as long as the shutter is open
export const SWEEP_FRAG = HEAD + `
out vec4 o;uniform sampler2D tPicture,tDepth;uniform mat4 uBack; // from a point of this picture to where it was when the shutter opened
ivec2 z;vec2 s;
vec3 way(ivec2 p){vec2 u=(vec2(p)+.5)/s*2.-1.;float d=texelFetch(tDepth,p,0).r;vec4 q=uBack*vec4(u,d*2.-1.,1.);vec2 v=q.w>0.?(u-q.xy/q.w)*.5*s:vec2(0.);return vec3(v*min(1.,s.y*.07/max(length(v),.001)),d);}
vec3 light(vec3 c){c=min(c,.96);return c/(1.-c);}
void main(){
  z=textureSize(tPicture,0)-1;s=vec2(z+1);ivec2 p=ivec2(gl_FragCoord.xy);vec3 c=texelFetch(tPicture,p,0).rgb,w=way(p),m=w;float n=fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))));
  for(int i=0;i<6;i++){float a=(float(i)+n)*1.0472;vec3 q=way(clamp(p+ivec2(vec2(cos(a),sin(a))*s.y*(i%2==0?.012:.028)),ivec2(0),z));if(q.z<w.z&&dot(q.xy,q.xy)>dot(m.xy,m.xy))m=q;} // something quick close by reaches over what lies behind it
  float L=length(m.xy);if(L<.7){o=vec4(c,0.);return;}
  vec3 t=light(c);float k=1.;
  for(int i=0;i<16;i++){
    vec2 d=m.xy*((float(i)+n)/16.-.5);ivec2 q=p+ivec2(round(d));if(any(lessThan(q,ivec2(0)))||any(greaterThan(q,z)))continue;
    vec3 e=way(q);float l=length(d);if(l<=length(e.xy)*.5+1.||e.z>=w.z&&l<=length(w.xy)*.5+1.){t+=light(texelFetch(tPicture,q,0).rgb);k+=1.;}
  }
  t/=k;o=vec4(t/(1.+t),smoothstep(.7,2.,L));
}`;
// A camera on a tripod: as long as the view hardly changes, every picture is taken a fraction of a pixel beside the last one and laid on top of those before it.
// Wires, railings and roof edges finer than a pixel then come out smooth, as in a photograph, instead of breaking into dashes that crawl along
export const QUARTERS_FRAG = HEAD + `out vec4 o;void main(){bool a=gl_FragCoord.x<2.;o=vec4(a,!a,0.,a?.17:.9);}`;
export const REST_FRAG = HEAD + `
out vec4 o;uniform sampler2D tPicture,tDepth,tPast;uniform mat4 uBack,uAt;uniform vec4 uPool;uniform vec3 uNew; // from a point of this picture to where it was in the last one, and to its place in the world; where the pond lies; how much the new picture counts, whether its alpha tells how blurred a place is, and how high the water stands
vec3 split(vec3 c){float y=dot(c,vec3(.25,.5,.25));return vec3(y,.5*(c.r-c.b),c.g-y);} // brightness, and two colours
vec3 whole(vec3 k){float t=k.x-k.z;return vec3(t+k.y,k.x+k.z,t-k.y);}
// between the pixels of the last picture: a cubic curve through sixteen of them, which does not soften it
vec3 before(vec2 q,vec2 s){
  vec2 c=floor(q-.5)+.5,f=q-c,x=f*(-.5+f*(1.-.5*f)),y=1.+f*f*(-2.5+1.5*f),z=f*(.5+f*(2.-1.5*f)),t=f*f*(-.5+.5*f),w=y+z,a=(c-1.)/s,b=(c+z/w)/s,e=(c+2.)/s;
  vec4 r=vec4(textureLod(tPast,vec2(b.x,a.y),0.).rgb,1.)*w.x*x.y+vec4(textureLod(tPast,vec2(a.x,b.y),0.).rgb,1.)*x.x*w.y+vec4(textureLod(tPast,b,0.).rgb,1.)*w.x*w.y+vec4(textureLod(tPast,vec2(e.x,b.y),0.).rgb,1.)*t.x*w.y+vec4(textureLod(tPast,vec2(b.x,e.y),0.).rgb,1.)*w.x*t.y;
  return r.rgb/r.a;
}
void main(){
  ivec2 z=textureSize(tPicture,0)-1,p=ivec2(gl_FragCoord.xy);vec2 s=vec2(z+1),u=gl_FragCoord.xy/s;vec4 c=texelFetch(tPicture,p,0);
  vec3 m=vec3(0.),v=vec3(0.),l=vec3(0.);float w=0.,d=1.;
  for(int i=0;i<9;i++){
    ivec2 q=clamp(p+ivec2(i%3-1,i/3-1),ivec2(0),z);vec4 e=texelFetch(tPicture,q,0);vec3 k=split(e.rgb);m+=k;v+=k*k;if((i&1)==0)d=min(d,texelFetch(tDepth,q,0).r);
    if(uNew.y>0.){vec3 a=min(e.rgb,.985);l+=a/(1.-a)*e.a;w+=e.a;}
  }
  if(uNew.y>0.&&c.a>.01){l/=w;c.rgb=mix(c.rgb,l/(1.+l),c.a);} // the lens turned its samples differently in every pixel: the mean of nine is a smooth disc
  float k=uNew.x;
  if(k<1.){
    vec4 h=uBack*vec4(u*2.-1.,d*2.-1.,1.);vec2 f=h.xy/h.w*.5+.5; // of an outline the nearer side decides
    if(h.w<=0.||min(min(f.x,f.y),min(1.-f.x,1.-f.y))<=0.){o=vec4(c.rgb,1.);return;}
    m/=9.;v=sqrt(max(v/9.-m*m,0.));vec2 e=.75/s;float way=length((f-u)*s);
    vec3 a=split(before(f*s,s)),g=split((textureLod(tPast,f+e,0.).rgb+textureLod(tPast,f-e,0.).rgb+textureLod(tPast,f+vec2(e.x,-e.y),0.).rgb+textureLod(tPast,f+vec2(-e.x,e.y),0.).rgb)*.25);
    // something has moved here when the surroundings as a whole have changed: shifting the picture by less than a pixel hardly changes those
    float moved=smoothstep(.30,.80,length(g-m)/(length(v)+.015));
    vec4 r=uAt*vec4(u*2.-1.,texelFetch(tDepth,p,0).r*2.-1.,1.);r.xyz/=r.w;if(abs(r.z-uNew.z)<.06&&length((r.xy-uPool.xy)*uPool.zw)<1.05)k=max(k,.45); // glitter on the water lasts but a moment
    k=max(k+.12*min(way/6.,1.),.4*moved);vec3 b=a-m,n=max(v*mix(mix(2.2,1.3,min(way,1.)),.9,moved),.004),t=abs(b)/n;float over=max(t.x,max(t.y,t.z));if(over>1.)a=m+b/over; // nothing stays that the new picture knows nothing about
    c.rgb=mix(whole(a),c.rgb,k);
  }
  o=vec4(c.rgb,1.);
}`;
// Open shade next to full sun: the eye sees both, a plain print does not. As when a photograph is developed by hand, what lies in the shade is lifted, place by place, without greying the
// contrast between neighbours. How bright the surroundings of every place are is found in a picture an eighth as wide, smoothed so that it respects the edge between sun and shade (guided filter)
export const DIM_FRAG = HEAD + `
out vec4 o;uniform sampler2D tLaid;uniform vec2 uSmall; // one over the size of the small picture
void main(){vec2 u=gl_FragCoord.xy*uSmall,s=vec2(0.);for(int i=0;i<16;i++){float l=log2(dot(pow(max(textureLod(tLaid,u+(vec2(i&3,i>>2)-1.5)*.25*uSmall,0.).rgb,0.),vec3(2.2)),vec3(.2126,.7152,.0722))+.0012)+5.;s+=vec2(l,l*l);}o=vec4(s/16.,0.,1.);}`;
export const EVEN_FRAG = HEAD + `
out vec4 o;uniform sampler2D tFrom;uniform vec4 uStep; // one over the size, how far apart the samples lie, and whether the line that fits best is wanted
void main(){vec2 u=gl_FragCoord.xy*uStep.xy,d=uStep.z>0.?vec2(uStep.z*uStep.x,0.):vec2(0.,-uStep.z*uStep.y),s=vec2(0.);float w=0.;for(int i=-8;i<9;i++){float q=exp(-.03125*float(i*i));s+=q*textureLod(tFrom,u+d*float(i),0.).rg;w+=q;}s/=w;
  if(uStep.w>.5){float a=max(s.y-s.x*s.x,0.);a/=a+2.;s=vec2(a,s.x*(1.-a));}o=vec4(s,0.,1.);}`;
// No lens keeps bright and dark quite apart: a little of the light of a bright sky strays over whatever stands in front of it, so that towers against the sun have soft, glowing edges. The light itself, not
// its place on the tone curve, is spread twice: closely round every edge, and thinly over a wide stretch
export const BRIGHT_FRAG = HEAD + `
out vec4 o;uniform sampler2D tLaid;uniform vec2 uSmall;
void main(){vec2 u=gl_FragCoord.xy*uSmall;vec3 s=vec3(0.);for(int i=0;i<16;i++){vec3 c=clamp(textureLod(tLaid,u+(vec2(i&3,i>>2)-1.5)*.25*uSmall,0.).rgb,0.,.965);s+=c/(1.-c);}o=vec4(s/16.,1.);}`;
export const SPREAD_FRAG = HEAD + `
out vec4 o;uniform sampler2D tFrom;uniform vec4 uStep; // one over the size, and how far apart the samples lie
void main(){vec2 u=gl_FragCoord.xy*uStep.xy,d=uStep.z>0.?vec2(uStep.z*uStep.x,0.):vec2(0.,-uStep.z*uStep.y);vec3 s=vec3(0.);float w=0.;for(int i=-8;i<9;i++){float q=exp(-.03125*float(i*i));s+=q*textureLod(tFrom,u+d*float(i),0.).rgb;w+=q;}o=vec4(s/w,1.);}`;
// The finished picture: a touch crisper, because many shifted pictures together are a little softer than each of them; and on top of everything lies the grain of the film
export const DEVELOP_FRAG = HEAD + GRAIN + `
out vec4 o;uniform sampler2D tLaid,tShade;uniform vec2 uCrisp;uniform sampler2D tNear,tWide;uniform float uShade,uCool,uDeep,uSpill; // how much crisper, and which grain; whether the shade can be opened, and how much of the blue sky is seen in it
void main(){
  ivec2 z=textureSize(tLaid,0)-1,p=ivec2(gl_FragCoord.xy);vec3 c=texelFetch(tLaid,p,0).rgb;
  if(uCrisp.x>0.){vec3 a=texelFetch(tLaid,clamp(p+ivec2(1,0),ivec2(0),z),0).rgb,b=texelFetch(tLaid,clamp(p-ivec2(1,0),ivec2(0),z),0).rgb,d=texelFetch(tLaid,clamp(p+ivec2(0,1),ivec2(0),z),0).rgb,e=texelFetch(tLaid,clamp(p-ivec2(0,1),ivec2(0),z),0).rgb;
    c=clamp(c+(c-.25*(a+b+d+e))*uCrisp.x,min(c,min(min(a,b),min(d,e))),max(c,max(max(a,b),max(d,e))));}
  // the shade is opened, and what lies in the sun within it stays as it is: lifted along with it, bark, boards and twigs would burn out to white
  if(uShade>0.){const vec3 Y=vec3(.2126,.7152,.0722);vec3 was=c;vec2 s=textureLod(tShade,gl_FragCoord.xy/vec2(z+1),0.).rg;float l=log2(dot(pow(max(c,0.),vec3(2.2)),Y)+.0012)+5.,b=s.x*l+s.y,d=clamp(2.3-b,0.,9.),k=min(0.29*d,1.7)*smoothstep(-5.2,-3.8,b),h=smoothstep(3.4,4.6,b);
    float r=l-b,G=exp2(((k+0.60*min(d,1.)*r/(1.+max(r,0.)))*(1.-smoothstep(-1.,4.5,l))*(1.-.60*uDeep)+r*0.60*h-0.28*h)*.4545),m=max(c.r,max(c.g,c.b)),q=smoothstep(.55,.90,(m-min(c.r,min(c.g,c.b)))/max(m,.02))*step(c.b,c.r);
    // which material it is, is judged by what lies round about in much the same colour, not by single pixels: grains of one stone would fall on both sides of the line
    vec3 A=c;float R=1.9*float(z.y+1)/1600.;for(int i=0;i<12;i++){float t=float(i)*2.4,r=R*sqrt(float(i)+1.);vec3 e=texelFetch(tLaid,clamp(p+ivec2(round(vec2(cos(t),sin(t))*r)),ivec2(0),z),0).rgb,f=e/max(e.r+e.g+e.b,.02)-c/max(c.r+c.g+c.b,.02);A+=e*exp2(-160.*dot(f,f));}
    float mA=max(A.r,max(A.g,A.b)),sat=(mA-min(A.r,min(A.g,A.b)))/max(mA,.02),hue=(A.g-A.b)/max(A.r-A.b,.02),sky=max(1.-smoothstep(.50,.62,sat),smoothstep(.36,.46,hue)*(1.-smoothstep(.66,.82,sat)))*(1.-smoothstep(.72,.86,hue))*smoothstep(0.,.07,(A.r-A.g)/max(mA,.02))*smoothstep(0.,1.,d);c*=G;float u=dot(c,vec3(.299,.587,.114));c=mix(c,vec3(u),.9*q*(1.-1./max(G,1.))); // a deep orange that is lifted out of the shade would glow like a lamp
    c=mix(c,u*vec3(.965,1.,1.065),(.42+.22*smoothstep(.3,.6,sat))*uCool*sky*mix(.30,1.,smoothstep(.07,.24,u))); // stone, plaster and boards in the shade have the blue sky for a lamp: they are cooler than in the sun, however warm the ground shines back. Straw and dry grass (a hue close to yellow) keep their colour, and deep crevices, which see nothing but the stone round them. When the camera faces the low sun its golden air is all round
    c=mix(c,was,smoothstep(4.55,4.95,b)*pow(min(was.r,min(was.g,was.b)),9.));} // the sun itself stays white, and the sky pales towards it without a step
  if(uSpill>0.){vec2 g=gl_FragCoord.xy/vec2(z+1);vec3 x=clamp(c,0.,.985);x/=1.-x;x+=uSpill*(.020*max(textureLod(tNear,g,0.).rgb-x,0.)+.016*max(textureLod(tWide,g,0.).rgb-x,0.));c=x/(1.+x);}
  if(uShade>0.)c=pow(pow(max(c,0.),vec3(2.2))+vec3(.0010,.0011,.0013),vec3(.4545)); // a little of the daylight strays inside every lens: no shadow out of doors is black
  o=vec4(c+specks(uCrisp.y)*.022*(1.-abs(c.g*2.-1.)*.55),1.);
}`;

// At every blow on the chisel a few chips fly off the stone, and a breath of dust
export const CHIP_VERT = HEAD + `
in vec2 position;in vec4 seed;uniform mat4 viewMatrix,projectionMatrix;uniform vec3 cameraPosition,uTip;uniform vec2 uBlow;uniform float uFoc,uTime;out vec2 vQ;flat out vec4 vCol;flat out float vDust; // uBlow: seconds since the last blow, and its number
${LIGHT}
void main(){
  vec4 h=fract(seed*vec4(1.,1.7,2.3,3.1)+uBlow.y*vec4(.618,.382,.277,.771));float t=uBlow.x;vDust=step(.84,seed.w)+step(1.,seed.w);vQ=position;
  vec3 v=vec3(1.5*(h.x-.42),-.25-1.15*h.y,.25+1.7*h.z)*(.45+.75*h.w),g=vec3(0.,0.,-9.81),p,a,b;float l,w,al;
  if(vDust>1.5){ // the finest of it hangs in the air and drifts off slowly
    float T=4.2,q=uTime/T+seed.x;h=fract(seed*vec4(1.,1.7,2.3,3.1)+floor(q)*vec4(.618,.382,.277,.771));t=fract(q)*T;p=uTip+vec3(-.05-.11*t,-.04-.05*t,.02+.075*t)+(h.xyz-.5)*vec3(.30,.26,.24)*(.4+.35*t)+.03*sin(t*vec3(1.7,1.3,2.1)+h.w*6.);
    vec3 c=normalize(cameraPosition-p);a=normalize(cross(vec3(0.,0.,1.),c));b=cross(c,a);l=w=(.16+.15*t)*(.75+.5*h.w);al=.085*smoothstep(0.,.7,t)*(1.-smoothstep(1.4,T,t));
  }else if(vDust>.5){
    p=uTip+v*.22*(1.-exp(-5.*t));vec3 c=normalize(cameraPosition-p);a=normalize(cross(vec3(0.,0.,1.),c));b=cross(c,a);l=w=(.03+.15*(1.-exp(-4.*t)))*(.7+.6*h.x);al=.26*exp(-5.*t)*smoothstep(0.,.03,t)*(1.-smoothstep(.45,.57,t));
  }else{
    p=uTip+v*t+g*t*t*.5;vec3 u=v+g*t,c=cameraPosition-p;float d=length(c),s=.0030+.0105*h.w*h.w*h.w;a=normalize(u);b=normalize(cross(a,c)); // drawn out along its flight, as long as the shutter is open
    w=max(s,.9*d/uFoc);l=max(w,length(u)*.0042);al=min(1.,s/w)*(1.-smoothstep(.45,.57,t))*step(.004,t)*s/max(s,l*.45);
  }
  vec3 n=normalize(mix(uSun,vec3(sin(t*70.+seed.x*40.),cos(t*83.+seed.y*40.),.4),vDust>.5?0.:.75));
  vCol=vec4(daylight(vec3(.66,.60,.47),n,vec2(.9,1.),p),al);gl_Position=al<.01?vec4(0.,0.,-9.,1.):projectionMatrix*viewMatrix*vec4(p+a*position.x*l+b*position.y*w,1.);
}`;
export const CHIP_FRAG = HEAD + `in vec2 vQ;flat in vec4 vCol;flat in float vDust;out vec4 o;
${FILM}
void main(){float r=length(vQ)*2.,a=vCol.a*(vDust>.5?exp(-r*r*2.6)*(1.-smoothstep(.75,1.,r)):1.-smoothstep(.8,1.2,r));if(a<.004)discard;o=vec4(film(vCol.rgb),a);}`;

// Gulls round the towers: they glide in wide circles, lean into the turn, and beat their wings now and then
export const BIRD_VERT = HEAD + `
in vec4 position;in vec4 orbit;in vec3 place;uniform mat4 viewMatrix,projectionMatrix;uniform float uTime;out vec3 vC,vB;flat out float vOne;
void main(){
  // position: across the wing (-1 to 1), along the body, thickness, and 1 for the wing; orbit: radius, height, metres a second (to the right or left), phase
  float t=uTime+orbit.w*37.,k=orbit.z/orbit.x,a=k*t+.4*sin(t*.11),q=1.+.22*sin(t*.17+orbit.w*5.),turn=sign(orbit.z);
  vec2 m=place.xy+9.*vec2(sin(t*.05),cos(t*.043+1.));vec3 p=vec3(m+orbit.x*q*vec2(cos(a),sin(a)),orbit.y+5.*sin(t*.13));
  vec3 f=normalize(vec3(vec2(-sin(a),cos(a))*turn,.06*cos(t*.13))),r=normalize(cross(f,vec3(0.,0.,1.))),u=cross(r,f);
  float lean=atan(orbit.z*orbit.z/(orbit.x*9.81))*turn;vec3 r1=r*cos(lean)+u*sin(lean),u1=cross(r1,f); // the outer wing is the upper one
  float beat=smoothstep(.15,.7,sin(t*.37+orbit.w*11.)),w=t*17.5,s=abs(position.x),in_=min(s,.42),out_=max(s-.42,0.);
  float d1=.20+beat*.52*sin(w),d2=-.16+beat*.70*sin(w-.9);
  vec3 l=vec3(sign(position.x)*(in_*cos(d1)+out_*cos(d2)),position.y,position.z+position.w*(in_*sin(d1)+out_*sin(d2)));
  vC=p+(r1*l.x+f*l.y+u1*l.z)*place.z;vB=vec3(position.x,position.y,position.w);vOne=fract(orbit.w*7.3);gl_Position=projectionMatrix*viewMatrix*vec4(vC,1.);
}`;
export const BIRD_FRAG = HEAD + `in vec3 vC,vB;flat in float vOne;out vec4 o;uniform vec3 cameraPosition;
${FILM}${LIGHT}
void main(){
  vec3 n=normalize(cross(dFdx(vC),dFdy(vC))),c=normalize(cameraPosition-vC);if(dot(n,c)<0.)n=-n;
  float s=abs(vB.x);bool top=n.z>0.;vec3 a=vec3(.74,.73,.70);if(vB.z>.5&&top)a=mix(a,vec3(.36,.38,.41),smoothstep(.06,.14,s));a=mix(a,vec3(.035),smoothstep(.80,.86,s)*vB.z); // white, with grey backs and black wing tips
  vec3 l=daylight(a,n,vec2(1.,1.),vC);
  if(vB.z>.5&&!top)l=mix(l,daylight(a,vec3(0.,0.,1.),vec2(1.,1.),vC),.35); // thin feathers let the sun through
  o=vec4(film(l),1.);
}`;

// The traffic. Lacquer, panes and chrome mirror what stands round them in the street: the road, the houses on both sides, and between the roofs a strip of sky
export const CAR_VERT = HEAD + `
in vec4 position;in vec4 nrm;in vec4 tint;in vec4 at;in vec4 how;in vec4 more;uniform vec3 uLow,uSize,uAxle;uniform mat4 viewMatrix,projectionMatrix;
out vec3 vC,vN;out vec4 vT;flat out vec4 vWay;flat out int vKind;
void main(){
  // position.w: what it is made of, and which axle it turns on; at: place and direction; how: colour of the paint, and how much sky the street sees; more: sun, distance driven, size, height of the road
  int m=int(position.w*65535.+.5),w=m/8;vKind=m-w*8;vec3 p=uLow+position.xyz*uSize,n=nrm.xyz;
  if(w>0){vec2 o=vec2(w==1?uAxle.x:uAxle.y,uAxle.z);float a=-more.y/uAxle.z,c=cos(a),s=sin(a);mat2 r=mat2(c,s,-s,c);p.xz=o+r*(p.xz-o);n.xz=r*n.xz;}
  mat2 r=mat2(at.z,at.w,-at.w,at.z);p*=more.z;vC=vec3(at.xy+r*p.xy,p.z+more.w);vN=vec3(r*n.xy,n.z);vWay=vec4(at.zw,how.a,more.x);
  vT=vec4(pow(tint.rgb,vec3(2.2))*(vKind==1?how.rgb:vec3(1.)),tint.a);gl_Position=projectionMatrix*viewMatrix*vec4(vC,1.);
}`;
export const CAR_FRAG = HEAD + `in vec3 vC,vN;in vec4 vT;flat in vec4 vWay;flat in int vKind;out vec4 o;uniform vec3 cameraPosition; // vKind: 0 dull, 1 lacquer, 2 glass, 3 metal, 4 lamp
${FILM}${LIGHT}
void main(){
  vec3 n=normalize(vN),c=normalize(cameraPosition-vC);float s=vWay.z*vT.a,f=clamp(1.-dot(n,c),0.,1.);vec3 r=reflect(-c,n);
  float gap=r.z-max(.2*length(r.xy),mix(2.2,.9,smoothstep(.45,.8,vWay.z))*abs(r.x*vWay.y-r.y*vWay.x)),k=vKind==1?.04:vKind==2?.055:vKind==3?.45:vKind==4?.05:.007;
  vec3 seen=mix(mix(vec3(.014,.014,.015),vec3(.085,.074,.060),smoothstep(-.12,.10,r.z)),vec3(.17,.215,.31),smoothstep(-.10,.10,gap));
  float mirror=k+(1.-k)*f*f*f*f*f*(vKind==0?.35:1.);
  vec3 e=sky(n)*s*.42+uSunE*(max(dot(n,uSun),0.)*vWay.w+.017*s+.13*uSun.z*vWay.w*(.5-.5*n.z)*vT.a),l=vT.rgb*e*mix(.74,1.,vWay.w)*(1.-mirror)+mirror*seen*(.35+.65*vT.a); // in a shady street the houses across take a good part of the sky away: the parked cars of the photographs are that much darker
  if(vKind==4)l+=vT.rgb*(vT.r>vT.b*3.?.05:.55); // by day the front lamps are lit
  if(vKind>0&&vWay.w>.05){float d=max(dot(r,uSun),0.);l+=uSunE*vWay.w*mirror*(60.*pow(d,900.)+2.*pow(d,60.));}
  o=vec4(film(distant(graded(hazed(l,vC)),vC)),1.);
}`;
// next to no light gets under a car; and in the sun it throws a shadow, the body a wide one and the cabin a narrower one on top of it
export const UNDER_VERT = HEAD + `
in vec2 position;in vec4 at;in vec4 box;in vec2 lit;uniform mat4 viewMatrix,projectionMatrix;uniform vec3 cameraPosition;out vec2 vQ;flat out vec3 vB,vHaze;flat out vec4 vS; // box: half length, half width, how dark, height of the road; lit: share of the sun, height of the roof
${LIGHT}
void main(){vHaze=graded(hazed(vec3(0.),vec3(at.xy,box.w)));vec2 s=-uSun.xy/uSun.z*lit.y,v=lit.x>.02?vec2(dot(s,at.zw),dot(s,vec2(-at.w,at.z))):vec2(0.);vQ=mix(min(-box.xy-1.3,v-box.xy-.2),max(box.xy+1.3,v+box.xy+.2),position*.5+.5);
  vB=box.xyz;vS=vec4(v,lit.x,lit.y);gl_Position=projectionMatrix*viewMatrix*vec4(at.xy+mat2(at.z,at.w,-at.w,at.z)*vQ,.03+box.w,1.);}`;
export const UNDER_FRAG = HEAD + `
in vec2 vQ;flat in vec3 vB,vHaze;flat in vec4 vS;out vec4 o; // vHaze: how bright the air in front of it is. That stays; only the light from the road itself is taken away
${FILM}
float through(vec2 h,float a,float b){vec2 x=(vQ-h)/vS.xy,y=(vQ+h)/vS.xy,l=min(x,y),u=max(x,y);return (min(min(u.x,u.y),b)-max(max(l.x,l.y),a))*length(vS.xy);} // how much of the ray to the sun lies in a box that stands between a and b of the height
void main(){vec2 q=abs(vQ)-vB.xy+vec2(.15,.12);float d=length(max(q,0.))+min(max(q.x,q.y),0.),w=.05+.5*(fwidth(vQ.x)+fwidth(vQ.y)),a=vB.z*(d<0.?1.-.25*exp(d*3.):.75*exp(-d*3.2)*smoothstep(1.2,.7,d)),c=0.;
  if(vS.z>.02){bool big=vS.w>1.9;c=.62*vS.z*smoothstep(-w,w,max(through(vB.xy*.96,0.,big?1.:.60),through(vB.xy*(big?vec2(.96):vec2(.56,.86)),.5,1.)));}
  float t=1.-(1.-a)*(1.-c);o=vec4(film(vHaze)+vec3(0.,.008,.028)*c*(1.-a)/max(t,1e-3),t);}`;

// People on foot. The standing foot moves back exactly as fast as the body moves on (uStep: where the ankle is, seen from the hip, over one double step); hip and knee follow from that
// and from the length of the leg. uLimb: for each leg hip, knee and ankle, the lengths of thigh and shin, how both and the foot were turned when the figure was sculpted; for each arm shoulder and elbow,
// its length, how it was turned, and whether its hand holds a strap
const GAIT = `uniform vec3 uStep[64],uWay[2];uniform vec4 uLimb[10],uAcross[2];uniform vec2 uBody; // uWay: length of a double step, height of the hips, how much they rise and fall; uBody: size, leg length
vec2 spin(float a,vec2 v){float c=cos(a),s=sin(a);return vec2(c*v.x-s*v.y,s*v.x+c*v.y);}
vec2 hang(float a){return vec2(sin(a),-cos(a));}
vec3 ankle(float f,int k){f=fract(f)*32.;int i=int(f);return mix(uStep[k*32+i],uStep[k*32+(i+1)%32],f-float(i));}
float hips(float f,int k){return (uWay[k].y-uWay[k].z*cos(12.5663706*(f-.055)))*uBody.y;}
void leg(int s,float f,int k,out vec2 h,out vec2 n,out vec2 a,out vec3 t){
  vec4 p=uLimb[s*3],q=uLimb[s*3+1];vec3 e=ankle(f+.5*float(s),k),r=uLimb[s*3+2].xyz;h=vec2(p.x,hips(f,k));vec2 d=vec2(e.x*uBody.y,e.y*uBody.y-h.y);
  float l=min(length(d),(q.z+q.w)*.9985),b=atan(d.x,-d.y)+acos(clamp((q.z*q.z+l*l-q.w*q.w)/(2.*q.z*l),-1.,1.));n=h+q.z*hang(b);d=h+d-n;float c=atan(d.x,-d.y);a=n+q.w*hang(c);t=vec3(b,c,e.z)-r;
}
void arm(int s,float f,int k,out vec2 h,out vec2 n,out vec2 w,out vec2 t){
  vec4 p=uLimb[6+s*2],q=uLimb[7+s*2];float c=cos(6.2831853*(f-.02))*(s==1?1.:-1.),u=k==0?-.03+.40*c:-.02+.23*c,e=u+(k==0?.30*(1.+max(c,0.)):.20+.16*max(c,0.));if(q.w>.5){u=q.y;e=q.z;}
  h=p.xy+vec2(0.,hips(f,k)-uLimb[0].y);n=h+q.x*hang(u);w=n+(uAcross[1][2+s]+.07*uBody.x)*hang(e);t=vec2(u,e)-q.yz;
}
// the shoulders turn against the hips, the head stays straight; the weight moves over to the foot that stands
vec2 twist(vec2 p,float h,float z,float f,int k){
  float c=cos(6.2831853*f),s=smoothstep(.98,1.34,h),a=c*mix((k==0?-.06:-.04)*smoothstep(.72,.92,h),k==0?.09:.06,s)*(1.-smoothstep(1.42,1.54,h));
  return spin(a,p)-vec2((k==0?.020:.026)*uBody.x*cos(6.2831853*(f-.30))*smoothstep(0.,.95,z),0.);
}\n`;
const SUNLIT = `uniform sampler2D tFeet;uniform vec4 uFeet;vec2 lit(vec2 p){vec2 q=(p-uFeet.xy)/uFeet.zw;return uFeet.z>1.&&q==clamp(q,0.,1.)?textureLod(tFeet,q,0.).rg:vec2(0.);}float sunlit(vec2 p){return lit(p).r;} // where the sun reaches the ground, shadows of the leaves included, and where a shadow can be seen, which it cannot on water\n`;
export const WALK_VERT = HEAD + `
in vec4 position,nrm,tint,bend,at,how,top,low;uniform vec3 uLow,uSize;uniform mat4 viewMatrix,projectionMatrix; // position.w: limb, and which cloth can be dyed; bend: how much the corner follows hip, knee and ankle, or shoulder and elbow
out vec3 vC,vN;out vec4 vT;flat out vec4 vAt; // at: place, direction; how: share of the double step, way of walking, size, height of the ground; top, low: colours of shirt and trousers, and how light it is in the shade there, as a share of .25
${GAIT}
void main(){
  int m=int(position.w*65535.+.5),dye=m/8,k=int(how.y+.5);m-=dye*8;float f=how.x;vec3 p=uLow+position.xyz*uSize,n=nrm.xyz,o=p;p.z+=hips(f,k)-uLimb[0].y;vec2 h,j,a,u=p.yz,v=n.yz;
  if(m<3){int s=max(m-1,0);vec3 t;leg(s,f,k,h,j,a,t);vec4 q=uLimb[s*3];
    u=mix(u,h+spin(t.x,o.yz-q.xy),bend.x);v=mix(v,spin(t.x,n.yz),bend.x);u=mix(u,j+spin(t.y,o.yz-q.zw),bend.y);v=mix(v,spin(t.y,n.yz),bend.y);u=mix(u,a+spin(t.z,o.yz-uLimb[s*3+1].xy),bend.z);v=mix(v,spin(t.z,n.yz),bend.z);
  }else{int s=m-3;vec2 t;arm(s,f,k,h,j,a,t);vec4 q=uLimb[6+s*2];u=mix(u,h+spin(t.x,o.yz-q.xy),bend.x);v=mix(v,spin(t.x,n.yz),bend.x);u=mix(u,j+spin(t.y,o.yz-q.zw),bend.y);v=mix(v,spin(t.y,n.yz),bend.y);}
  p.yz=u;n.yz=v;float z=o.z/uBody.x,b=m>2?mix(z,1.38,bend.x):z;p.xy=twist(p.xy,b,z,f,k);vec2 w=at.zw;
  p*=how.z;vC=vec3(at.xy+p.x*vec2(w.y,-w.x)+p.y*w,p.z+how.w);vN=vec3(n.x*vec2(w.y,-w.x)+n.y*w,n.z);vAt=vec4(at.xy,top.a,how.w);
  vT=vec4(pow(tint.rgb,vec3(2.2))*(dye==1?top.rgb:dye==2?low.rgb:vec3(1.)),tint.a);gl_Position=projectionMatrix*viewMatrix*vec4(vC,1.);
}`;
export const WALK_FRAG = HEAD + `in vec3 vC,vN;in vec4 vT;flat in vec4 vAt;out vec4 o;uniform vec3 cameraPosition;
${FILM}${LIGHT}${SUNLIT}
void main(){
  vec3 n=normalize(vN);float s=vAt.z*vT.a*.25,h=max(vC.z-vAt.w,0.),sun=sunlit(vC.xy-uSun.xy/uSun.z*h),low=sunlit(vAt.xy); // the ray that would light the ground behind them lights them where it passes
  vec3 e=sky(n)*s*4.4+uSunE*(max(dot(n,uSun),0.)*sun*smoothstep(.0,.45,vT.a)+.18*s+.26*uSun.z*low*(.5-.5*n.z)*vT.a); // in the shade three quarters of the light come from the sky and one from sunlit walls, whether in a street or by the pond
  o=vec4(film(distant(graded(hazed(vT.rgb*e,vC)),vC)),1.);
}`;
// Their shadows: seen along the sun, a limb is a line with round ends; every place on the ground looks up which of them stand in its way. And under the soles hardly any light arrives at all
export const SHADE_VERT = HEAD + `
in vec2 position;in vec4 at,how,top;uniform mat4 viewMatrix,projectionMatrix;uniform vec3 cameraPosition;out vec4 vQ;flat out vec4 vL[8],vFoot[2];flat out vec3 vLit,vDim; // vQ: place in the shadow's own plane, and on the ground
${GAIT}${LIGHT}${SUNLIT}
vec2 gSide,gAway,gDir;float gSize;
vec3 put(vec3 p,float h,float f,int k){p.xy=twist(p.xy,h,p.z/uBody.x,f,k);p*=gSize;return vec3(p.x*vec2(gDir.y,-gDir.x)+p.y*gDir,p.z);}
vec2 thrown(vec3 q){return vec2(dot(q.xy,gAway)*uSun.z+q.z*length(uSun.xy),dot(q.xy,gSide));} // seen along the sun: how far down its shadow, and how far aside
void main(){
  int k=int(how.y+.5);float f=how.x,b=uBody.x;gDir=at.zw;gSize=how.z;gAway=-normalize(uSun.xy);gSide=vec2(gAway.y,-gAway.x);
  for(int s=0;s<2;s++){
    vec2 h,n,a,w,t2;vec3 t;leg(s,f,k,h,n,a,t);float x=uLimb[s*3+2].w,g=ankle(f+.5*float(s),k).z;vec2 toe=a+spin(g,vec2(.13,-.055)*b);
    vec3 A=put(vec3(x,a),.1,f,k),T=put(vec3(x,toe),.1,f,k);vL[s*3]=vec4(thrown(put(vec3(x,h),.92,f,k)),thrown(put(vec3(x,n),.5,f,k)));vL[s*3+1]=vec4(thrown(A),thrown(T));vFoot[s]=vec4(mix(A.xy,T.xy,.42),max(min(A.z-.088*b*gSize,T.z-.03*b*gSize),0.),0.);
    arm(s,f,k,h,n,w,t2);vec3 S=vec3(uAcross[0][s],h),E=vec3(uAcross[0][2+s],n),W=vec3(uAcross[1][s],w);vL[s*3+2]=vec4(thrown(put(E,1.38,f,k)),thrown(put(W,1.38,f,k)));if(s==0)vL[6].xy=thrown(put(S,1.38,f,k));else vL[6].zw=thrown(put(S,1.38,f,k));
  }
  float up=hips(f,k)-uLimb[0].y;vL[7]=vec4(thrown(put(vec3(0.,.02*b,1.612*b+up),1.6,f,k)),thrown(put(vec3(0.,0.,1.0*b+up),1.,f,k)));
  float cot=length(uSun.xy)/uSun.z,high=1.86*b*gSize,lit=0.;for(int i=0;i<6;i++)lit=max(lit,sunlit(at.xy+gAway*cot*high*float(i)/5.));
  vFoot[0].w=b*gSize;vFoot[1].w=step(.02,lit);vec2 q=vec2(position.x<0.?-.62:lit>.02?high*cot+.35:.62,position.y*.78)*vec2(1.,b*gSize);
  vQ=vec4(q.x*uSun.z,q.y,at.xy+gAway*q.x+gSide*q.y);for(int i=0;i<2;i++)vFoot[i].xy+=at.xy;
  vec3 c=vec3(vQ.zw,how.w),l=vec3(.25,.23,.20)*.25*top.a*(sky(vec3(0.,0.,1.))*4.4+uSunE*.18);vDim=graded(hazed(l,c));vLit=graded(hazed(l+vec3(.25,.23,.20)*uSunE*uSun.z,c)); // paving of middling grey, in the shade and in the sun
  gl_Position=projectionMatrix*viewMatrix*vec4(vQ.zw,how.w+.012,1.);
}`;
export const SHADE_FRAG = HEAD + `in vec4 vQ;flat in vec4 vL[8],vFoot[2];flat in vec3 vLit,vDim;out vec4 o;
${FILM}${SUNLIT}
float bar(vec2 a,vec2 b,float r){vec2 d=b-a,q=vQ.xy-a;return length(q-d*clamp(dot(q,d)/max(dot(d,d),1e-6),0.,1.))-r*vFoot[0].w;}
void main(){
  float c=0.,w=.012+.011*max(vQ.x,0.)+.7*fwidth(vQ.y);
  if(vFoot[1].w>.5){
    float d=min(bar(vL[7].zw,mix(vL[6].xy,vL[6].zw,.5),.150),bar(vL[6].xy,vL[6].zw,.062));d=min(d,length(vQ.xy-vL[7].xy)-.112*vFoot[0].w);
    for(int s=0;s<2;s++){vec4 a=vL[s*3],b=vL[s*3+1],e=vL[s*3+2];vec2 g=s==0?vL[6].xy:vL[6].zw;d=min(d,min(min(bar(a.xy,a.zw,.076),bar(a.zw,b.xy,.055)),min(bar(b.xy,b.zw,.042),min(bar(g,e.xy,.052),bar(e.xy,e.zw,.042)))));}
    c=(1.-smoothstep(-w,w,d))*lit(vQ.zw).g;
  }
  float a=0.;for(int s=0;s<2;s++){vec2 q=vQ.zw-vFoot[s].xy;a=max(a,.62*exp(-dot(q,q)*46.)*exp(-vFoot[s].z*14.));}vec2 m=vQ.zw-mix(vFoot[0].xy,vFoot[1].xy,.5);a=1.-(1.-a)*(1.-.20*exp(-dot(m,m)*5.));
  o=vec4(film(mix(vLit,vDim,c)*(1.-a*(1.-.45*c)))/max(film(vLit),vec3(.02)),1.); // by how much the film gets darker there
}`;

// Trees are photographs taken from eight directions and two heights, turned towards the viewer.
// Those round the plaza also have their own portraits, cut out of wide photographs taken from three places; each is shown from where it was taken and
// dissolves, one spray of leaves after another, into the next one, or into the general picture, as the viewer moves to the side or up.
const CUTOUT = `uniform vec3 uEye[3];uniform float uCut[3];float turned(vec3 t,vec3 a,vec3 b){return acos(clamp(dot(normalize(a-t),normalize(b-t)),-1.,1.));}\n`;
// a light breeze: crowns lean a few centimetres, leaves flutter
const WIND = `uniform float uBreeze;
float lean(vec3 p,float h){return (sin(uBreeze*.9+p.x*.13+p.y*.09)+.6*sin(uBreeze*1.7+p.x*.31))*.0042*h;}
vec2 flutter(vec2 l,float h){return vec2(sin(l.y*2.9+l.x*1.3+uBreeze*2.6),sin(l.x*3.3-l.y*1.1+uBreeze*2.1+1.7))*.016*smoothstep(.22,.55,l.y/h);}\n`;
const LEAVES = `// in the shade of a crown the light has come through other leaves: dark green to olive, not the blue of the sky. Bark stays grey
vec3 verdant(vec3 c){float l=dot(c,vec3(.25,.65,.10)),g=max(c.g,.004),k=smoothstep(.05,.13,(g-.5*(c.r+c.b))/g)*smoothstep(.60,.78,c.b/g)*(1.-smoothstep(.34,.55,l));c=mix(c,l*vec3(.99,1.12,.62),.85*k);
  k=smoothstep(.93,1.10,c.b/max(c.g,.004))*smoothstep(1.,.86,c.r/max(c.g,.004));c=mix(c,l*vec3(.93,1.06,.80),.9*k); // those that show nothing but the sky are grey-green, never navy blue
  float leafy=smoothstep(.05,.13,(g-.5*(c.r+c.b))/g);return c*mix(vec3(1.),mix(vec3(.86,.88,.97),vec3(1.18,1.15,.91),smoothstep(.06,.34,l)),leafy);} // the sun shines through some of the leaves; the others lie in the shade of these, and mirror the sky
float hash(vec2 p){p=fract(p*vec2(.1234,.4562)+.17);p+=dot(p,p+45.32);return fract(p.x*p.y);}
float sprays(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(hash(i),hash(i+vec2(1.,0.)),f.x),mix(hash(i+vec2(0.,1.)),hash(i+vec2(1.,1.)),f.x),f.y);}
float dissolve(vec2 p,float k){if(k>.999)return 1.;float e=k*1.16-.08-sprays(p*2.6)*.7-sprays(p*7.)*.3;return clamp(e/max(fwidth(e),.143)+.5,0.,1.);}\n`;
const LEAF = `uniform sampler2D tLeaf;vec4 leaf(vec2 m,float id){vec3 t=texture(tLeaf,m/8.+fract(id*vec2(.37,.71)),${COUNT>4?'-1.':'-.4'}).rgb;return vec4(vec3(t.g*2.,1.,1.)*t.r*3.,t.b-.5);} // leaves beside one another, 8 m of them, on twigs turned every way: brightness and colour against their surroundings, and how solid\n`;
const KINDS = 8; // columns in the sheet of plants: three trees, jacaranda, shrub, fern, sedge, iris
export const CARD_VERT = HEAD + `
in vec2 position;in vec4 inst,which;uniform mat4 viewMatrix,projectionMatrix;uniform vec3 cameraPosition;uniform vec2 uSize[${KINDS}];uniform int uMine;uniform vec4 uWide[3];uniform vec2 uAxis[3]; // which: type, number in the picture, brightness, and from which places there is a portrait of it
out vec3 vC;out vec2 vL;out float vFade;flat out float vAside;flat out int vId;flat out vec4 vK;flat out vec2 vH;
${CUTOUT}${WIND}
bool sharp(vec2 p,vec2 e){vec2 d=p-e;for(int i=0;i<3;i++){float a=dot(d,uAxis[i]),t=(dot(d,vec2(uAxis[i].y,-uAxis[i].x))/max(a,.01)-uWide[i].x)*uWide[i].y;if(uWide[i].y>0.&&a>.2*length(d)&&t>.02&&t<.98)return true;}return false;}
void main(){
  // g: how much the near side of the crown spreads when it is drawn on a card through its middle
  int k=int(which.x+.5),has=int(which.w+.5);vec3 eye=uEye[uMine];float D=uSize[k].x*inst.w,h=uSize[k].y*inst.w,e=distance(eye.xy,inst.xy),g=e/max(e-D*.56,e*.35);
  vec2 f=(eye.xy-inst.xy)/e;vec3 m=inst.xyz+vec3(0.,0.,h*.5);float mine=turned(m,cameraPosition,eye),best=mine,other=9.;vId=int(which.y+.5);
  for(int i=0;i<3;i++)if((has>>i&1)==1&&uCut[i]>.5){float t=turned(m,cameraPosition,uEye[i]);best=min(best,t);if(i!=uMine)other=min(other,t);} // other: how far the viewer stands from the direction of another portrait that shows this tree
  vFade=(1.-smoothstep(.20,.32,mine))*(uMine==0?1.-smoothstep(.05,.13,mine-best):1.-smoothstep(.01,.06,mine-best)); // where two of them would do, the one taken from nearer by; but the one from the front is much sharper
  if(uMine==0){ // except where its sharp pictures end (phones keep only the middle of them): there it would be a blur before the other one
    vec2 b=vec2(-f.y,f.x)*D*.42;if(!sharp(m.xy+b,eye.xy)||!sharp(m.xy-b,eye.xy))vFade*=smoothstep(.12,.25,other);
  }
  vAside=smoothstep(.015,.09,length(normalize(cameraPosition-m)-normalize(eye-m)));if(uMine==0)vAside*=smoothstep(.02,.07,other); // what a nearer tree hides here, a portrait from close by shows better than the general picture
  vec2 q=vec2(inst.z-.4,inst.z+h*1.1)-eye.z;q.x*=q.x<0.?g:1.;q.y*=q.y>0.?g:1.;
  vL=vec2(position.x*D*1.14*g,eye.z+mix(q.x,q.y,position.y+.5)-inst.z);vC=vec3(inst.xy+vec2(-f.y,f.x)*vL.x,inst.z+vL.y);
  vK=vec4(float(k),floor(mod(atan(f.y,f.x)/6.2831853*8.+16.5,8.)),which.z,D);
  vH=vec2(h,1./e);vec3 w=vC+vec3(-f.y,f.x,0.)*lean(inst.xyz,h)*max(vL.y/h,0.);gl_Position=projectionMatrix*viewMatrix*vec4(w,1.);
  vec4 n=projectionMatrix*viewMatrix*vec4(w+normalize(cameraPosition-w)*min(D*(uMine==0&&other<8.?.45:.28),.5*distance(cameraPosition,w)),1.);
  if(n.w>0.&&gl_Position.w>0.)gl_Position.z=n.z/n.w*gl_Position.w; // in front of the general picture of the same tree. Two portraits of it would cross at its trunk, and each would cover the other on one side: the sharp one stands before the others. A tree that no other portrait shows needs no such step forward: it would cover sharper ones that stand nearer
  if(vFade<=.001)gl_Position=vec4(0.,0.,-9.,1.);
}`;
export const CARD_FRAG = HEAD + `
in vec3 vC;in vec2 vL;in float vFade;flat in float vAside;flat in int vId;flat in vec4 vK;flat in vec2 vH;out vec4 o;uniform sampler2D tCut,tWhich,tSide,tWide,tWideWhich,tLeft,tLeftWhich,tRight,tRightWhich;uniform vec3 uEye[3];uniform int uMine;uniform vec4 uSpan,uWide[3];uniform vec2 uAxis[3];uniform float uClip;
${FILM}${LEAVES}${LEAF}${WIND}${TOSS}
int number(vec3 c){int n=int(c.r*255.+.5)+int(c.g*255.+.5)*256;return c.b>.5?-n:n;} // below zero: a building hides that tree
float who(sampler2D t,vec2 u,int id,float al,out int a){ // a: which tree the picture shows here. Returns how much of this one is there: all up to its border with a neighbour, then less and less for a pixel and a half, or the breeze, which moves every tree by itself, would open cracks between them
  ivec2 z=textureSize(t,0);vec2 p=u*vec2(z);ivec2 m=ivec2(p);a=number(texelFetch(t,m,0).rgb);if(al<.02)return a==id?1.:0.;float n=0.,w=0.;
  for(int j=0;j<9;j++){ivec2 q=m+ivec2(j%3-1,j/3-1);vec2 d=max(1.5-abs(vec2(q)+.5-p),0.);float v=d.x*d.y;w+=v;if(number(texelFetch(t,clamp(q,ivec2(0),z-1),0).rgb)==id)n+=v;}
  return smoothstep(0.,.5,n/w);
}
void main(){
  if(vC.z<uClip)discard;vec3 d=normalize(vC-uEye[uMine]);vec2 u=vec2((atan(d.x,d.y)-uSpan.x)/uSpan.y,(asin(d.z)-uSpan.z)/uSpan.w)+flutter(vL,vH.x)*vH.y/uSpan.yw;
  vec2 q=vec2(vL.x/vK.w+.5,vL.y/vK.w+.01);vec4 c=texture(tCut,u,-.6),s=texture(tSide,vec2((vK.x+clamp(q.x,.004,.996))/${KINDS}.,1.-(vK.y+1.-clamp(q.y,.004,.996))/8.)),f=leaf(vL+flutter(vL,vH.x),float(abs(vId)));float mpp=max(length(dFdx(vL)),length(dFdy(vL)));vec2 ux=dFdx(u),uy=dFdy(u);
  // straight ahead, and at either edge of a wide screen, there are much sharper pictures of the same trees: where in each of them, as slopes to the side and upwards.
  // They are read finer than usual (.6): the pictures laid on top of each other smooth them, and leaves two pixels wide do not run into brush strokes
  vec2 w[3],gx[3],gy[3];float edge[3];
  for(int i=0;i<3;i++){
    float a=dot(d.xy,uAxis[i]),b=max(a,.05);w[i]=(vec2(d.x*uAxis[i].y-d.y*uAxis[i].x,d.z)/b-uWide[i].xz)*uWide[i].yw+flutter(vL,vH.x)*vH.y/(b*b)*uWide[i].yw;
    gx[i]=dFdx(w[i])*.6;gy[i]=dFdy(w[i])*.6;edge[i]=uWide[i].y>0.&&a>.2?min(min(w[i].x,1.-w[i].x),min(w[i].y,1.-w[i].y)*2.):-1.;
  }
  int k=edge[0]>0.?0:edge[1]>edge[2]&&edge[1]>0.?1:edge[2]>0.?2:3,id=0;float part=0.;bool wide=k<3,round_=min(min(u.x,u.y),min(1.-u.x,1.-u.y))>0.;if(!wide&&!round_)discard;
  if(wide){
    c=k==0?textureGrad(tWide,w[0],gx[0],gy[0]):k==1?textureGrad(tLeft,w[1],gx[1],gy[1]):textureGrad(tRight,w[2],gx[2],gy[2]);
    part=k==0?who(tWideWhich,w[0],vId,c.a,id):k==1?who(tLeftWhich,w[1],vId,c.a,id):who(tRightWhich,w[2],vId,c.a,id);
    float t=smoothstep(0.,.03,edge[k]);
    if(t<1.){ // no seam where one picture ends: the next one, or the panorama, shows through more and more
      int l=k==0?(edge[1]>edge[2]?1:2):3,x;if(l<3&&edge[l]<=0.)l=3;vec4 e=vec4(0.);float q2=0.;
      if(l==1){e=textureGrad(tLeft,w[1],gx[1],gy[1]);q2=who(tLeftWhich,w[1],vId,e.a,x);}else if(l==2){e=textureGrad(tRight,w[2],gx[2],gy[2]);q2=who(tRightWhich,w[2],vId,e.a,x);}
      else if(round_){e=textureLod(tCut,u,0.);q2=who(tWhich,u,vId,e.a,x);}
      if(e.a*q2>c.a*part)id=x;float a=mix(e.a*q2,c.a*part,t);c.rgb=mix(e.rgb*e.a*q2,c.rgb*c.a*part,t)/max(a,1e-3);part=mix(q2,part,t);c.a=a/max(part,1e-3);
    }
  }else part=who(tWhich,u,vId,c.a,id);
  if(part<1.){ // hidden by a nearer tree or a building when the picture was taken: the general picture fills in as the viewer moves aside
    vec4 g=vec4(c.rgb,0.);if(vAside>0.&&id!=0&&abs(id)<=vId&&min(min(q.x,q.y),min(1.-q.x,1.-q.y))>0.){
      vec2 sq=vec2((vK.x+clamp(q.x,.004,.996))/${KINDS}.,1.-(vK.y+1.-clamp(q.y,.004,.996))/8.);vec3 near=k==0?textureLod(tWide,w[0],4.5).rgb:k==1?textureLod(tLeft,w[1],4.5).rgb:k==2?textureLod(tRight,w[2],4.5).rgb:textureLod(tCut,u,3.5).rgb; // its leaves, in the colours of what this photograph shows around the spot
      float green=smoothstep(1.12,.98,s.r/max(s.g,.01)); // single leaves again, which the general picture is too coarse for
      g=vec4(near*clamp(s.rgb/max(textureLod(tSide,sq,3.5).rgb,vec3(.02)),vec3(.45),vec3(1.7))*mix(vec3(1.),f.rgb,.9*green),smoothstep(.3,.5,s.a+f.a*1.3*green)*vAside);
    }
    c=mix(g,c,part);
  }
  // Seen from closer than they were taken, these photographs resolve sprays of leaves, not the leaves, and the crowns would look brushed. There they only give
  // the light and the colour, and single leaves are laid over them. Where a photograph has a point for every point of the screen, its own leaves are the better ones.
  // Bark, and what is too far off for a leaf to be seen, stays as it was photographed as well
  float one=smoothstep(.075,.030,mpp)*smoothstep(1.10,.96,c.r/max(c.g,.01))*step(1.8,vH.x)*mix(1.,smoothstep(.96,.80,c.b/max(c.g,.01)),smoothstep(.84,.94,c.r/max(c.g,.01))); // grey is bark in the shade
  if(one>0.){vec2 px=vec2(k==0?textureSize(tWide,0):k==1?textureSize(tLeft,0):k==2?textureSize(tRight,0):textureSize(tCut,0));
    float fine=wide?max(length(gx[k]*px),length(gy[k]*px))/.6:max(length(ux*px),length(uy*px));one*=1.-smoothstep(.50,.90,fine)*part;}
  if(one>0.){
    float z=max(.10/mpp,1.);vec3 x=(wide?k==0?textureGrad(tWide,w[0],gx[0]*z*1.6,gy[0]*z*1.6):k==1?textureGrad(tLeft,w[1],gx[1]*z*1.6,gy[1]*z*1.6):textureGrad(tRight,w[2],gx[2]*z*1.6,gy[2]*z*1.6):textureGrad(tCut,u,ux*z,uy*z)).rgb;
    x=min(mix(c.rgb,x,part),.92);x=x/(1.-x)*f.rgb;c.rgb=mix(c.rgb,x/(1.+x),.86*one);
  }
  {float y=dot(c.rgb,vec3(.25,.65,.10)),k=smoothstep(.30,.55,y)*smoothstep(.50,.80,1.-c.b/max(c.g,.01));c.rgb=mix(c.rgb,mix(vec3(y),c.rgb,.58)*.88,k);} // a single leaf in full sun is pale, not the pure yellow of a marker pen
  // leaves beyond the outline of the general picture go first, or the last of them would hang in the sky
  float out_=smoothstep(.30,.50,max(abs(vL.x)/vK.w,vL.y/vH.x-.5)),al=min(c.a*1.1,1.)*dissolve(vL,vFade-(1.-vFade)*1.5*out_);
  if(vH.x<1.8){ // the plants of the bank stand in the grass: it throws light up under their lowest leaves, and its blades hide where these end
    float n=fract(sin(floor(vL.x*85.)*12.9898+float(vId)*3.17)*43758.5453);c.rgb+=vec3(.105,.120,.036)*(1.-smoothstep(.10,.60,vL.y))*(1.-smoothstep(.02,.34,dot(c.rgb,vec3(.3,.6,.1))));al*=smoothstep(.10*n,.10*n+.025,vL.y);}
  if(al<.03)discard;o=vec4(film(verdant(c.rgb)),tossed(al));
}`;
export const TREE_VERT = HEAD + CUTOUT + WIND + `
in vec2 position;in vec4 inst;in vec4 kind; // x y z scale | type, turn, brightness, dither
uniform mat4 viewMatrix,projectionMatrix;uniform vec3 cameraPosition;uniform vec2 uSize[${KINDS}];
out float vFade;out vec2 vA,vB,vL;out float vF,vG,vEl;out vec3 vC;flat out vec2 vH;flat out vec3 vLeaf;
void main(){
  int k=int(kind.x+.5);float D=uSize[k].x*inst.w,h=uSize[k].y*inst.w;
  int has=int(floor(kind.y*.1+.5));float turn=kind.y-10.*float(has);vFade=1.;bool own=has>0; // has: from which places there is a portrait of this tree
  for(int i=0;i<3;i++)if((has>>i&1)==1&&uCut[i]>.5)vFade=min(vFade,smoothstep(.17,.29,turned(inst.xyz+vec3(0.,0.,h*.5),cameraPosition,uEye[i])));
  vec3 c=inst.xyz,d=cameraPosition-(c+vec3(0.,0.,h*.5));float L=length(d);d/=L;
  float el=asin(clamp(d.z,-1.,1.));bool top=el>.42+.12*kind.w; // these pictures were taken looking down by 46 degrees: from elsewhere the foot of the trunk would hang above the ground, or stand in it
  if(top)D*=1.32;
  vec2 f=length(d.xy)>1e-4?normalize(d.xy):vec2(1.,0.);vec3 r=vec3(-f.y,f.x,0.),u=top?cross(d,r):vec3(0.,0.,1.);
  // no two trees alike: broader or slimmer, a crown that leans, leaves more yellow or more blue. Trees with a picture of their own stay as they are in it
  vec3 l=own?vec3(.5):fract(kind.w*vec3(7.31,13.7,5.3)+vec3(.17,.61,.4));vLeaf=mix(vec3(1.13,1.03,.84),vec3(.87,.97,1.16),l.z);
  vec2 q=position;vec3 p=top?c+vec3(0.,0.,h*.5)+r*q.x*D+u*(q.y*D-h*.5*(cos(el)-.70)):c+r*q.x*D+u*((q.y+.5)*D-.01*D);
  float a=atan(d.y,d.x)/6.2831853*8.+turn;a=mod(a+16.,8.);float a0=floor(a);vF=a-a0;
  float x=q.x+.5;vec2 cell=vec2(1./${KINDS}.,1./8.);float y=q.y+.5;
  vA=vec2((float(k)+clamp(x,.004,.996))*cell.x,1.-(a0+1.-clamp(y,.004,.996))*cell.y);
  float a1=mod(a0+1.,8.);vB=vec2(vA.x,1.-(a1+1.-clamp(y,.004,.996))*cell.y);
  vEl=top?1.:0.;vG=kind.z;vC=p;vL=vec2(q.x,q.y+.5)*D;vH=vec2(h,D);p+=r*q.x*D*(l.x-.5)*.34;if(!top)p+=r*(lean(inst.xyz,h)*vL.y/h+(l.y-.5)*.26*vL.y*vL.y/h);gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);
}`;
export const TREE_FRAG = HEAD + `
in float vFade;in vec2 vA,vB,vL;in float vF,vG,vEl;in vec3 vC;flat in vec2 vH;flat in vec3 vLeaf;out vec4 o;uniform sampler2D tSide,tTop;uniform vec3 cameraPosition;uniform float uClip;
${FILM}${LIGHT}${LEAVES}${LEAF}${WIND}${TOSS}
void main(){
  vec2 fl=vEl>.5?vec2(0.):flutter(vL,vH.x)/vH.y*vec2(1./${KINDS}.,1./8.);
  vec4 a=vEl>.5?texture(tTop,vA,-.5):texture(tSide,vA+fl,-.5),b=vEl>.5?texture(tTop,vB,-.5):texture(tSide,vB+fl,-.5);
  float f=smoothstep(.44,.56,vF);vec4 c=vec4(0.,0.,0.,mix(a.a,b.a,f));
  vec2 z=vec2(textureSize(tSide,0));if(vEl>.5)z=vec2(textureSize(tTop,0));vec2 gx=dFdx(vA)*z,gy=dFdy(vA)*z;c.a*=1.+.22*max(0.,.5*log2(max(dot(gx,gx),dot(gy,gy)))); // keeps crowns full far away
  // a tree so near that the picture's pixels would show gets its single leaves from a sharper one
  vec4 lf=leaf(vL,vG*97.);float big=(1.-smoothstep(.40,.95,sqrt(max(dot(gx,gx),dot(gy,gy)))))*step(4.,vH.y);vec3 mx=mix(a.rgb,b.rgb,f);float mpp=max(length(dFdx(vL)),length(dFdy(vL)));big=max(big,.75*smoothstep(.050,.018,mpp)*step(4.,vH.y))*smoothstep(1.12,.98,mx.r/max(mx.g,.01));float body=vEl>.5?mix(textureLod(tTop,vA,4.).a,textureLod(tTop,vB,4.).a,f):mix(textureLod(tSide,vA,4.).a,textureLod(tSide,vB,4.).a,f);c.a+=lf.a*1.1*big*smoothstep(.10,.32,body); // only on the crown itself: beside it the last leaves would hang in the air without a twig
  float w=fwidth(c.a);float al=clamp((c.a-.42)/max(w,.02)+.5,0.,1.);if(al<.02||vC.z<uClip)discard;
  al*=dissolve(vL+7.3,vFade);if(al<.02)discard;
  vec3 t=pow(mx,vec3(1.2))*vG*vLeaf*mix(vec3(1.),lf.rgb,.85*big);if(vEl<.5)t*=mix(.5,1.,smoothstep(0.,.22*vH.x,vL.y));t=verdant(t); // little light reaches the foot of a trunk
  float y=dot(t,vec3(.25,.65,.10));t=mix(t,mix(y*vec3(1.01,1.03,.93),t,mix(.86,.52,smoothstep(.12,.55,y)))*(1.-.14*smoothstep(.3,.7,y)),big*smoothstep(.02,.09,mx.g-mx.b)); // seen one by one, leaves in full sun are paler than the crown as a whole: they mirror the sky
 vec3 dd=vC-cameraPosition;float far=length(dd),H=1.-exp(-far*far/(far+120.)*uBeta); // hardly any haze before the trees close by: their shade stays deep
  t=min(t,.985);t/=1.-t;t=t*(1.-H)+${CURVE}*air(dd)*H*veiled(far);t/=1.+t;t=distant(t,vC); // light adds up before the tone curve, not after it
  o=vec4(film(t),tossed(al));
}`;

// Under a tree the ground sees less of the sky: a dark spot at the trunk, and a faint one as wide as the crown
export const FOOT_VERT = HEAD + `
in vec2 position;in vec4 inst;in vec4 kind;uniform mat4 viewMatrix,projectionMatrix;uniform vec3 cameraPosition;uniform vec2 uSize[${KINDS}];out vec2 vQ;flat out vec3 vR,vHaze;
${LIGHT}
void main(){
  float D=uSize[int(kind.x+.5)].x*inst.w,l=distance(cameraPosition,inst.xyz),a=1.-smoothstep(300.,700.,l);vHaze=graded(hazed(vec3(0.),inst.xyz));
  vQ=position*D*1.1;vR=vec3(D,a,1.-smoothstep(35.,120.,l)); // the dark ring where the trunk meets the ground is seen close by only
  gl_Position=a<.01?vec4(0.,0.,-9.,1.):projectionMatrix*viewMatrix*vec4(inst.xy+vQ,inst.z+.04,1.);
}`;
export const FOOT_FRAG = HEAD + `
in vec2 vQ;flat in vec3 vR,vHaze;out vec4 o;
${FILM}
void main(){float r=length(vQ)/vR.x;o=vec4(film(vHaze),vR.y*max(0.,.40*vR.z*exp(-r*r/.006)+.17*exp(-r*r/.075)-.005));}`;

// The pond: the mirrored scene broken up by small ripples, with the photographed surface where the viewer stands near the camera
export const WATER_VERT = HEAD + `in vec4 position;uniform mat4 modelMatrix,viewMatrix,projectionMatrix;out vec3 vW;void main(){vW=(modelMatrix*vec4(position.xyz,1.)).xyz;gl_Position=projectionMatrix*viewMatrix*vec4(vW,1.);}`;
export const WATER_FRAG = HEAD + `
#define OUTLINES
in vec3 vW;out vec4 o;uniform vec3 cameraPosition;uniform sampler2D tMirror,tNoise,tGround;uniform vec4 uGround,uStill;uniform float uTime,uNear,uDeep;uniform vec2 uRes; // uDeep: how far below the water the mirror picture goes on, in heights of the picture
${FILM}${LIGHT}${photo(Math.min(COUNT, 4))}
float H(vec2 p){return texture(tNoise,(p*vec2(1.,1.9)*1.3+uTime*vec2(.42,.27))/64.).r*.5+texture(tNoise,(p*vec2(1.,1.9)*3.7-uTime*vec2(.5,.8))/64.).r*.32+texture(tNoise,(p*9.+uTime*1.6)/64.).r*.18;}
// rings round everyone who stands in the water, and along the raft: middle, which way it is turned (cosine, sine), half its length and width, how strong
const vec4 RING[7]=vec4[7](vec4(3.7,-181.3,0.9287,-0.3709),vec4(7.3,-176.6,0.8776,-0.4794),vec4(7.82,-169.25,0.6124,-0.7905),vec4(12.81,-167.97,0.6124,-0.7905),vec4(-13.5,-171.,0.8253,0.5646),vec4(-17.5,-165.5,0.7648,0.6442),vec4(-2.75,-177.2,.995,.0998));
const vec3 SIZE[7]=vec3[7](vec3(0.924,0.624,1.),vec3(0.896,0.605,1.),vec3(0.908,0.613,1.),vec3(0.88,0.594,1.),vec3(0.884,0.597,1.),vec3(0.928,0.626,1.),vec3(2.72,1.78,.35));
// slope of the water, how calm it is there, and how close the nearest of them is
vec4 rings(vec2 p){vec2 s=vec2(0.);float calm=1.,near=9.;for(int i=0;i<7;i++){vec2 d=p-RING[i].xy;if(dot(d,d)>70.)continue;
  mat2 R=mat2(RING[i].z,-RING[i].w,RING[i].w,RING[i].z);vec2 q=R*d,e=max(abs(q)-SIZE[i].xy,0.);float r=length(e);near=min(near,r);if(r>5.)continue;
  vec2 to=(e/max(r,.02)*sign(q))*R;s+=to*cos(r*7.2-uTime*3.4+float(i)*2.)*exp(-.75*r)*smoothstep(.0,.10,r)*SIZE[i].z;calm=min(calm,mix(.35,1.,smoothstep(.3,2.6,r)));}
  return vec4(s,calm,near);}
void main(){
  vec3 c=cameraPosition-vW;float lc=length(c);c/=lc;float e=.03+lc*.002;float h=H(vW.xy);vec2 g=vec2(H(vW.xy+vec2(e,0.))-h,H(vW.xy+vec2(0.,e))-h)/e;
  // gusts roughen the water in patches; between them it lies still
  vec2 w=vW.xy*vec2(1.,.45);float gust=smoothstep(.44,.66,texture(tNoise,(w*.07+uTime*.03)/64.).g*.65+texture(tNoise,(w*.21+uTime*vec2(.05,.02))/64.).b*.35);
  vec2 chop=g; // the slopes themselves, before distance flattens the mirror image
  vec4 stir=rings(vW.xy);float lull=textureLod(tNoise,(vW.xy-uStill.xy)*uStill.zw,0.).a;gust*=1.-.8*lull;stir.z*=1.-.60*lull;g=(g*mix(.45,1.35,gust)*stir.z+stir.xy*1.9*(1.-smoothstep(25.,60.,lc)))/(1.+lc*.05);
  vec2 u=gl_FragCoord.xy/uRes;vec2 k=g*vec2(.008,.030)*clamp(26./lc,.12,1.);
  // waves too small to be seen one by one draw the mirror image out towards the viewer
  // and where one leans towards the viewer it mirrors what stands higher above the far bank
  float up=min(max(-dot(g,normalize(c.xy)),0.)*(.04+.16*gust)*clamp(26./lc,.35,1.),.85*uDeep);
  float sm=.0038+.0055*gust+.0050*smoothstep(16.,4.,lc)+.18*up,lod=clamp(log2(max(.5*sm*float(textureSize(tMirror,0).y),1.)),0.,4.);vec3 m=vec3(0.);float mw=0.;for(int i=0;i<9;i++){float t=(float(i)-4.)*.5,q=exp(-.32*t*t);m+=q*textureLod(tMirror,u+k*vec2(.8,1.)*(1.+.26*t)+vec2(0.,t*sm-up),lod).rgb;mw+=q;}m/=mw;m=mix(vec3(dot(m,vec3(.25,.65,.10))),m,.97);
  // the steepest of the small waves show the sky over the trees and the roofs: broken bright streaks in the dark images of the trees
  float high=min(.14,.78*uDeep),glint=smoothstep(0.,.7,-dot(chop,normalize(c.xy))*mix(.7,1.3,gust))*2.2;
  vec3 sky=min((textureLod(tMirror,u-vec2(0.,high*.7),3.).rgb+textureLod(tMirror,u-vec2(0.,high*1.25),4.).rgb)*.5,.985);sky/=1.-sky;
  float part=min((.25+.45*gust)*stir.z*smoothstep(4.,12.,lc)*glint*(1.-.3*smoothstep(28.,60.,lc)),.9);
  // the water's own colour, muddy along the shore, green where algae drift (photographed from straight above), seen through the haze;
  // and the mirror image, which brings its own haze: added up before the tone curve
  vec2 q=(vW.xy-uGround.xy)/max(uGround.zw,vec2(1.));vec4 b=uGround.z>0.?texture(tGround,q):vec4(0.);vec3 own=mix(vec3(.0112,.0138,.0088),max(pow(b.rgb,vec3(2.2))*.40-.003,vec3(.004)),b.a);
  // seen from the towers the small waves no longer bend an image, but every slope that leans away mirrors more of the sky, and every one that leans towards the viewer shows the dark water
  float far=smoothstep(45.,130.,lc),lean=dot(chop,c.xy)*mix(.05,.16,gust)*stir.z*far;
  float F=.02+.98*pow(1.-clamp(c.z+up*.35-g.y*.05*(1.-far)-lean,.02,1.),5.),Fs=.02+.98*pow(1.-clamp(c.z+.05,.02,1.),5.);part*=1.-far;vec3 l=min(m,.985);
  // from afar a gust shows as a lighter lane: its small slopes mirror the bright sky lower down
  F*=mix(1.+.05*gust,.65+1.3*gust,smoothstep(40.,140.,lc));own*=mix(vec3(1.5,1.25,.6),vec3(1.),far); // from the bank one looks through more of the brown water than from above
  l=${CURVE}*mix(air(-c)*veiled(lc),own*(1.-.12*gust),exp(-lc*uBeta))*(1.-mix(F,Fs,part))+mix(F*l/(1.-l),Fs*sky,part);l/=1.+l;
  vec2 to=normalize(c.xy);photos(vW+vec3(g*.05*clamp(lc*.1,.3,3.)*(1.-lull)*(1.-lull)+to*dot(stir.xy,to)*.038*min(lc,30.)*(1.-.75*lull),0.),vec3(0.,0.,1.),c,lc); // the photographed surface sways with the ripples, but not the lily pads and the stones at the shore
  l=mix(l,acc,uNear*smoothstep(.05,.4,sure));
  o=vec4(film(l),1.);
}`;

// Close to the viewer the lawn is laid with upright patches cut from a sharp photograph of the same grass. They show only where
// the projected photographs are stretched, take the colour of what lies under them, and never leave the lawn.
export const GRASS_VERT = HEAD + `
#define SOFT 2.5
#define STRETCH
in vec2 position;in vec3 seed;uniform mat4 viewMatrix,projectionMatrix;uniform vec3 cameraPosition;uniform sampler2D tLawn;uniform vec4 uLawn;uniform vec3 uField;uniform vec2 uPatch[16]; // uField: width of the square, how far ahead its middle lies, number of patches in it
flat out vec4 vCol,vRim;flat out float vZ,vSeed,vWide;out vec2 vA,vQ;out vec3 vW; // vRim: the blades along its edge, their colour and whether there are any
${LIGHT}${PHOTO}${TURF}
void main(){
  gl_Position=vec4(0.,0.,-9.,1.);
  // the square lies ahead of the viewer; far away, where each patch hides more of the ground, fewer will do
  // a second square, wider and thinner, carries on from there
  bool wide=float(gl_InstanceID)>=uField.z;vec2 F=wide?uField.xy*2.6:uField.xy;
  vec2 w=-vec2(viewMatrix[0].z,viewMatrix[1].z),c=cameraPosition.xy+w/max(length(w),.5)*F.y,p=(fract(seed.xy-c/F.x+.5)-.5)*F.x+c,m=(p-uLawn.xy)/uLawn.zw,e=cameraPosition.xy-p;
  float far=length(e),show=(1.-smoothstep(.40,.49,distance(p,c)/F.x))*(wide?smoothstep(8.,12.,far):smoothstep(1.,1.8,far))*smoothstep(0.,.12,min(1.12,(wide?16.:5.)/far)-fract(sin(seed.z*91.7)*437.5));
  if(show<=0.||min(min(m.x,m.y),min(1.-m.x,1.-m.y))<0.)return;
  vec3 h=textureLod(tLawn,m,0.).rgb;if(h.g<.4)return;
  vec3 b=vec3(p,h.r*.5-.1);vec4 q=projectionMatrix*viewMatrix*vec4(b,1.);if(q.w<.3||abs(q.x)>q.w*1.3||q.y<-q.w*1.6)return;
  float k=floor(seed.z*16.);vec2 f=e/far,z=uPatch[int(k)]*(wide?1.3:1.);
  vec3 v=cameraPosition-b;float lc=length(v);photos(b,vec3(0.,0.,1.),v/lc,lc);
  // a sharp photograph needs no patches, except where the lawn ends: it has the blades there lying flat on the water behind them, and the edge looks cut with a knife
  float end=0.;for(int i=0;i<8;i++){float a=float(i)*.7854;end=max(end,1.-smoothstep(.1,.5,textureLod(tLawn,(p+vec2(cos(a),sin(a))*(i%2>0?.55:.28)-uLawn.xy)/uLawn.zw,0.).g));}
  float laid=show*smoothstep(.05,.22,stretch);end*=show;if(max(laid,end)<=.01)return;
  vec3 rim=daylight(vec3(.142,.137,.040),vec3(0.,0.,1.),vec2(.9,h.b),b);vCol=vec4(turf(mix(rim,acc,sure),p,1.),laid);
  if(end>.01){vec4 m=vec4(rim,1.)*.05;for(int i=1;i<4;i++){vec3 r=b+vec3(f*.2*float(i),0.);v=cameraPosition-r;lc=length(v);photos(r,vec3(0.,0.,1.),v/lc,lc);m+=vec4(acc,1.)*sure;}rim=max(m.rgb/m.w,rim*.55);} // the light of the lawn in front of them
  vRim=vec4(turf(rim,p,1.),end);
  vQ=vec2(position.x+.5,position.y);vZ=b.z;vSeed=seed.z*91.;vWide=z.x;
  vW=b+vec3(vec2(-f.y,f.x)*position.x*z.x*(fract(seed.z*37.)<.5?-1.:1.),(position.y-.12)*z.y);
  vA=vec2((mod(k,2.)+vQ.x)*.5,1.-(floor(k*.5)+1.-vQ.y)*.125);
  gl_Position=projectionMatrix*viewMatrix*vec4(vW,1.);
}`;
export const GRASS_FRAG = HEAD + `
flat in vec4 vCol,vRim;flat in float vZ,vSeed,vWide;in vec2 vA,vQ;in vec3 vW;out vec4 o;uniform sampler2D tGrass,tLawn;uniform vec4 uLawn;uniform vec3 cameraPosition,uGrass;uniform mat4 viewMatrix,projectionMatrix;uniform float uTime;
${FILM}${LEAVES}
// where the lawn ends, no mower gets: single blades stand up in front of the mud and the water behind it. How much of this pixel they cover, and how light they are. back: towards the viewer on the ground; rise: how steeply the viewer looks down
vec2 hem(vec2 g,vec2 back,float rise,float px){
  float y=1.,a=0.,tone=1.;for(float k=.05;k<.75;k+=.10)if(textureLod(tLawn,(g+back*k-uLawn.xy)/uLawn.zw,0.).g>.45){
    float u=max(k-.10,0.);for(int i=0;i<4;i++){float m=.5*(u+k);if(textureLod(tLawn,(g+back*m-uLawn.xy)/uLawn.zw,0.).g>.45)k=m;else u=m;}y=k*rise;break;}
  if(y>.23)return vec2(0.);
  for(int i=0;i<3;i++){ // three rows of them: short and dense, longer, and a few long ones; each leans its own way
    float r=float(i),w=i<1?.015:i<2?.030:.062,q=(vQ.x-.5)*vWide/w,m=floor(q);
    for(float j=-2.;j<2.5;j++){
      vec2 id=vec2(m+j,vSeed+r*17.);float h=(i<1?.03:.05)+(i<1?.05:i<2?.09:.17)*pow(hash(id),1.5),f=y/h;if(f>=1.)continue;
      float half_=(.0030+.0006*r)*(1.-f*f),e=abs((q-m-j-hash(id+7.3))*w-(hash(id+3.1)-.5)*(.25+.95*f)*y),c=clamp((half_-e)/px+.5,0.,1.)*min(1.,2.4*half_/px);if(c>a){a=c;tone=mix(.70,1.50,hash(id+5.7))*mix(.70,1.20,f);}
    }
  }
  return vec2(a,tone);
}
${TURF}${FALLEN}void main(){
  vec3 t=texture(tGrass,vA+vec2(.0022*vQ.y*sin(uTime*1.7+vSeed+vQ.x*7.)*smoothstep(0.,.06,min(vQ.x,1.-vQ.x)),0.)).rgb,d=vW-cameraPosition;float drop=cameraPosition.z-vW.z;if(drop<=.05)discard;
  vec3 g=cameraPosition+d*(cameraPosition.z-vZ)/drop;                    // the piece of ground this pixel looks at
  vec3 land=texture(tLawn,(g.xy-uLawn.xy)/uLawn.zw).rgb;float lawn=smoothstep(.15,.5,land.g)*vCol.a,far=length(d.xy),px=max(length(dFdx(vW)),1e-4),blade=0.,tone=1.;
  if(land.g<.49&&far<30.&&vRim.a>0.){vec2 b=hem(g.xy,-d.xy/far,drop/far,px);blade=b.x*vRim.a;tone=b.y;}
  vec2 e=min(vQ,1.-vQ)*vec2(3.6,2.9);float n=sprays(vQ*vec2(9.,4.)+vSeed)*.6+sprays(vQ*vec2(31.,9.)+vSeed*1.7)*.4,al=smoothstep(.12,.62,min(min(e.x,e.y),1.)*1.05-n*.42)*lawn;if(blade>lawn)al=max(al,blade*smoothstep(0.,.08,min(min(vQ.x,1.-vQ.x),1.-vQ.y)));if(al<.01)discard;
  // it lies on that piece of ground, a hand's breadth above it: the soil is uneven, and would swallow the grass
  vec4 q=projectionMatrix*viewMatrix*vec4(cameraPosition+d*max(.05,cameraPosition.z-max(vZ,land.r*.5-.1)-.08)/drop,1.);gl_FragDepth=clamp(q.z/q.w*.5+.5,0.,1.);
  vec3 k=t/uGrass,c=vCol.rgb;if(blade>lawn){k=vec3(1.);c=min(vRim.rgb*tone,.985);} // they stand in the light, whatever the mud at their feet looks like
  vec3 z=c*mix(vec3(dot(k,vec3(.35,.6,.05))),k,.6*smoothstep(.3,.6,1.-vCol.b/max(vCol.g,1e-3)));if(blade<=lawn)z=fallen(min(z,.985),g.xy);o=vec4(film(z),al);
}`;
