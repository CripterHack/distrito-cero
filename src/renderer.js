'use strict';
(function(D){
 const shopDisplay=D.ShopDisplay=Object.freeze({material:53,stripLength:5.4});
 // Only the actor renderer supplies appearance data. Use constant calls so
 // WebGL does not need a per-vertex table, a new texture unit or a uniform loop.
 const faceCalls=(D.Appearance?.faceRegions||[]).map(row=>{
  const vec=i=>'vec3('+row.slice(i,i+3).map(v=>Number.isInteger(v)?v+'.0':String(v)).join(',')+')';
  return 'faceRegion(q,'+vec(0)+','+vec(3)+','+vec(6)+'+amount*'+vec(9)+',shift,jac);';
 }).join('\n  ');
 const VS=`#version 300 es
 precision highp float;
 layout(location=0) in vec3 aPosition; layout(location=1) in vec3 aNormal; layout(location=2) in vec2 aUV;
 layout(location=3) in vec4 iPosition; layout(location=4) in vec4 iScale; layout(location=5) in vec4 iColor; layout(location=6) in vec4 iExtra;
 layout(location=7) in vec4 aJoints;layout(location=8) in vec4 aWeights;layout(location=10) in vec4 aGroomMorph;layout(location=11) in vec4 aClothRelief;
 uniform int uSkinned;uniform mat4 uBones[${D.SkinRig.bones.length}];uniform sampler2D uCrowdBones;uniform sampler2D uCharacterLooks;uniform sampler2D uCrowdDuals;uniform float uTime;
 uniform float uDaylight;uniform mat4 uVP; uniform mat4 uLightVP; uniform mat4 uReflectVP; uniform vec3 uChunkOffset;
 flat out vec4 vTraits;flat out vec4 vLook;out vec3 vSurface;out vec3 vEyeSocket;out vec3 vWorld; out vec3 vNormal; out vec3 vLocal; out vec3 vFace; out vec2 vUV; out vec4 vColor;
 out vec4 vShadow; out vec4 vReflection; flat out int vMaterial; flat out float vSeed; flat out float vDetail;
 mat4 crowdBone(int joint){int row=clamp(int(iExtra.w+.5)-200,0,127),x=joint*4;return mat4(texelFetch(uCrowdBones,ivec2(x,row),0),texelFetch(uCrowdBones,ivec2(x+1,row),0),texelFetch(uCrowdBones,ivec2(x+2,row),0),texelFetch(uCrowdBones,ivec2(x+3,row),0));}
 vec3 rotateQuaternion(vec4 r,vec3 p){return p+2.*cross(r.xyz,cross(r.xyz,p)+r.w*p);}
 vec4 deformDual(inout vec3 p,inout vec3 n){
  int row=clamp(int(iExtra.w+.5)-200,0,127);
  vec4 reference=texelFetch(uCrowdDuals,ivec2(int(aJoints.x)*2,row),0);
  vec4 realQ=vec4(0.),dualQ=vec4(0.);
  for(int j=0;j<4;j++){
   int x=int(aJoints[j])*2;vec4 r=texelFetch(uCrowdDuals,ivec2(x,row),0),d=texelFetch(uCrowdDuals,ivec2(x+1,row),0);
   float weight=aWeights[j]*(dot(reference,r)<0.?-1.:1.);realQ+=r*weight;dualQ+=d*weight;
  }
  float l=max(length(realQ),1e-8);realQ/=l;dualQ/=l;dualQ-=realQ*dot(realQ,dualQ);
  vec3 translation=2.*(realQ.w*dualQ.xyz-dualQ.w*realQ.xyz+cross(realQ.xyz,dualQ.xyz));
  p=rotateQuaternion(realQ,p)+translation;n=normalize(rotateQuaternion(realQ,n));
  return realQ;
 }
 float fittedNeckWeight(float y){float t=clamp(y-1.447,0.,.103);return t<.008?t*t/(2.*.008*.095):t>.095?1.-(.103-t)*(.103-t)/(2.*.008*.095):(t-.004)/.095;}
 float fittedNeckSlope(float y){float t=y-1.447;return t<=0.||t>=.103?0.:t<.008?t/(.008*.095):t>.095?(.103-t)/(.008*.095):1./.095;}
 // Exact Jacobian of the constitution morph, including the neckline transition.
 // A reciprocal uniform scale is insufficient where body/arm masks vary with height.
 float shapeSlope(float a,float b,float x){float t=clamp((x-a)/(b-a),0.,1.);return 6.*t*(1.-t)/(b-a);}
 void morphConstitution(inout vec3 p,inout vec3 n,float amount,bool jacket){
  if(abs(amount)<.000001)return;
  float b0=smoothstep(.91,.98,p.y),b1=smoothstep(1.40,1.49,p.y),body=b0*(1.-b1);
  float by=shapeSlope(.91,.98,p.y)*(1.-b1)-b0*shapeSlope(1.40,1.49,p.y);
  float l0=smoothstep(.79,.91,p.y),l1=smoothstep(.10,.24,p.y),leg=(1.-l0)*l1;
  float ly=-shapeSlope(.79,.91,p.y)*l1+(1.-l0)*shapeSlope(.10,.24,p.y);
  vec2 cap=jacket?vec2(1.442,1.505):vec2(1.40,1.45);
  float ax=smoothstep(.17,.235,abs(p.x)),a0=smoothstep(.92,1.01,p.y),a1=smoothstep(cap.x,cap.y,p.y);
  float arm=ax*a0*(1.-a1),armX=shapeSlope(.17,.235,abs(p.x))*sign(p.x)*a0*(1.-a1);
  float armY=ax*(shapeSlope(.92,1.01,p.y)*(1.-a1)-a0*shapeSlope(cap.x,cap.y,p.y));
  // Join both leg centres smoothly where the trouser panels share a seam.
  float seam=smoothstep(0.,.04,abs(p.x)),seamX=shapeSlope(0.,.04,abs(p.x));
  float anchor=.2637-(p.y-.885)*.072,sg=sign(p.x),center=(arm*anchor+leg*.108*seam)*sg;
  float centerX=armX*anchor*sg+leg*.108*seamX,centerY=(armY*anchor-arm*.072+ly*.108*seam)*sg;
  float xs=1.+amount*(body*.14*(1.-arm)+arm*.13+leg*.13),zs=1.+amount*(body*.18+leg*.13);
  float xsX=amount*(.13-body*.14)*armX,xsY=amount*(by*.14*(1.-arm)+(.13-body*.14)*armY+ly*.13);
  float zsY=amount*(by*.18+ly*.13),waist=(p.y-1.10)/.12,e=exp(-waist*waist);
  float shift=amount*.006*body*e,shiftY=amount*.006*e*(by-body*2.*(p.y-1.10)/(.12*.12));
  vec3 colX=vec3(xs+(p.x-center)*xsX+centerX*(1.-xs),0.,0.);
  vec3 colY=vec3((p.x-center)*xsY+centerY*(1.-xs),1.,p.z*zsY+shiftY),colZ=vec3(0.,0.,zs);
  n=normalize(cross(colY,colZ)*n.x+cross(colZ,colX)*n.y+cross(colX,colY)*n.z);
  p.x=center+(p.x-center)*xs;p.z=p.z*zs+shift;
 }
 // After the build morph, give the inner sleeve room as the arms swing
 // forward. Evaluate the same panel weights as JacketFit.flex in bind space.
 void flexUrbanJacket(inout vec3 p,inout vec3 n,float build,float seat){
  float r=abs(p.x);
  if(seat<=.28||r<=.141||p.y<=1.06||p.y>=1.395)return;
  float arm=0.;
  for(int j=0;j<4;j++){
   int bone=int(aJoints[j]);
   if((bone>=5&&bone<=7)||(bone>=11&&bone<=13))arm+=aWeights[j];
  }
  float strength=smoothstep(.28,1.,seat)*(.4+.6*smoothstep(-.25,1.,build));
  float up=smoothstep(1.06,1.21,p.y),down=1.-smoothstep(1.32,1.395,p.y);
  float inner=smoothstep(.141,.18,r),outer=1.-smoothstep(.23,.32,r);
  float shift=.015*arm*outer-.007*(1.-arm);
  float dx=strength*up*down*(shapeSlope(.141,.18,r)*shift-inner*.015*arm*shapeSlope(.23,.32,r));
  float offset=sign(p.x)*strength*inner*shift;
  float dy=offset*(shapeSlope(1.06,1.21,p.y)*down-up*shapeSlope(1.32,1.395,p.y));
  p.x+=offset*up*down;
  n=normalize(vec3(n.x,(1.+dx)*n.y-dy*n.x,(1.+dx)*n.z));
 }
 // Only the urban player jacket uses this field, after skinning. Reconstruct
 // the moving chest and elbow from the same palette as the player (row 0).
 vec4 playerRotation(int bone){return texelFetch(uCrowdDuals,ivec2(bone*2,0),0);}
 vec3 playerTranslation(int bone,vec4 q){
  vec4 d=texelFetch(uCrowdDuals,ivec2(bone*2+1,0),0);
  return 2.*(q.w*d.xyz-d.w*q.xyz+cross(q.xyz,d.xyz));
 }
 void jacketMotion(inout vec3 p,inout vec3 n,vec4 skin,float build){
  float y=aPosition.y,r=abs(aPosition.x),side=sign(aPosition.x);
  if(y<=.91||y>=1.47)return;
  bool placket=r<=.115;
  if(placket&&(side<=0.||build>=-.5))return;
  int joint=side<0.?5:11;
  vec4 chest=playerRotation(2),upper=playerRotation(joint),lower=playerRotation(joint+1);
  vec3 across=rotateQuaternion(chest,vec3(1,0,0)),forward=rotateQuaternion(chest,vec3(0,0,1));
  vec3 origin=playerTranslation(2,chest);
  vec3 elbow=playerTranslation(joint,upper)+rotateQuaternion(upper,vec3(side*.2538,1.135,0));
  vec3 wrist=playerTranslation(joint+1,lower)+rotateQuaternion(lower,vec3(side*.2637,.885,0));
  float reach=smoothstep(.035,.08,dot(forward,elbow-origin))*
    (1.-smoothstep(.254,.31,abs(dot(across,elbow-origin))))*
    (1.-smoothstep(.165,.265,abs(dot(across,wrist-origin))));
  float yaw=dot(across,rotateQuaternion(playerRotation(1),vec3(0,0,1)));
  float turn=.012*smoothstep(.12,.21,side*yaw)*smoothstep(.35,1.,build);
  if(reach==0.&&turn==0.)return;
  if(placket){
   vec3 size=vec3(.008,.04,.016),q=(aPosition-vec3(.070,1.116,.184))/size;
   float t=1.-dot(q,q);
   if(t<=0.)return;
   float tuck=.0006*reach*smoothstep(.5,1.,-build);
   p-=forward*tuck*t*t;
   vec3 g=rotateQuaternion(skin,4.*tuck*t*q/size);
   n=normalize((1.+dot(g,forward))*n-dot(n,forward)*g);
   return;
  }
  float arm=0.;
  for(int i=0;i<4;i++){
   int bone=int(aJoints[i]);
   if((bone>=5&&bone<=7)||(bone>=11&&bone<=13))arm+=aWeights[i];
  }
  float ease=.3*(1.+build)*(1.+build)-.2;
  float ribs=(1.-arm)*smoothstep(.115,.18,r);
  float twist=turn*arm*smoothstep(.92,1.015,y)*(1.-smoothstep(1.19,1.32,y));
  float low=min(1.,(y-.91)/.12),high=1.-smoothstep(1.275,1.47,y);
  float lift=reach*low*high,front=smoothstep(-.07,.05,aPosition.z);
  vec3 f=rotateQuaternion(lower,normalize(vec3(side*.0099,-.25,0)));
  float carry=.008*smoothstep(.35,1.,build)*smoothstep(0.,.3,-dot(f,rotateQuaternion(chest,vec3(0,1,0))));
  vec3 inset=across*side*(.015+.007*ease)+forward*(.012+.006*ease)*front;
  vec3 shift=arm*(across*side*(.031+.013*ease)+forward*(.020+.013*ease+carry))-ribs*inset;

  // Differentiate the cloth offsets along the skinned bind axes. As with
  // skinning itself the interpolated bone weights are locally constant.
  float twistY=turn*arm*(shapeSlope(.92,1.015,y)-shapeSlope(1.19,1.32,y));
  float liftY=reach*((y<1.03?1./.12:0.)-shapeSlope(1.275,1.47,y));
  vec3 dx=-lift*(1.-arm)*side*shapeSlope(.115,.18,r)*inset;
  vec3 dy=across*side*twistY+shift*liftY;
  vec3 dz=-lift*ribs*forward*(.012+.006*ease)*shapeSlope(-.07,.05,aPosition.z);
  mat3 jac=mat3(1.);
  float h=y-1.135;
  if(reach>0.&&arm>.2&&abs(h)<.20){
   vec3 u=rotateQuaternion(upper,normalize(vec3(-side*.0423,.30,0)));
   float angle=dot(u,f);
   if(angle>.08){
    vec3 inside=normalize(u+f),axis=(u-f)/max(length(u-f),1e-8);
    float depth=dot(p-elbow,inside),fade=1.-smoothstep(.075,.20,abs(h));
    float k=reach*.14*smoothstep(.2,.7,arm)*smoothstep(.08,.32,angle);
    p+=axis*k*h*fade*smoothstep(0.,.08,depth);
    dy+=axis*k*(fade-abs(h)*shapeSlope(.075,.20,abs(h)))*smoothstep(0.,.08,depth);
    jac+=outerProduct(axis,inside)*(k*h*fade*shapeSlope(0.,.08,depth));
   }
  }
  p+=across*side*twist+lift*shift;
  jac+=outerProduct(dx,rotateQuaternion(skin,vec3(1,0,0)))+
       outerProduct(dy,rotateQuaternion(skin,vec3(0,1,0)))+
       outerProduct(dz,rotateQuaternion(skin,vec3(0,0,1)));
  n=normalize(cross(jac[1],jac[2])*n.x+cross(jac[2],jac[0])*n.y+cross(jac[0],jac[1])*n.z);
 }
 // Neck and neckline share a deformation mask. Jacobian cofactors preserve normals
 // across tapering transitions, rather than treating the whole neck as one scale.
 float cervicalMask(vec3 p,int material){
  float mask=smoothstep(1.446,1.482,p.y)*(1.-smoothstep(1.560,1.615,p.y));
  float jaw=smoothstep(.035,.092,p.z)*smoothstep(1.530,1.549,p.y);
  if(material==40)return mask*(1.-jaw);
  return mask*(1.-smoothstep(.095,.145,abs(p.x)))*(1.-smoothstep(.092,.140,abs(p.z+.010)));
 }
 void morphCervical(inout vec3 p,inout vec3 n,int material,float amount){
  if(abs(amount)<.00001||p.y<1.445||p.y>1.616)return;
  float k=amount,e=.0003,mask=cervicalMask(p,material),scale=1.+k*mask;
  vec3 grad=vec3(cervicalMask(p+vec3(e,0,0),material)-cervicalMask(p-vec3(e,0,0),material),cervicalMask(p+vec3(0,e,0),material)-cervicalMask(p-vec3(0,e,0),material),cervicalMask(p+vec3(0,0,e),material)-cervicalMask(p-vec3(0,0,e),material))*k/(2.*e);
  vec3 colX=vec3(scale+p.x*grad.x,0.,(p.z+.010)*grad.x),colY=vec3(p.x*grad.y,1.,(p.z+.010)*grad.y),colZ=vec3(p.x*grad.z,0.,scale+(p.z+.010)*grad.z);
  n=normalize(cross(colY,colZ)*n.x+cross(colZ,colX)*n.y+cross(colX,colY)*n.z);
  p.x*=scale;p.z=-.010+(p.z+.010)*scale;
 }
 // The offset and gradient use the same rest point for every feature.
 void faceRegion(vec3 q,vec3 centre,vec3 radii,vec3 travel,inout vec3 shift,inout mat3 jac){
  vec3 d=(q-centre)/radii;
  float t=max(0.,1.-dot(d,d));
  shift+=travel*(t*t);
  jac+=outerProduct(travel,(-4.*t)*d/radii);
 }
 void morphPlayerFace(inout vec3 p,inout vec3 n,float face){
  if(p.y<1.511||p.y>1.655)return;
  float amount=face*(1.4-.4*face*face);
  vec3 mirror=vec3(p.x<0.?-1.:1.,1.,1.);
  vec3 q=mirror*p*1000.,shift=vec3(0.);
  mat3 jac=mat3(1.);
  ${faceCalls}
  p+=mirror*shift*.001;
  vec3 a=mirror*n;
  n=mirror*normalize(cross(jac[1],jac[2])*a.x+cross(jac[2],jac[0])*a.y+cross(jac[0],jac[1])*a.z);
 }
 // The sampled field scales a ray out from the joint. Use its complete
 // inverse-transpose Jacobian so compressed sides receive grazing light.
 void transferredCloth(inout vec3 p,inout vec3 n,int material){
  if(all(equal(aClothRelief,vec4(0.))))return;
  float k=aClothRelief.x*.23,side=sign(p.x);
  float slope=material==31?-.125*side:0.;
  float cx=material==31?.2538*side+(p.y-1.135)*slope:.108*side;
  vec3 radial=vec3(p.x-cx,0.,p.z),gradient=aClothRelief.yzw*24.;
  vec3 colX=vec3(1.+k,0.,0.)+radial*gradient.x;
  vec3 colY=vec3(-slope*k,1.,0.)+radial*gradient.y;
  vec3 colZ=vec3(0.,0.,1.+k)+radial*gradient.z;
  n=normalize(cross(colY,colZ)*n.x+cross(colZ,colX)*n.y+cross(colX,colY)*n.z);
  p+=radial*k;
 }
 // Add ease to the player sleeve and to denim where it bunches at the
 // knee and the ankle. The interval endpoints have zero offset and slope.
 void shapePlayerGarment(inout vec3 p,inout vec3 normal,int material){
  float y=p.y,side=sign(p.x),low,high,centre,centreSlope,frequency,fullness;
  if(material==31&&abs(p.x)>.19&&y>.965&&y<1.235){
   low=.965;high=1.235;centreSlope=-.072*side;
   centre=side*.256+(y-1.10)*centreSlope;
   frequency=93.;fullness=.205;
  }else if(material==32&&y>.109&&y<.250){
   low=.109;high=.250;centreSlope=0.;centre=side*.108;
   frequency=88.;fullness=.245;
  }else if(material==32&&y>.34&&y<.61){
   low=.34;high=.61;centreSlope=0.;centre=side*.108;
   frequency=64.;fullness=.165;
  }else return;
  float t=(y-low)/(high-low),bell=4.*t*(1.-t);
  float envelope=bell*bell,envelopeSlope=8.*bell*(1.-2.*t)/(high-low);
  float phase=(y-low)*frequency+p.z*30.+side*.53;
  // The transferred cloth now provides the local crease. Keep the mean ease
  // of the knee and sleeve and the full original gather at the ankle.
  float ripple=(material==32&&y<.25)?.31:.13;
  float fold=.69+ripple*cos(phase);
  float k=fullness*envelope*fold,phaseSlope=-fullness*envelope*ripple*sin(phase);
  float dy=fullness*envelopeSlope*fold+phaseSlope*frequency,dz=phaseSlope*30.;
  vec2 radial=p.xz-vec2(centre,0.);
  // Cofactors of the rest-space deformation Jacobian transform the lit
  // surface normal by the inverse transpose; lighting follows the new folds.
  vec3 colX=vec3(1.+k,0.,0.);
  vec3 colY=vec3(radial.x*dy-centreSlope*k,1.,radial.y*dy);
  vec3 colZ=vec3(radial.x*dz,0.,1.+k+radial.y*dz);
  normal=normalize(cross(colY,colZ)*normal.x+cross(colZ,colX)*normal.y+cross(colX,colY)*normal.z);
  p.xz+=radial*k;
 }
 // Gradient of optical sag and axial position on the asphere fitted by Realism.decode.
 vec3 cornealSurface(vec2 q){
  const vec2 axes=vec2(.0126,.0122);const float capRadius2=.0068*.0068,height=.00135;
  float sphere=sqrt(max(.01,1.-dot(q/axes,q/axes)));
  float cap=max(0.,1.-dot(q,q)/capRadius2);
  vec2 gradient=axes.x*q/(axes*axes*sphere)+4.*height*cap*q/capRadius2;
  return vec3(gradient,.0892+axes.x*sphere+height*cap*cap);
 }
 void adaptPupil(inout vec3 p,inout vec3 n){
  vec2 center=vec2(sign(p.x)*.03365,1.66845),q=p.xy-center;
  // Pupil and limbus share a draw. Only the pupil lies above the corneal
  // profile inside the 2.2 mm authored radius. Preserve each facet's offset.
  if(dot(q,q)>.00235*.00235)return;
  float offset=p.z-cornealSurface(q).z;
  if(offset<.00018)return;
  float scale=mix(2.95/2.2,1.45/2.2,smoothstep(.10,.90,uDaylight));
  q*=scale;vec3 surface=cornealSurface(q);
  p=vec3(center+q,surface.z+offset);n=normalize(vec3(surface.xy,1.));
 }
 float lidClosure(float time,float seed){
  float phase=mod(time+seed*7.31,3.7+seed*.8);
  float t=max(0.,1.-abs(phase-.085)/.085);
  return t*t*(3.-2.*t);
 }
 float lowerLidSeam(float x){return 1.6669+.055*(abs(x)-.03365);}
 void main(){
  float c=cos(iPosition.w),s=sin(iPosition.w),cx=cos(iExtra.x),sx=sin(iExtra.x),cz=cos(iExtra.y),sz=sin(iExtra.y);
  mat3 ry=mat3(c,0.,-s,0.,1.,0.,s,0.,c);mat3 rx=mat3(1.,0.,0.,0.,cx,sx,0.,-sx,cx);mat3 rz=mat3(cz,sz,0.,-sz,cz,0.,0.,0.,1.);
  mat3 rot=ry*rz*rx;vec3 position=aPosition,normal=aNormal;
  vSurface=position;vEyeSocket=vec3(0.);vLook=vec4(0.);vTraits=vec4(0.);
  if(uSkinned==3){
   // These glTF joints have their own inverse bind matrices and use linear skinning.
   mat4 skin=crowdBone(int(aJoints.x))*aWeights.x+crowdBone(int(aJoints.y))*aWeights.y+
             crowdBone(int(aJoints.z))*aWeights.z+crowdBone(int(aJoints.w))*aWeights.w;
   position=(skin*vec4(position,1.)).xyz;normal=normalize(mat3(skin)*normal);
   // Bend the torso in response to a hit, keeping the soles on the pavement.
   if(iExtra.z!=0.){
    float h=position.y-.92,t=clamp(h/.36,0.,1.),angle=iExtra.z*t*t*(3.-2.*t);
    float ca=cos(angle),sa=sin(angle),slope=iExtra.z*6.*t*(1.-t)/.36;
    vec2 yz=mat2(ca,sa,-sa,ca)*vec2(h,position.z);
    vec2 dy=vec2(ca,sa)+slope*vec2(-yz.y,yz.x);
    normal=normalize(vec3(dot(dy,vec2(ca,sa))*normal.x,ca*normal.y-dy.y*normal.z,sa*normal.y+dy.x*normal.z));
    position.yz=yz+vec2(.92,0.);
   }
  }else if(uSkinned>0){
   int lookRow=uSkinned==2?clamp(int(iExtra.w+.5)-200,0,127):0;
   vLook=texelFetch(uCharacterLooks,ivec2(0,lookRow),0);
   if(uSkinned==2)vTraits=texelFetch(uCharacterLooks,ivec2(1,lookRow),0);

   int humanMaterial=int(iScale.w);
   if(int(aJoints.x)==4&&humanMaterial==40&&position.z>.079){
    float x=abs(position.x)-.03365,seal=lowerLidSeam(position.x),y=position.y-seal;
    float band=(1.-smoothstep(.013,.020,abs(x)))*(1.-smoothstep(.0075,.016,abs(y)));
    float closure=lidClosure(uTime,iExtra.z)*band;
    float outline=sqrt(max(0.,1.-x*x/(.0127*.0127))),mid=1.66835+.055*x;
    float shift=clamp(y,mid-.0044*outline-.00065-seal,mid+.0046*outline+.00065-seal);
    float nextY=position.y-shift*closure;
    // Slide over the wet globe. A straight vertical squeeze would bury the
    // upper lid in the corneal apex as it travels towards the lower margin.
    float globe=.0138*.0138-x*x;
    float fromY=position.y-1.66845,toY=nextY-1.66845;
    float before=sqrt(max(0.,globe-fromY*fromY));
    float after=sqrt(max(0.,globe-toY*toY));
    position.z+=max(0.,after-before);
    position.y=nextY;
    vec3 lidNormal=normalize(vec3(sign(position.x)*x,toY,max(.005,after)));
    normal=normalize(mix(normal,lidNormal,closure*.82));
   }
   // Bound visual volume only. Segment lengths and hand/sole contacts remain unchanged.
   if(uSkinned==2&&iExtra.w==200.&&(humanMaterial==31||humanMaterial==32)){
    transferredCloth(position,normal,humanMaterial);
    shapePlayerGarment(position,normal,humanMaterial);
   }
   int fitMaterial=(humanMaterial==54||humanMaterial==55)?31:humanMaterial==56?32:humanMaterial;
   if(fitMaterial==31||fitMaterial==32||fitMaterial==3)morphConstitution(position,normal,vLook.x,humanMaterial==54);
   if(uSkinned==2&&iExtra.w==200.&&humanMaterial==54)flexUrbanJacket(position,normal,vLook.x,vTraits.w);
   if(fitMaterial==40||fitMaterial==31)morphCervical(position,normal,fitMaterial,vLook.w*.09+vLook.x*.055);
   if(humanMaterial==40)morphPlayerFace(position,normal,vLook.y);
   if((humanMaterial==46||humanMaterial==47)&&vLook.z!=1.&&aGroomMorph.x>0.){
    vec3 radial=position-vec3(0.,1.68,-.012);
    float radius=length(radial),travel=vTraits.y*.014*aGroomMorph.x;
    vec3 direction=radial/radius,gradient=vTraits.y*aGroomMorph.yzw;
    // Inverse transpose of a radial offset whose length depends on local thickness.
    vec3 correction=gradient-(travel/radius)*direction;
    normal=normalize(normal-correction*dot(normal,direction)/(1.+dot(gradient,direction)));
    position+=direction*travel;
   }
   if(uSkinned==2&&iExtra.w==200.&&humanMaterial==34&&dot(iColor.rgb,vec3(1.))<.12)
    adaptPupil(position,normal);
   if(int(aJoints.x)==4&&(humanMaterial==41||humanMaterial==34)){
    float gt=(uTime+iExtra.z*7.)/2.4,cell=floor(gt),fade=smoothstep(0.,.075,fract(gt));
    vec2 from=vec2(sin((cell-1.)*12.71+iExtra.z*4.3),cos((cell-1.)*7.91+iExtra.z*5.6));
    vec2 to=vec2(sin(cell*12.71+iExtra.z*4.3),cos(cell*7.91+iExtra.z*5.6));
    vec2 angle=mix(from,to,fade)*vec2(.047,.019),co=cos(angle),si=sin(angle);
    mat3 gaze=mat3(co.x,0.,-si.x,0.,1.,0.,si.x,0.,co.x)*mat3(1.,0.,0.,0.,co.y,si.y,0.,-si.y,co.y);
    vec3 centre=vec3(sign(position.x)*.03365,1.66845,.0892);
    position=centre+gaze*(position-centre);normal=gaze*normal;
   }
   // Keep socket position in head space after gaze/lid travel, before neck fitting and skinning.
   // Iris pigment remains attached to the eyeball through vSurface.
   if(uSkinned==2&&iExtra.w==200.&&(humanMaterial==34||humanMaterial==41||humanMaterial==40))
    vEyeSocket=vec3(position.xy,lidClosure(uTime,iExtra.z));
   if(uSkinned==2){
    float drop=.045-clamp(vTraits.x,-1.,1.)*.012;
    bool hairPart=humanMaterial==46||humanMaterial==47;
    float w=hairPart?1.:fittedNeckWeight(position.y),slope=hairPart?0.:fittedNeckSlope(position.y);
    normal=normalize(vec3(normal.x,normal.y/max(.1,1.-drop*slope),normal.z));position.y-=drop*w;
    vec4 skin=deformDual(position,normal);
    if(iExtra.w==200.&&humanMaterial==54)jacketMotion(position,normal,skin,vLook.x);
   }
   else{mat4 skin=uBones[int(aJoints.x)]*aWeights.x+uBones[int(aJoints.y)]*aWeights.y+uBones[int(aJoints.z)]*aWeights.z+uBones[int(aJoints.w)]*aWeights.w;position=(skin*vec4(position,1.)).xyz;normal=normalize(mat3(skin)*normal);}
  }
  if(int(iScale.w+.1)==36){float wind=sin(uTime*1.18+iPosition.x*.31+iPosition.z*.22+position.y*.85);position.x+=wind*.025*max(position.y-2.,0.);position.z+=sin(uTime*.91+position.x*2.4)*.018*max(position.y-2.,0.);}
  vLocal=position*iScale.xyz;
  if(iExtra.w>=100.&&iExtra.w<=103.){
   float d=iExtra.z;int side=int(iExtra.w-100.+.1);float f=0.;
   if(side==0||side==1){float signZ=side==0?1.:-1.;f=smoothstep(.45,2.16,vLocal.z*signZ);vLocal.z-=signZ*f*d*.54;}
   else{float signX=side==2?-1.:1.;f=smoothstep(.28,.95,vLocal.x*signX);vLocal.x-=signX*f*d*.17;}
   vLocal.y+=f*d*(sin(vLocal.x*13.+vLocal.z*8.)*.055-.04);
  }
  vWorld=rot*vLocal+iPosition.xyz+uChunkOffset;
  vNormal=normalize(rot*(normal/max(iScale.xyz,vec3(.001))));vFace=normal;vUV=aUV;vColor=iColor;
  vMaterial=int(iScale.w+.1);vSeed=iExtra.z;vDetail=iExtra.w;vShadow=uLightVP*vec4(vWorld,1.);vReflection=uReflectVP*vec4(vWorld,1.);
  gl_Position=uVP*vec4(vWorld,1.);
 }`;
 const BROW_EDGE=`uniform sampler2D uBrowFibres;
 bool browGap(vec2 uv){return texture(uBrowFibres,uv).g<.44;}`;
 // Material 46 stores U across a lock and V along its length. Material 47
 // stores unwrapped scalp longitude and crown-to-hairline V. Keep every
 // scalp frequency integral so the colour and silhouette meet at the seam.
 const GROOM_SURFACE=`
 float strandWave(float phase){
  // Average a strand to its mean once a pixel spans a whole period.
  float footprint=fwidth(phase);
  return cos(6.2831853*phase)*(1.-smoothstep(.24,.85,footprint));
 }
 float lockPhase(vec2 uv){
  return uv.x*13.+.31*sin(4.7*uv.y+2.8*uv.x)+.12*sin(8.1*uv.y-4.*uv.x);
 }
 float groomCoverage(bool locks,vec2 uv,vec3 bindPosition,float style){
  float vAA=max(.001,fwidth(uv.y));
  if(locks){
   float phase=lockPhase(uv);
   float strands=strandWave(phase);
   float group=strandWave(uv.x*3.+.19*uv.y);
   // Small bundles of fibres end at different lengths. The tuft is fullest
   // through its centre; the longest fibres extend beyond the neighbouring tips.
   float end=.922+.068*strands+.028*group-.053*abs(2.*uv.x-1.);
   float width=.447+.028*cos(10.*uv.y+3.*uv.x)+.025*strands;
   float across=width-abs(uv.x-.5);
   float uAA=max(.001,fwidth(uv.x));
   return smoothstep(-uAA,uAA,across)*smoothstep(-vAA,vAA,end-uv.y);
  }
  float angle=6.2831853*uv.x;
  float strand=strandWave(uv.x*337.+.53*sin(angle*29.)+.19*sin(angle*61.));
  float tuft=strandWave(uv.x*103.+.62*sin(angle*13.)+.16*sin(angle*37.));
  // Individual front hairs end within a narrow band. Long, regular notches
  // in the cap are visible as teeth in an oblique portrait.
  float end=.977+.0068*strand+.0045*tuft+.0016*strandWave(uv.x*23.);
  float margin=smoothstep(-vAA,vAA,end-uv.y);
  if(style!=0.&&style!=2.)return margin;
  // Keep the frontal hairline intact. Over the ear and at the nape, the shorter
  // hairs leave visible scalp between them for the last centimetres of the cut.
  vec2 radial=bindPosition.xz-vec2(0.,-.012);
  float side=1.-smoothstep(.42,.81,radial.y/max(.001,length(radial)));
  float taper=side*smoothstep(.76,.985,uv.y);
  if(taper<=.001)return margin;
  // Clippers leave short disconnected strokes. Offset each row and vary the
  // centre and inclination per tuft to avoid a regular comb of long dark bars.
  vec2 grid=uv*vec2(227.,119.);
  grid.x+=fract(floor(grid.y)*.618034)*.82;
  vec2 cell=floor(grid);cell.x=mod(cell.x,227.);
  float jitter=fract(sin(dot(cell,vec2(37.13,17.31)))*17237.65)-.5;
  vec2 p=fract(grid)-.5;
  p.x=p.x+.38*jitter+.31*jitter*p.y;
  p.y+=.17*jitter;
  float radius=mix(1.08,.048,taper);
  float aa=clamp(.48*max(fwidth(uv.x)*227.,fwidth(uv.y)*119.),.012,.42);
  return margin*(1.-smoothstep(radius-aa,radius+aa,length(p*vec2(1.26,.82))));
 }
 vec2 groomPigment(bool locks,bool buzz,vec2 uv){
  float strandPhase=locks?lockPhase(uv):uv.x*187.+.24*sin(uv.y*6.+6.2831853*uv.x*11.);
  float groupPhase=locks?uv.x*3.+.07*sin(uv.y*4.):uv.x*57.+.20*sin(uv.y*5.+6.2831853*uv.x*7.);
  float group=strandWave(groupPhase);
  float fibres=.64*strandWave(strandPhase)+.36*strandWave(strandPhase*2.+.31*cos(6.2831853*groupPhase));
  float body=.90+.14*smoothstep(.04,.80,uv.y);
  float pigment=body+(buzz?.045:.13)*group+(buzz?.075:.22)*fibres;
  float roughness=(buzz?.85:locks?.56:.65)-.048*group-.07*fibres;
  return vec2(pigment,roughness);
 }`;
 const FS=`#version 300 es
 precision highp float;
 flat in vec4 vTraits;flat in vec4 vLook;in vec3 vSurface;in vec3 vEyeSocket;in vec3 vWorld;in vec3 vNormal;in vec3 vLocal;in vec3 vFace;in vec2 vUV;in vec4 vColor;in vec4 vShadow;in vec4 vReflection;
 flat in int vMaterial;flat in float vSeed;flat in float vDetail;
 uniform sampler2D uPlayerCoatColor;uniform sampler2D uPlayerCoatNormal;uniform sampler2D uPlayerCoatOrm;
 uniform vec2 uMarketPedBodyUV;uniform vec2 uMarketEyeOrigins[3];uniform vec4 uMarketGazeMap[2];uniform vec4 uMarketBlinkMap;uniform float uMarketLidSkinOffset;uniform vec2 uMarketEyeSurface;uniform sampler2D uMarketPedAtlas;uniform sampler2D uMercadoAtlas;uniform int uMercadoLoaded;
 uniform sampler2D uSkinAlbedo;uniform sampler2D uSkinNormal;uniform sampler2D uSkinRoughness;
 uniform sampler2D uHandPigment;uniform bool uUseHandPigment;
 uniform float uStudio;uniform float uDaylight;uniform vec3 uEye;uniform vec3 uSun,uDirect,uHorizon,uZenith;uniform vec4 uLights[12];uniform vec3 uHeadPos;uniform vec3 uHeadDir;
 uniform sampler2D uShadow;uniform sampler2D uReflection;uniform sampler2D uSigns;uniform float uTime;uniform float uRain;uniform float uShadowTexel;uniform int uPass;uniform int uShadows;uniform int uLightCount;
 out vec4 frag;
 ${BROW_EDGE}
 ${GROOM_SURFACE}
 // Static batches prove that none of the detailed material paths is reachable.
 // The general program retains the original comparisons and every surface formula.
 bool detailMaterial(int material){
#ifdef DC_BASIC_MATERIALS
  return false;
#else
  return vMaterial==material;
#endif
 }
 float hash(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}
 float noise(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),mix(hash(i+vec2(0,1)),hash(i+1.),f.x),f.y);}
 vec3 unpack(vec3 c){return min(c/max(vec3(.012),1.-c),vec3(16.));}
 float shadow(vec3 n){
  if(uShadows==0)return 1.;vec3 p=vShadow.xyz/vShadow.w*.5+.5;
  if(p.x<.002||p.y<.002||p.x>.998||p.y>.998||p.z>1.)return 1.;
  float bias=max(.0009,.002*(1.-dot(n,uSun))),sum=0.;
  for(int x=-1;x<=1;x++)for(int y=-1;y<=1;y++){float depth=texture(uShadow,p.xy+vec2(x,y)*uShadowTexel).r;sum+=p.z-bias<=depth?1.:.2;}
  return sum/9.;
 }
 vec3 groomTangent=vec3(0.);float skinCoverage=0.;
 vec3 brdf(vec3 n,vec3 v,vec3 l,vec3 albedo,float rough,float metal){
  float nl=max(dot(n,l),0.),nv=max(dot(n,v),.025);vec3 h=normalize(v+l);
  float nh=max(dot(n,h),0.),vh=max(dot(v,h),0.),a=max(.045,rough*rough),a2=a*a;
  float den=nh*nh*(a2-1.)+1.;float d=a2/max(3.141593*den*den,.00001);
  float k=pow(rough+1.,2.)*.125;float g=(nv/(nv*(1.-k)+k))*(nl/(nl*(1.-k)+k));
  float dielectric=mix(.04,.028,skinCoverage);
  vec3 f0=mix(vec3(dielectric),albedo,metal),f=f0+(1.-f0)*pow(1.-vh,5.);
  vec3 spec=d*g*f/max(4.*nv*nl,.001);vec3 diffuse=(1.-f)*(1.-metal)*albedo/3.141593;
  if((detailMaterial(46)||detailMaterial(47))&&dot(groomTangent,groomTangent)>.5){
   // Offset the soft coloured lobe slightly from the narrow cuticle sheen.
   // The sign of the derivative tangent can reverse on a mirrored island;
   // orient growth from root to tip in the material setup below.
   float ht=dot(h,groomTangent);
   float primary=pow(max(0.,1.-ht*ht),mix(51.,22.,rough));
   float shifted=ht+.13;
   float secondary=pow(max(0.,1.-shifted*shifted),14.);
   spec=spec*.22+nh*(vec3(.013)*primary+sqrt(albedo)*.033*secondary);
  }
  // Clearcoat is a separate restrained lobe, not increased base-color saturation.
  if(vMaterial==5){float ca=.08*.08;float cd=ca/(3.141593*pow(nh*nh*(ca-1.)+1.,2.));spec+=vec3(.04+.96*pow(1.-vh,5.))*min(cd,30.)*.13;}
  if(skinCoverage>0.){
   // Energy-normalized wrap for the warm skin diffuse lobe. Specular retains the true incident cosine.
   vec3 width=vec3(.24,.16,.10);
   vec3 wrapped=max(vec3(0.),vec3(dot(n,l))+width)/((1.+width)*(1.+width));
   return diffuse*mix(vec3(nl),wrapped,skinCoverage)+min(spec,vec3(9.))*nl;
  }
  return (diffuse+min(spec,vec3(9.)))*nl;
 }
 // Surface-gradient bump uses rest-surface height with world derivatives. It stays
 // attached to skin under both skeletal rotation and character customization.
 vec3 surfaceBump(vec3 normal,float height){
  vec3 dx=dFdx(vWorld),dy=dFdy(vWorld),r1=cross(dy,normal),r2=cross(normal,dx);
  float det=dot(dx,r1);if(abs(det)<1e-12)return normal;
  return normalize(normal-sign(det)*(dFdx(height)*r1+dFdy(height)*r2)/max(abs(det),1e-12));
 }
 // The world rebases in 336 m steps. Use a wrapping lattice for the large
 // stains as well as the smaller aggregate so both survive sector changes.
 float pavingNoise(vec2 p,float cells){
  vec2 q=p*(cells/336.),i=floor(q),f=fract(q);
  f=f*f*(3.-2.*f);
  vec2 a=mod(i,cells),b=mod(i+1.,cells);
  return mix(mix(hash(a),hash(vec2(b.x,a.y)),f.x),mix(hash(vec2(a.x,b.y)),hash(b),f.x),f.y);
 }
 void streetSurface(inout vec3 base,inout vec3 n,inout float rough,out float wet){
  vec2 p=vWorld.xz;
  float footprint=max(max(fwidth(p.x),fwidth(p.y)),.0001);
  float grit=mix(pavingNoise(p,10080.),.5,smoothstep(.018,.073,footprint));
  float patchiness=pavingNoise(p,82.),stone=pavingNoise(p,860.);
  float wear=patchiness*.53+stone*.32+grit*.15;
  vec2 road=abs(mod(p+42.,84.)-42.);
  float fromAxis=min(road.x,road.y);
  float tracks=1.-smoothstep(.12,.5,abs(abs(fromAxis-4.1)-.84));
  float stripe=0.;
  if(vDetail==70.||vDetail==71.){
   vec2 lane=vDetail==70.?vec2(vLocal.x,road.y):vec2(vLocal.z,road.x);
   float width=.27+.45*min(footprint,.32);
   float bars=1.-smoothstep(.23,width,abs(fract(lane.y*.92)-.5));
   float crossing=1.-smoothstep(1.31,1.38+footprint,abs(abs(lane.x)-29.));
   stripe=crossing*bars*smoothstep(.54,.67,lane.y)*(1.-smoothstep(8.3,8.5,lane.y));
   stripe*=smoothstep(.17,.46,wear)*(1.-tracks*.28);
  }
  wet=uRain*smoothstep(.25,.67,wear+.08*tracks);
  base*=mix(.62,1.31,grit)*(.69+.57*patchiness)*(.86+.27*stone)*(1.-.2*tracks);
  base=mix(base,vec3(.56,.53,.44),stripe*.91)*(1.-.31*wet);
  rough=mix(.81,.165,wet);
  // Millimetre-scale relief and expanding impacts on the water film. Fade
  // the fine patterns well before they alias in a grazing road view.
  n=surfaceBump(n,((grit-.5)*.0014+(stone-.5)*.012)*(1.-.72*wet));
  if(uRain>.01){
   vec2 grid=p*2.5;
   float seed=hash(mod(floor(grid),840.));
   vec2 q=fract(grid)-.5+vec2(sin(seed*61.),cos(seed*48.))*.13;
   float age=fract(uTime*1.55+seed*13.),r=length(q);
   float wave=(r-age*.31)*35.;
   float ring=exp(-wave*wave)*sin(wave*2.4)*(1.-age)*(1.-smoothstep(.007,.025,footprint));
   n=normalize(n+vec3(q.x,0.,q.y)*ring*wet*.57);
  }
 }
 void slabSurface(inout vec3 base,inout vec3 n,inout float rough){
  vec2 p=vWorld.xz;
  vec2 tile=p/vec2(1.4,.84);
  vec2 edge=abs(fract(tile+.5)-.5)*vec2(1.4,.84);
  float size=max(.001,length(fwidth(p)));
  float seam=(1.-smoothstep(.003,.006+size,min(edge.x,edge.y)))*min(1.,.026/size);
  float grain=pavingNoise(p,8064.);
  float stain=pavingNoise(p,177.);
  float tint=hash(mod(floor(tile),vec2(240.,400.)));
  float wet=uRain*smoothstep(.26,.75,stain);
  base*=vec3(.98,.928,.864)*(.57+.21*tint+.14*grain+.21*stain)*(1.-.64*seam)*(1.-.35*wet);
  rough=mix(.86,.32,wet);
  n=surfaceBump(n,(grain-.5)*.001-.003*seam);
 }
 // The player's jacket and jeans are patterned in metres on the bind surface.
 // Seams remain attached when the creator changes the build or the limbs bend.
 float fabricBand(float distanceM,float halfWidth,float footprint){
  return (1.-smoothstep(halfWidth,halfWidth+footprint,abs(distanceM)))*
         min(1.,(2.*halfWidth)/footprint);
 }
 float fabricFalloff(float u){return exp(-u*u);}
 void playerJacket(vec3 p,float footprint,inout vec3 dye,inout float height,inout float rough){
  float x=abs(p.x),y=p.y;
  float torso=1.-smoothstep(.174,.225,x);
  float front=smoothstep(.015,.063,p.z),back=1.-smoothstep(-.065,-.014,p.z);
  // A two-piece back with a curved shoulder yoke; raglan panels turn
  // towards the underarm on the front instead of crossing the chest.
  float yoke=y-(1.344+.029*smoothstep(.0,.208,x)+.002*sin(p.x*29.));
  float raglan=x-(.076+.135*smoothstep(1.255,1.465,2.72-y));
  float shoulder=fabricBand(yoke,.0018,footprint)*back*(1.-smoothstep(.19,.23,x));
  float armhole=fabricBand(raglan,.0018,footprint)*front*smoothstep(1.238,1.267,y);
  float yokeEdge=fabricBand(yoke-.0045,.0014,footprint)*back*(1.-smoothstep(.19,.23,x));
  float panel=smoothstep(-.003,.003,yoke)*back*(1.-smoothstep(.19,.23,x));
  // Align the tape, welt and stitching with the existing closure hardware.
  float closure=front*(1.-smoothstep(1.437,1.455,y));
  float facing=(1.-smoothstep(.008,.011+footprint,x))*closure;
  float pocketLine=y-(1.110-.38*(x-.071));
  float pocketSpan=smoothstep(.066,.074,x)*(1.-smoothstep(.139,.148,x))*front;
  float welt=fabricBand(pocketLine,.006,footprint)*pocketSpan;
  float stitch=max(fabricBand(x-.012,.0008,footprint)*closure,
                   fabricBand(pocketLine+.008,.0008,footprint)*pocketSpan);
  float stitchFade=1.-smoothstep(.0015,.004,footprint);
  float hem=(1.-smoothstep(1.027,1.033,y))*torso;
  float rib=hem*(.5+.5*cos(p.x*1200.+p.z*720.))*(1.-smoothstep(.001,.004,footprint));
  // Pressed lower front and sleeve folds grow away from their anchor and
  // dissolve at the centre zipper; they have both a crown and a trough.
  float folds=sin((y-.991)*91.+x*39.+sin(x*29.)*1.2+p.z*18.)*
              fabricFalloff((y-1.045)/.080)*smoothstep(.025,.143,x)*torso;
  float elbowPhase=(y-1.117)*109.+p.z*74.+sin(y*29.+p.x*23.)*.8;
  float elbow=(.70*sin(elbowPhase)+.30*sin(2.12*elbowPhase+.9))*
              fabricFalloff((y-1.117)/.075)*smoothstep(.197,.245,x);
  // A shallow diagonal buckles from each side toward the free waist. The
  // centre placket and the sewn upper yoke hold their shape.
  float tensionLine=y-(1.16+.60*(x-.12)+.010*sin(p.x*16.));
  float tension=(fabricFalloff(tensionLine/.014)-.67*fabricFalloff((tensionLine+.018)/.012))*
                fabricFalloff((x-.150)/.055)*front;
  float drapeLine=x-(.118+.020*sin(y*15.+p.x*9.));
  float drape=(fabricFalloff(drapeLine/.019)-.68*fabricFalloff((drapeLine+.022)/.016))*
              fabricFalloff((y-1.145)/.138)*back;
  dye*=1.+panel*.06-shoulder*.17-armhole*.17+yokeEdge*.065-facing*.26
       -welt*.16+stitch*.15*stitchFade-hem*.14+rib*.045+folds*.055+elbow*.065+tension*.06+drape*.04;
  height+=panel*.00085-shoulder*.00031-armhole*.00036+welt*.00085-facing*.00052
         +yokeEdge*.00035+stitch*.00027*stitchFade+folds*.0024+elbow*.00095+tension*.0033+drape*.0042;
  rough=clamp(rough-panel*.065+hem*.035-facing*.10,.56,.95);
 }
 void playerDenim(vec3 p,float footprint,inout vec3 dye,inout float height,inout float rough){
  float x=abs(p.x),y=p.y;
  // Pants material also owns the jacket's zipper tape, pocket piping and
  // cuffs; only the leg and seat lie inside this region of the bind mesh.
  float body=1.-smoothstep(.183,.204,x);
  if(y>1.03||body==0.)return;
  float back=1.-smoothstep(-.077,-.025,p.z);
  // Five-pocket construction: a dipped rear pocket and its double-needle hem.
  float pocketX=x-.093;
  float lower=.797+.52*abs(pocketX)+pocketX*.12,upper=.904+pocketX*.09;
  float pocketDistance=max(abs(pocketX)-(.049+.006*smoothstep(.80,.90,y)),max(lower-y,y-upper));
  float pocket=(1.-smoothstep(-.001,.001+footprint,pocketDistance))*back;
  float piping=fabricBand(pocketDistance,.0016,footprint)*back;
  float needle=fabricBand(pocketDistance+.0044,.0009,footprint)*back;
  float side=smoothstep(.11,.146,x)*fabricBand(p.z+.009,.0016,footprint);
  float denimFold=(sin(y*88.+x*46.+p.z*33.)+.42*sin(y*151.-x*33.))*
                  (fabricFalloff((y-.469)/.067)+.68*fabricFalloff((y-.164)/.048));
  float wash=fabricFalloff((x-.108)/.050)*
             (fabricFalloff((y-.58)/.18)+.47*fabricFalloff((y-.86)/.12));
  float stitchFade=1.-smoothstep(.0015,.004,footprint);
  dye*=1.+body*(wash*.16+pocket*.085-piping*.22+needle*.26*stitchFade-side*.25+denimFold*.12);
  height+=body*(pocket*.0011-piping*.00045+needle*.00032*stitchFade-side*.0007+denimFold*.0012);
  rough=clamp(rough-body*(wash*.05+pocket*.025),.69,.95);
 }
 vec3 mappedNormal(vec3 normal,vec3 sampleNormal){
  vec3 p1=dFdx(vWorld),p2=dFdy(vWorld);vec2 t1=dFdx(vUV),t2=dFdy(vUV);
  normal=normalize(normal);
  float det=t1.x*t2.y-t1.y*t2.x;
  // An atlas may rotate, reflect or stretch a chart. Normal strength must not
  // inherit that stretch; reconstruct an orthonormal frame from its Jacobian.
  if(abs(det)<=max(length(t1)*length(t2)*1e-6,1e-20))return normal;
  vec3 tangent=(p1*t2.y-p2*t1.y)/det,alongV=(p2*t1.x-p1*t2.x)/det;
  tangent-=normal*dot(normal,tangent);
  if(dot(tangent,tangent)<1e-20)return normal;
  tangent=normalize(tangent);
  vec3 bitangent=cross(normal,tangent);
  float orientation=dot(bitangent,alongV);
  if(abs(orientation)<1e-20)return normal;
  return normalize(mat3(tangent,bitangent*sign(orientation),normal)*sampleNormal);
 }
 void sampleStreetPBR(sampler2D atlas,vec2 uv,float stride,inout vec3 base,inout vec3 n,inout float rough,inout float metal){
  vec2 dx=dFdx(uv),dy=dFdy(uv);
  if(stride==.25){
   // The old body/finger swatches have four texels of border (max mip 2).
   // Only the independent orbital tile uses the longer chain at street distances.
   vec2 size=vec2(textureSize(atlas,0));
   float cap=4./max(4.,max(length(dx*size),length(dy*size)));
   dx*=cap;dy*=cap;
  }
  base=pow(textureGrad(atlas,uv,dx,dy).rgb,vec3(2.2));
  vec3 orm=textureGrad(atlas,uv+vec2(0.,stride),dx,dy).rgb;
  rough=clamp(orm.g,.06,1.);metal=orm.b;
  n=mappedNormal(n,textureGrad(atlas,uv+vec2(0.,2.*stride),dx,dy).rgb*2.-1.);
 }
 // Quartic fit in metres to the upper opening of the HM08 head. The lateral
 // canthus sits higher than the medial one, mirrored separately for both eyes.
 float upperLidMargin(float x){
  float t=(abs(x)-.03365)/.012;
  float t2=t*t;
  return 1.67240+.00027*t-.00227*t2-.00151*t2*t2;
 }
 float coveredSocket(float x,float y,float closure,bool skin){
  float lateral=abs(x)-.03365;
  float margin=mix(upperLidMargin(x),1.6669+.055*lateral,closure);
  float gap=margin-y;
  if(skin){
   // The supratarsal fold sits just above the lid instead of tinting the brow or cheek.
   float span=1.-smoothstep(.009,.015,abs(lateral));
   return .36*span*smoothstep(-.007,-.0037,gap)*(1.-smoothstep(-.0020,.0002,gap))*(1.-.72*closure);
  }
  // Angular visibility of the hemisphere beyond a projecting lid. The nasal
  // and temporal recesses have a longer overhang than the corneal pole.
  float overhang=mix(.0024,.0041,smoothstep(.004,.011,abs(lateral)));
  float clear=max(0.,gap);
  float opening=clear*inversesqrt(clear*clear+overhang*overhang);
  return .66*(1.-smoothstep(.04,.94,opening));
 }
 float socketVisibility(float coverage,float lightHeight){
  return 1.-coverage*clamp(.53+.95*lightHeight,.14,.96);
 }
 // Work in the frontal donor chart attached to the bind-space face. Lashes
 // advance with the lid margin; only the skin behind them unfolds.
 float lidSourceGap(float gap,float depth,float travel){
  const float lash=2.;
  return min(gap,lash)+max(0.,gap-lash)*(depth-lash)/(depth+travel-lash);
 }
 vec3 residentLids(vec3 pigment,vec2 eyeUV,float y,float row,vec2 gx,vec2 gy,float closure){
  const float atlasHeight=2048.;
  vec4 contour=textureLod(uMarketPedAtlas,vec2(eyeUV.x,1.-row/atlasHeight),0.);
  if(contour.a<.99)return pigment;
  vec2 edges=contour.rg*(255./4.);
  float travel=closure*(edges.y-edges.x);
  if(travel<=0.)return pigment;
  vec2 movement=travel*vec2(uMarketBlinkMap.w,1.-uMarketBlinkMap.w);
  vec2 rim=edges+movement*vec2(1.,-1.);
  vec2 gap=vec2(rim.x-y,y-rim.y);
  vec2 depth=uMarketBlinkMap.yz;
  float aa=clamp((abs(gx.y)+abs(gy.y))*atlasHeight*.5,.5,5.);
  vec2 weight=smoothstep(vec2(-aa),vec2(aa),gap);
  weight*=1.-smoothstep(depth+movement-1.,depth+movement,gap);
  weight*=smoothstep(0.,1.,travel);
  vec3 result=pigment*(1.-weight.x-weight.y);
  if(weight.x>0.){
   float sourceGap=lidSourceGap(max(0.,gap.x),depth.x,movement.x);
   float sourceY=edges.x-sourceGap;
   vec4 skin=textureGrad(uMarketPedAtlas,eyeUV+vec2(0.,(y-sourceY)/atlasHeight),gx,gy);
   vec3 upper=skin.rgb/max(skin.a,.001);
   // The original open-eye photograph holds a dark shadow beneath the fold.
   // The uncovered lid carries the same donor's exposed periorbital skin.
   float unfold=smoothstep(0.,6.,movement.x)*smoothstep(1.,3.5,gap.x)*
                (1.-smoothstep(depth.x+movement.x-6.,depth.x+movement.x,gap.x));
   if(unfold>0.){
    float skinRow=row+uMarketLidSkinOffset+clamp(sourceGap,0.,depth.x);
    vec4 exposed=textureLod(uMarketPedAtlas,vec2(eyeUV.x,1.-skinRow/atlasHeight),0.);
    upper=mix(upper,exposed.rgb/max(exposed.a,.001),unfold);
   }
   result+=weight.x*upper;
  }
  if(weight.y>0.){
   float sourceY=edges.y+lidSourceGap(max(0.,gap.y),depth.y,movement.y);
   vec4 skin=textureGrad(uMarketPedAtlas,eyeUV+vec2(0.,(y-sourceY)/atlasHeight),gx,gy);
   result+=weight.y*skin.rgb/max(skin.a,.001);
  }
  return result;
 }
 void main(){
  if(uPass==1&&vWorld.y<.025)discard;
  bool groom=detailMaterial(42)||(detailMaterial(33)&&(vSurface.y>1.706||vSurface.z<.04));
  if(groom&&detailMaterial(42))discard;
  if(detailMaterial(46)||detailMaterial(47)){
   if(groomCoverage(detailMaterial(46),vUV,vSurface,vLook.z)<.5)discard;
  }
  // Render aperture removes the closed shell behind the separately articulated driver door.
  if(vMaterial==5&&vColor.a<-.04&&vSurface.x<-.65&&vSurface.y>.52&&vSurface.y<1.05&&vSurface.z>-.95&&vSurface.z<.81)discard;
  if(detailMaterial(37)){vec2 p=(vUV-.5)*2.;float f=1.-smoothstep(.06,1.,dot(p,p));if(f<.001)discard;frag=vec4(vColor.rgb,f*f*vColor.a);return;}
  if(vMaterial==9){
   vec2 q=(vUV-.5)*2.;float r=dot(q,q);float turbulent=noise(vUV*5.+vec2(vSeed,uTime*.18));
   float alpha=(1.-smoothstep(.05,1.,r))*(.35+turbulent*.65)*vColor.a;
   if(alpha<.008)discard;vec3 smoke=vColor.rgb*(.70+turbulent*.38);
   frag=vec4(smoke,alpha);return;
  }
  vec3 n=normalize(vNormal),view=normalize(uEye-vWorld),base=vColor.rgb,emission=vMaterial==${shopDisplay.material}?vec3(0.):base*max(vColor.a,0.);float rough=.66,metal=0.;
  if((detailMaterial(50)||detailMaterial(51))&&uMercadoLoaded==1){
   // Each of the six 640px tiles includes an eight-texel extruded border.
   vec2 tile=(vec2(8.5)+clamp(vUV,0.,1.)*623.)/640.;
   vec2 uv=(tile+vec2(detailMaterial(50)?0.:1.,0.))/vec2(2.,3.);
   sampleStreetPBR(uMercadoAtlas,uv,1./3.,base,n,rough,metal);
  }
  float orbitBounce=0.;
  skinCoverage=(detailMaterial(30)||detailMaterial(40))?1.:0.;
  if(detailMaterial(52)){
   if(uMarketPedBodyUV.x>0. && vUV.y>uMarketPedBodyUV.y){
    vec2 bodyUV=vec2(vUV.x,1.-(1.-vUV.y)*uMarketPedBodyUV.x);
    // The resident and the urban cut come from the same 4K donor. These are its full 1K maps.
    vec3 pigment=texture(uPlayerCoatColor,bodyUV).rgb;
    // Three original UV islands meet across the brow and lids. Their 4K donor
    // crops share the fourth tile above the three fallback maps in unit 11.
    vec2 sourcePixel=vec2(bodyUV.x,1.-bodyUV.y)*4096.;
    vec2 scale=vec2(1./512.,-1./2048.);
    vec2 dx=dFdx(sourcePixel)*scale,dy=dFdy(sourcePixel)*scale;
    // Bind-space derivatives stay continuous across the original three UV charts.
    vec2 frontScale=uMarketGazeMap[1].z*vec2(scale.x,-scale.y);
    vec2 gx=dFdx(vSurface.xy)*frontScale,gy=dFdy(vSurface.xy)*frontScale;
    float orbitalCoverage=0.;
    // A coarse mip can straddle a neighboring body island in the same UV crop.
    // Gate by the bind-space face so the detail follows the head through both LODs.
    if(vSurface.y>1.66 && vSurface.y<1.78 && abs(vSurface.x)<.11 && vSurface.z>.015){
     for(int i=0;i<3;i++){
      vec2 local=sourcePixel-uMarketEyeOrigins[i];
      if(all(greaterThanEqual(local,vec2(0.)))&&all(lessThan(local,vec2(256.)))){
       vec2 tilePixel=local+vec2(i%2,i/2)*256.;
       vec4 detail=textureGrad(uMarketPedAtlas,vec2(0.,1.)+tilePixel*scale,dx,dy);
       pigment=pigment*(1.-detail.a)+detail.rgb;orbitalCoverage=detail.a;
      }
     }
     vec2 eyeCenter=vec2(sign(vSurface.x)*uMarketGazeMap[1].x,uMarketGazeMap[1].y);
     vec2 localEye=vSurface.xy-eyeCenter;
     float gaze=vColor.r-1.,closure=1.-vColor.g;
     if((abs(gaze)>.00001 || closure>.00001) && orbitalCoverage>.001 && abs(localEye.x)<.022 && abs(localEye.y)<.010){
      vec2 center=vSurface.x<0.?uMarketGazeMap[0].xy:uMarketGazeMap[0].zw;
      vec2 eyeUV=vec2(0.,1.)+center*scale+localEye*frontScale;
      if(abs(gaze)>.00001 && abs(localEye.y)<.008){
       vec4 front=textureGrad(uMarketPedAtlas,eyeUV,gx,gy);
       // The authored displacement falls to zero along each lid and canthus.
       float travel=clamp((front.a*255.-128.)/127.,0.,1.);
       if(travel>0.){
        vec4 moved=textureGrad(uMarketPedAtlas,eyeUV-vec2(gaze*travel*frontScale.x,0.),gx,gy);
        vec3 delta=moved.rgb/max(moved.a,.001)-front.rgb/front.a;
        pigment=clamp(pigment+delta,0.,1.);
       }
      }
      if(closure>.00001){
       float y=uMarketGazeMap[1].w-localEye.y*uMarketGazeMap[1].z;
       pigment=residentLids(pigment,eyeUV,y,center.y+uMarketBlinkMap.x,gx,gy,closure);
      }
     }
    }
    base=mix(pigment/12.92,pow((pigment+.055)/1.055,vec3(2.4)),greaterThan(pigment,vec3(.04045)));
    vec3 orm=texture(uPlayerCoatOrm,bodyUV).rgb;
    vec3 tangentNormal=texture(uPlayerCoatNormal,bodyUV).rgb*2.-1.;
    float variance=max(0.,1.-dot(tangentNormal,tangentNormal));
    rough=clamp(pow(pow(orm.g,4.)+.10*variance,.25),.06,1.);
    // Locate exposed facial skin on the bind mesh; the eye opening and neutral fabrics keep their source response.
    vec2 orbit=vec2(abs(vSurface.x)-.034,vSurface.y-1.721)/vec2(.025,.010);
    // The resident atlas already includes a dark brow shadow. Restore a
    // little diffuse skylight inside the moving eye patch only.
    orbitBounce=orbitalCoverage*(1.-smoothstep(.30,1.8,dot(orbit,orbit)));
    skinCoverage=smoothstep(1.55,1.62,vSurface.y)*smoothstep(.6,1.4,dot(orbit,orbit))*
                 smoothstep(.045,.16,pigment.r-pigment.g)*smoothstep(.16,.34,pigment.r);
    metal=orm.b*(1.-skinCoverage);
    // The donor's jacket and face share a map. Keep the leather response
    // outside the facial mask and soften the isolated nose/brow highlights.
    rough=mix(rough,max(rough,.47),skinCoverage);
    tangentNormal.xy*=1.-.26*skinCoverage;
    // Shallow eyelid skin has much softer relief than the leather on the same
    // donor. The full slope creates a hard silver facet at the medial canthus.
    tangentNormal.xy*=mix(1.,uMarketEyeSurface.x,orbitalCoverage);
    rough=mix(rough,max(rough,uMarketEyeSurface.y),orbitalCoverage);
    n=mappedNormal(n,tangentNormal);
   }else{
    vec2 tile=(vec2(4.5)+clamp(vUV,0.,1.)*503.)/512.;
    sampleStreetPBR(uMarketPedAtlas,tile/vec2(1.,4.),.25,base,n,rough,metal);
   }
  }
  if(detailMaterial(54)||detailMaterial(55)||detailMaterial(56)||detailMaterial(57)){
   base=pow(texture(uPlayerCoatColor,vUV).rgb,vec3(2.2));
   vec3 orm=texture(uPlayerCoatOrm,vUV).rgb;
   rough=clamp(orm.g,.06,1.);metal=orm.b;
   n=mappedNormal(n,texture(uPlayerCoatNormal,vUV).rgb*2.-1.);
   if(detailMaterial(54)||detailMaterial(56)){
    // Recover the source's fold and weave contrast while replacing its pigment.
    // Overcast midtones sampled on the source back panel and front thigh in linear RGB.
    float grey=dot(base,vec3(.2126,.7152,.0722)),reference=detailMaterial(54)?.027:.040;
    float relative=grey/reference;
    // Compress hot albedo highlights. Preserve the pale edge/silver hardware rather than dyeing it cyan.
    float reflectance=relative/(.64+.36*relative);
    float dye=(1.-smoothstep(.25,.8,metal))*(1.-smoothstep(.11,.32,grey));
    base=mix(base,vColor.rgb*(.82*reflectance),dye);
   }
  }
  float grain=noise(vWorld.xz*85.)*.08;
  if(vDetail>=100.&&vDetail<=103.&&vSeed>.05){vec3 gn=normalize(cross(dFdx(vWorld),dFdy(vWorld)));if(dot(gn,n)<0.)gn=-gn;n=normalize(mix(n,gn,clamp(vSeed*.62,0.,.62)));}
  if(vMaterial==0||vMaterial==${shopDisplay.material}){base*=.91+noise((vWorld.xz+vWorld.y)*12.)*.15;}
  if(vMaterial==1){
   // Details 4 and 5 share the storefront's bay count in the seed fraction.
   bool shop=vDetail==4.,office=vDetail==1.||vDetail==7.;
   float bays=vDetail>=4.&&vDetail<=5.?floor(fract(vSeed)*10.+.5):(office?9.:7.);
   if(vDetail==5.){
    float repeatX=vUV.x*bays*3.,aa=min(.22,fwidth(repeatX)*.55);
    float canvas=1.-smoothstep(.215-aa,.216+aa,abs(fract(repeatX)-.5));
    float striped=step(.50,hash(floor(vSeed)+vec2(1.,7.)));
    base=mix(base,vec3(.64,.548,.381),canvas*striped*.86);
    rough=.91;
   }else if(abs(vFace.y)<.5){
    bool side=abs(vFace.x)>.5;
    // The bevelled towers have independent quads along a single facade.
    float along=vDetail==7.?(side?vLocal.z:vLocal.x)*.47:(vUV.x-.5)*bays;
    vec2 grid=vec2(along+.5,shop?vUV.y:(vWorld.y-3.93)/3.05);
    vec2 cell=floor(grid),f=fract(grid);
    float aa=clamp(max(fwidth(grid.x),fwidth(grid.y))*.58,.001,.23);
    float detail=1.-smoothstep(.018,.09,aa);
    float tenant=hash(cell+vec2(floor(vSeed),sign(n.x+n.z)*23.+(side?8.:0.)));
    float w=shop?.486:office?.448:vDetail==2.?.342:.304;
    float sill=shop?.031:office?.166:.225;
    float head=shop?.976:.872;
    float edge=min(w-abs(f.x-.5),min(f.y-sill,head-f.y));
    // vSurface.y runs from -0.5 to +0.5. Test remaining headroom in
    // metres, cross-multiplied so the mid-plane never divides by zero.
    float fits=step((head+.05-f.y)*3.05*abs(vSurface.y),(.5-vSurface.y)*abs(vLocal.y));
    float faceMask=shop?step(.5,vFace.z):step(0.,cell.y)*fits;
    float recess=smoothstep(-.037-aa,-.037+aa,edge)*faceMask;
    float pane=smoothstep(-aa,aa,edge)*faceMask;
    float bar=min(abs(f.x-.5),abs(f.y-(shop?.772:.712)));
    float frame=(1.-smoothstep(.009-aa,.009+aa,bar))*detail;
    float window=pane*(1.-frame);
    // The rear shade shifts behind the outer iron frame at grazing angles.
    float shift=shop?.096:.043;
    vec2 back=f-vec2(view.x*n.z-view.z*n.x,view.y)*shift/max(.38,dot(n,view));
    float curtain=smoothstep(.76-.43*tenant,.774-.43*tenant,back.y);
    float shadowEdge=mix(.55,1.,smoothstep(.0,.11,edge));
    float fabric=mix(1.,.60+.17*cos(back.x*39.)*detail,curtain);
    float glow=shop?.42+.31*tenant:step(.72,tenant)*(.24+.47*fract(tenant*37.));
    vec3 tint=mix(vec3(1.,.625,.305),vec3(.54,.765,.845),step(.91,tenant));
    if(shop){
     // Painted display shelves recede behind the window. Leave the door clear.
     float shelf=step(.5,abs(cell.x))*step(.85,fract(back.y*3.6))*detail;
     float rack=step(.5,abs(cell.x))*step(.43,fract(back.x*5.+tenant))*step(.50,fract(back.y*3.6))*detail;
     fabric*=1.-max(shelf*.77,rack*.50);
    }
    emission+=tint*glow*window*fabric*shadowEdge*(.50+.50*f.y)*(1.-smoothstep(.10,.65,uDaylight));
    vec3 glass=mix(vec3(.039,.076,.096),vec3(.17,.185,.171),curtain*.7);
    glass*=fabric*shadowEdge*(.72+.34*f.y);
    float ledge=1.-smoothstep(.0,.13,f.y);
    base*=.85+noise(vLocal.xy*.34+vLocal.z)*.19;
    base*=1.-ledge*.32*faceMask;
    base=mix(base,vec3(.056,.067,.07),recess);
    base=mix(base,glass,window);rough=mix(.72,.22,window);metal=window*.48;
   }
  }
  float wet=0.;
  if(vMaterial==0 && n.y>.95 && abs(vWorld.y-.1475)<.0031)slabSurface(base,n,rough);
  if(vMaterial==2)streetSurface(base,n,rough,wet);
  if(vMaterial==3){
   rough=.30;metal=.38;
   if(vDetail==204.){
    // Fine machining along the long axis and broader uneven steel patina.
    vec2 tool=vec2(vLocal.x+vLocal.y,vLocal.z);
    float fine=(noise(tool*vec2(1750.,16.))-.5)*(1.-smoothstep(.00035,.0016,fwidth(tool.x)));
    float temper=noise(tool*31.)-.5;
    rough=clamp(.35+.19*fine+.16*temper,.2,.54);metal=.69;
    base*=vec3(.94,.98,1.)*(1.+.19*fine+.16*temper);
   }
  }
  if(vMaterial==4){
   rough=.88;
   if(vDetail==105.){
    // The wheel spins about local X. Cut the channels and shoulder blocks
    // into its bind-space tread, with coverage filtered by pixel footprint.
    float x=abs(vLocal.x),arc=atan(vLocal.y,vLocal.z+.00001)*10.1859;
    float along=abs(fract(arc+.86*smoothstep(.044,.10,x))-.5);
    float width=max(.0005,fwidth(x));
    float channels=1.-smoothstep(.002,.004+width,abs(abs(x-.033)-.017));
    float blocks=(1.-smoothstep(.039,.14,along))*smoothstep(.029,.068,x);
    float grooves=max(channels,blocks)*min(1.,.007/width)*(1.-smoothstep(.084,.115,x));
    base*=.69+.34*smoothstep(.035,.115,x)-.54*grooves;
    rough=.76+.15*grooves;
    n=surfaceBump(n,-.0023*grooves);
   }else base*=.65+noise(vWorld.xz*17.)*.4;
  }
  if(vMaterial==5){rough=.265;metal=.56;
   if(vDetail>=100.&&vDetail<=104.){
    rough=.235-.058*uRain;metal=.43;
    float fine=noise((vLocal.xy+vLocal.z)*180.)-.5;
    base*=(.95+.09*fine)*(1.-.27*pow(1.-max(0.,dot(n,view)),3.));
   }else base*=.965+grain*.45;
  }
  if(vMaterial==6){if(dot(n,view)<0.)n=-n;rough=.16;metal=.06;base=vec3(.021,.037,.046)+base*.10;}
  if(vMaterial==7){rough=.12;metal=.35;n=normalize(n+vec3(sin(vWorld.z*.7+uTime*.6)*.07,0.,sin(vWorld.x*.42+uTime*.4)*.055));}
  if(vMaterial==8){rough=.92;base*=.65+noise(vWorld.xy*43.)*.35;}
  if(vMaterial>=10&&vMaterial<26){
   int idx=vMaterial-10;vec2 uv=(vUV+vec2(float(idx%4),float(3-idx/4)))/4.;vec3 tex=texture(uSigns,uv).rgb;
   base=vec3(.025,.035,.039);if(vFace.z>.5){emission+=tex*vColor.rgb*3.;base+=tex*.12;}rough=.3;
  }
  // Material-specific microstructure. Frequencies fade out with distance to avoid shimmer.
  float detailFade=1.-smoothstep(4.,16.,length(uEye-vWorld));
  if(detailMaterial(30)){
   if(uUseHandPigment){
    // Native HM08 UV, bottom-left origin. The forearm is a separate chart.
    vec2 chart=(2048.*vUV-vec2(1158.,12.))/vec2(416.,400.);
    float gain=(texture(uHandPigment,chart).r*255.-128.)/256.;
    if(vUV.y<.20)base*=1.+gain;
   }
   float sx=sign(vSurface.x),back=smoothstep(-.004,.012,sx*(vSurface.x-sx*.2637));
   float palm=(1.-back)*(1.-smoothstep(.01,.08,abs(vSurface.y-.84)));
   float pores=noise(vSurface.yz*560.),fine=noise(vSurface.yz*1300.);
   float crease=0.;
   for(int finger=0;finger<4;finger++){
    float z=finger==0?.023:finger==1?.003:finger==2?-.017:-.034;
    float y=finger==0?.768:finger==1?.760:finger==2?.768:.790;
    float fz=(vSurface.z-z)/(finger==3?.0068:.0083);
    float mask=exp(-fz*fz*1.8);
    crease+=mask*(exp(-pow((vSurface.y-y+.0019*fz*fz)/.0012,2.))+.65*exp(-pow((vSurface.y-y+.021+.0015*fz*fz)/.0011,2.)));
   }
   // Life/heart/head folds are subtle curved palm grooves, not dark painted lines.
   float life=exp(-pow((vSurface.z-(.030-.028*pow((vSurface.y-.828)/.048,2.)))/.0013,2.));
   float crossPalm=exp(-pow((vSurface.y-.827-vSurface.z*.21)/.0011,2.))+.6*exp(-pow((vSurface.y-.807+vSurface.z*.12)/.0012,2.));
   crease+=palm*(life+crossPalm)*.65;
   float poreAA=1.-smoothstep(.15,1.,max(length(dFdx(vSurface)),length(dFdy(vSurface)))*950.);float height=((pores-.5)*.000045+(fine-.5)*.000015-crease*.000075)*detailFade*poreAA;
   n=surfaceBump(n,height);rough=mix(.57,.74,palm)+.035*(pores-.5);
   base*=.982+.025*pores;float pad=(1.-smoothstep(.752,.824,vSurface.y));base*=mix(vec3(1.),vec3(1.035,.978,.957),pad);base=mix(base,base*vec3(1.08,1.045,1.028)+vec3(.006,.003,.002),palm*.60);
   base*=1.-min(crease,.9)*.045*detailFade;
  }
  if(detailMaterial(44)){
   rough=.31+.035*noise(vSurface.yz*370.);metal=0.;
   float striae=sin(vSurface.z*4200.)*.000013*detailFade;n=surfaceBump(n,striae);
   base*=1.025+.018*noise(vSurface.yz*150.);
  }
  if(detailMaterial(31)||detailMaterial(32)){
   // Woven height in rest space, derivative-filtered instead of world-axis normal noise.
   vec2 cloth=vec2(vSurface.x+vSurface.z*.36,vSurface.y);
   float pixel=max(length(dFdx(cloth)),length(dFdy(cloth))),aa=1.-smoothstep(.00045,.0019,pixel);
   float weave=sin(cloth.x*2450.)*sin(cloth.y*2600.),twill=sin((cloth.x+cloth.y*.6)*1600.);
   float wear=noise(cloth*72.);base*=.98+(wear-.5)*.045+weave*.016*aa;
   rough=clamp((detailMaterial(31)?.83:.9)+(wear-.5)*.045,.7,.94);
   float clothHeight=(weave*.000010+twill*.000006)*aa;
   // Slot zero in the native actor palette belongs to the customizable player.
   if(vDetail==200.){
    float footprint=clamp(max(length(dFdx(vSurface)),length(dFdy(vSurface))),.00065,.01);
    if(detailMaterial(31))playerJacket(vSurface,footprint,base,clothHeight,rough);
    else playerDenim(vSurface,footprint,base,clothHeight,rough);
   }
   n=surfaceBump(n,clothHeight*detailFade);
  }
  float browOpacity=1.;
  if(detailMaterial(33)){
   vec2 fibres=texture(uBrowFibres,vUV).rg;
   if(fibres.g<.005)discard;
   base*=fibres.r;rough=.78;browOpacity=fibres.g;
  }
  if(detailMaterial(46)||detailMaterial(47)){
   if(!gl_FrontFacing)n=-n;
   bool locks=detailMaterial(46),buzz=vLook.z==1.;
   vec2 hair=groomPigment(locks,buzz,vUV);
   base*=hair.x;rough=hair.y;
   // UV-v follows root to tip. Recover its direction after skeletal and volume deformation.
   vec3 alongV=dFdx(vUV.x)*dFdy(vWorld)-dFdy(vUV.x)*dFdx(vWorld);
   alongV*=sign(dFdx(vUV.x)*dFdy(vUV.y)-dFdy(vUV.x)*dFdx(vUV.y));
   alongV-=n*dot(n,alongV);
   float l2=dot(alongV,alongV);
   groomTangent=l2>1e-23?alongV*inversesqrt(l2):vec3(0.);
  }
  if(detailMaterial(40)){
   float jawGuard=smoothstep(.035,.092,vSurface.z)*smoothstep(1.530,1.549,vSurface.y);
   float faceBlend=max(smoothstep(1.537,1.605,vSurface.y),jawGuard);
   // The atlas contains the cervical pigment blend in canonical rest space.
   vec3 pigment=texture(uSkinAlbedo,vUV).rgb;
   // Define local pigment and roughness on the moving skin in metres. Keep
   // the diffuse map's fine feature boundaries and every appearance tint.
   vec2 p=vec2(abs(vSurface.x),vSurface.y);
   float front=smoothstep(.053,.088,vSurface.z);
   vec2 cheekUV=(p-vec2(.047,1.639))/vec2(.025,.024);
   float cheek=front*exp(-dot(cheekUV,cheekUV));
   vec2 noseUV=(p-vec2(.011,1.627))/vec2(.016,.013);
   float nose=front*exp(-dot(noseUV,noseUV));
   vec2 chinUV=(p-vec2(.007,1.569))/vec2(.023,.012);
   float chin=front*exp(-dot(chinUV,chinUV));
   vec2 lipUV=(p-vec2(0.,1.595))/vec2(.025,.008);
   float lip=front*(1.-smoothstep(.56,1.16,dot(lipUV,lipUV)))*smoothstep(.18,.28,pigment.r-pigment.g);
   // Reprojection leaves isolated dark flecks on the chin and nose wings.
   // Use a local mip there while keeping the pores in the separate normal map.
   vec3 localPigment=texture(uSkinAlbedo,vUV,1.7).rgb;
   float fleck=smoothstep(.008,.055,dot(localPigment-pigment,vec3(.30,.58,.12)));
   pigment=mix(pigment,localPigment,min(1.,chin+.48*nose)*fleck*.67);
   float perfusion=cheek*.047+nose*.026;
   pigment*=vec3(1.+perfusion*.60,1.-perfusion*.40,1.+perfusion*.10);
   pigment*=mix(vec3(1.),vec3(.97,.95,1.035),lip);
   // Calibrate the source to the same linear palette as the hands. Sampled
   // RGB medians differ between the neck chart and the forehead/cheeks.
   vec3 response=mix(vec3(.73,.79,.86),vec3(.64,.68,.70),faceBlend);
   // Darker tints already attenuate the source. Retain diffuse detail there.
   float tintWeight=smoothstep(.30,1.,vColor.r);
   response=mix(vec3(.95),response,tintWeight);
   vec2 orbit=(p-vec2(.03365,1.670))/vec2(.024,.013);
   float socket=front*exp(-dot(orbit,orbit));
   vec2 crease=(p-vec2(.006,1.579))/vec2(.022,.006);
   float fold=front*exp(-dot(crease,crease));
   pigment*=vec3(1.)-vec3(.11,.14,.13)*socket*mix(.25,.8,tintWeight)-vec3(.07)*fold;
   base=pow(pigment,vec3(2.2))*response*vColor.rgb;
   float neckRough=.64+.018*noise(vSurface.xy*170.);
   rough=mix(neckRough,clamp(texture(uSkinRoughness,vUV).r,.42,.80),faceBlend);
   rough=clamp(rough-.075*nose-.125*lip,.32,.80);
   // Source normal strength .30 was baked once into this atlas.
   vec3 map=texture(uSkinNormal,vUV).xyz*2.-1.;map.xy*=detailFade;map.z=max(.35,map.z);
   vec3 faceNormal=mappedNormal(n,normalize(map));
   float poreFade=1.-smoothstep(.12,.8,max(length(dFdx(vSurface)),length(dFdy(vSurface)))*650.);
   vec3 neckNormal=surfaceBump(n,(noise(vSurface.xz*570.)-.5)*.000028*detailFade*poreFade);
   n=normalize(mix(neckNormal,faceNormal,faceBlend));
  }
  if(detailMaterial(41)){
   vec2 q=vec2(abs(vSurface.x)-.03365,vSurface.y-1.66845)/.00525;
   float radius=length(q),angle=atan(q.y,q.x);
   float fibers=noise(q*5.+normalize(q+vec2(.0001))*10.)*.55+.45*noise(vec2(sin(angle)*29.,cos(angle)*29.)+radius*2.);
   float collarette=exp(-pow((radius-.54)/.16,2.));
   // The diffuse stroma scatters light below the clear corneal surface.
   base=mix(base,sqrt(base),.48)*(mix(.78,1.26,fibers)+.16*collarette);
   base*=1.-.47*smoothstep(.76,1.,radius);rough=.20;
  }
  if(detailMaterial(34)){
   rough=.17;
   if(dot(vColor.rgb,vec3(1.))>.12){
    float rim=smoothstep(.005,.011,abs(abs(vSurface.x)-.03365));
    base*=mix(vec3(.96,.98,1.),vec3(.96,.83,.78),rim);
   }
  }
  if(detailMaterial(35)){rough=.96;float bark=noise(vec2(vLocal.x*93.+vLocal.z*47.,vLocal.y*5.));base*=.72+bark*.42;}
  if(detailMaterial(36)){
   if(!gl_FrontFacing)n=-n;rough=.89;
   base*=.76+noise(vLocal.xz*8.+vLocal.y)*.48;
  }
  if(detailMaterial(42)){float coverage=1.-smoothstep(.88,.995,vUV.y);if(hash(floor(vSurface.xz*3800.)+floor(vSurface.y*2600.))>coverage)discard;}
  float socketCover=0.;
  if(vDetail==200.){
   if(detailMaterial(34)||detailMaterial(41))socketCover=coveredSocket(vEyeSocket.x,vEyeSocket.y,vEyeSocket.z,false);
   else if(detailMaterial(40)&&vSurface.z>.074&&vSurface.y>1.663&&vSurface.y<1.682)
    socketCover=coveredSocket(vEyeSocket.x,vEyeSocket.y,vEyeSocket.z,true);
  }
  float nv=max(dot(n,view),.025);vec3 sky=mix(vec3(.10,.12,.13),vec3(.26,.34,.40),n.y*.5+.5);
  // Use the same dielectric as the direct lobe. A rough skin surface
  // reflects a spread of sky directions even at grazing incidence.
  vec3 f0=mix(vec3(mix(.04,.028,skinCoverage)),base,metal);
  // A folded, rough textile spreads the sky reflection across the weave.
  // Keep the sharper grazing response of metallic fasteners.
  float fabric=(detailMaterial(32)||detailMaterial(54)||detailMaterial(56))?1.-smoothstep(.25,.8,metal):0.;
  vec3 grazing=mix(vec3(1.),max(vec3(1.-rough),f0),max(skinCoverage,fabric));
  vec3 fresnel=f0+(grazing-f0)*pow(1.-nv,5.);
  float awake=1.-smoothstep(.18,.78,uDaylight);
  float overcast=uRain*(1.-uStudio);
  float mid=smoothstep(.05,.94,uDaylight);
  vec3 re=reflect(-view,n);
  vec3 zenith=mix(vec3(.085,.133,.216),vec3(.35,.452,.57),mid);
  vec3 ground=mix(vec3(.045,.05,.061),vec3(.20,.17,.133),mid);
  vec3 fill=mix(ground,zenith,.5+.5*n.y)+uHorizon*.08;
  sky=mix(fill,mix(sky,vec3(.34,.42,.49)*(n.y*.25+.75),uDaylight),uStudio);
  vec3 light=base*sky*(1.-metal*.72+orbitBounce);
  // Angular sky and street reflection. Paint, windows and tyres follow the
  // moving vehicle. No screen texture is sampled outside the pavement pass.
  vec3 env=mix(ground*.73,mix(uHorizon,uZenith,smoothstep(.0,.72,re.y)),smoothstep(-.2,.04,re.y));
  bool carPanel=vDetail>=100.&&vDetail<=104.&&(vMaterial==5||vMaterial==6);
  if(carPanel){
   float bearing=atan(re.x,re.z+.00001)*3.81972;
   float roof=.15+.38*hash(vec2(floor(bearing),.5));
   float wall=smoothstep(-.09,.02,re.y)*(1.-smoothstep(roof-.06,roof+.02,re.y));
   vec2 cell=vec2(bearing*5.,re.y*39.);
   vec2 panes=abs(fract(cell)-.5);
   float lamps=step(.78,hash(floor(cell)))*step(max(panes.x,panes.y),.32);
   vec3 buildings=ground*.48+vec3(1.,.68,.34)*lamps*awake*.7;
   env=mix(env,buildings,wall*.79);
   env+=uDirect*(.14*pow(max(0.,dot(re,uSun)),38.));
  }
  if(uStudio>.5)env=mix(vec3(.048,.065,.075),vec3(.27,.36,.45),smoothstep(-.2,.8,re.y))+vec3(.20,.24,.25)*exp(-abs(re.y)*10.);
  light+=env*fresnel*(1.-rough*.72)*(carPanel?1.65:1.12+.28*uStudio);
  light*=1.-.85*socketCover;
  if(detailMaterial(34)||detailMaterial(41)){
   vec3 skyOpening=normalize(uSun+vec3(0.,.42,0.));
   float alignment=dot(re,skyOpening),aa=max(.0015,fwidth(alignment));
   float glint=smoothstep(.988-aa,.996+aa,alignment);
   light+=vec3(.73,.82,.92)*glint*(.18+.55*uDaylight)*socketVisibility(socketCover,skyOpening.y);
  }
  light+=brdf(n,view,uSun,base,rough,metal)*uDirect*mix(shadow(n),1.,.4*overcast)*mix(1.,.55,uStudio)*socketVisibility(socketCover,uSun.y);
  for(int i=0;i<12;i++){
   if(i>=uLightCount)break;vec3 dl=uLights[i].xyz-vWorld;float ds=dot(dl,dl),dist=sqrt(ds);vec3 ld=dl/max(dist,.01);
   float kind=uLights[i].w,att;vec3 lc;
   if(kind<0.){
    // A canopy diffuser directs light below the roof and reaches only the boarding pavement.
    if(ds>=16.||dl.y<=0.)continue;
    att=smoothstep(.12,.50,ld.y)*(1.-smoothstep(2.,4.,dist))/(.32+ds);
    lc=vec3(1.,.86,.69)*(-kind*10.);
   }else{
    att=(1.-smoothstep(10.,27.,dist))/(1.+ds*.035);
    lc=mix(vec3(.49,.76,1.),vec3(1.,.61,.31),kind)*10.8*mix(.065+.935*awake,.22,uStudio);
   }
   light+=brdf(n,view,ld,base,rough,metal)*lc*att*socketVisibility(socketCover,ld.y);
   if(detailMaterial(30)||detailMaterial(40)||detailMaterial(36)){float transmission=pow(max(dot(-n,ld),0.),2.)*(detailMaterial(36)?.12:.035);light+=base*lc*att*transmission;}
  }
  if(vMaterial==${shopDisplay.material} && uDaylight<.64){
   // Untwisted display boxes pack the strip's centre relative to their origin.
   // Evaluate the nearest point on its length, in metres, only on the cabinet interior.
   vec3 delta=vec3(vSeed-vLocal.x,vColor.a-vWorld.y,vDetail-vLocal.z);
   float cameraFade=1.-smoothstep(16.,22.,length(uEye-vWorld-delta));
   delta.x-=clamp(delta.x,-${shopDisplay.stripLength/2},${shopDisplay.stripLength/2});
   float ds=dot(delta,delta);
   if(delta.y>0. && ds<16. && cameraFade>0.){
    vec3 ld=delta*inversesqrt(max(.001,ds));
    float power=(1.-smoothstep(.10,.64,uDaylight))*cameraFade;
    float att=smoothstep(.12,.50,ld.y)*(1.-smoothstep(2.,4.,sqrt(ds)))/(.32+ds);
    light+=brdf(n,view,ld,base,rough,metal)*vec3(1.,.86,.69)*8.*power*att;
   }
  }
  vec3 hl=uHeadPos-vWorld;float hd=length(hl);vec3 hdir=hl/max(hd,.01);float cone=smoothstep(.89,.99,dot(-hdir,uHeadDir));
  float hatt=cone/(1.+hd*hd*.017);light+=brdf(n,view,hdir,base,rough,metal)*vec3(1.,.93,.77)*hatt*mix(2.4,12.,awake)*socketVisibility(socketCover,hdir.y);
  if(vMaterial==2&&uPass==0&&uRain>.01){
   vec2 uv=vReflection.xy/vReflection.w*.5+.5;
   vec2 bend=n.xz*mix(.18,.065,wet);
   vec3 reflected=unpack(texture(uReflection,clamp(uv+bend,vec2(.002),vec2(.998))).rgb);
   float film=.066+.74*pow(1.-nv,3.);
   light=mix(light,reflected*.86,film*uRain*(.19+.81*wet));
  }
  if(vMaterial==6)light+=env*(.27+.48*pow(1.-nv,3.));
  // A broad cloth sheen and a restrained warm scatter on backlit skin.
  // Both use the posed normal. The resident and player share this response.
  if(uStudio<.5){
   float rim=(1.-nv)*(1.-nv),back=max(dot(-view,uSun),0.);
   light+=fabric*rim*(.024+.042*back)*mix(zenith,uDirect,.22);
   light+=skinCoverage*base*vec3(.33,.134,.085)*rim*back*uDirect;
  }
  light+=emission*(1.-uDaylight*.80);
  float dist=length(uEye-vWorld);
  float mist=(.0029+.0022*overcast+.001*awake)*max(0.,dist-3.);
  float fog=(1.-exp(-mist))*(.69+.31*exp(-max(vWorld.y,0.)*.026));
  vec3 scatter=uHorizon+uDirect*pow(max(0.,dot(-view,uSun)),6.)*.072;
  if(uStudio>.5){
   fog=1.-exp(-dist*.0045);
   scatter=mix(vec3(.115,.175,.205),vec3(.38,.47,.52),uDaylight);
  }
  light=mix(light,scatter,clamp(fog,0.,.965));
  frag=vec4(light/(1.+light),vMaterial==6?clamp(.18+.42*pow(1.-nv,4.),.18,.62):browOpacity);
 }`;
 const BASIC_FS=FS.replace('#version 300 es','#version 300 es\n#define DC_BASIC_MATERIALS');
 const SHADOW_FS=`#version 300 es\nprecision highp float;flat in vec4 vLook;in vec3 vSurface;in vec4 vColor;flat in int vMaterial;in vec2 vUV;${BROW_EDGE}
 ${GROOM_SURFACE}
 void main(){if(vMaterial==33&&browGap(vUV))discard;if((vMaterial==46||vMaterial==47)&&groomCoverage(vMaterial==46,vUV,vSurface,vLook.z)<.5)discard;bool groom=vMaterial==42||(vMaterial==33&&(vSurface.y>1.706||vSurface.z<.04));if(groom&&vMaterial==42)discard;if(vMaterial==42){float coverage=1.-smoothstep(.88,.995,vUV.y);vec2 q=floor(vSurface.xz*3800.)+floor(vSurface.y*2600.);if(fract(sin(dot(q,vec2(127.1,311.7)))*43758.5453)>coverage)discard;}if(vMaterial==5&&vColor.a<-.04&&vSurface.x<-.65&&vSurface.y>.52&&vSurface.y<1.05&&vSurface.z>-.95&&vSurface.z<.81)discard;}`;
 const SCREEN_VS=`#version 300 es
 precision highp float;out vec2 uv;void main(){vec2 p=vec2(float((gl_VertexID<<1)&2),float(gl_VertexID&2));uv=p;gl_Position=vec4(p*2.-1.,0.,1.);}`;
 const SKY_FS=`#version 300 es
 precision highp float;in vec2 uv;out vec4 frag;uniform vec3 uForward;uniform vec3 uRight;uniform vec3 uUp;uniform float uAspect;uniform float uFov;uniform float uTime;uniform float uDaylight;
 float hash(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}
 float noise(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),mix(hash(i+vec2(0,1)),hash(i+1.),f.x),f.y);}
 float fbm(vec2 p){float v=0.,a=.5;for(int i=0;i<4;i++){v+=noise(p)*a;p=p*2.03+17.8;a*=.5;}return v;}
 uniform vec3 uSun,uDirect,uHorizon,uZenith;
 uniform float uRain;
 void main(){
  vec2 q=(uv*2.-1.)*uFov;
  vec3 ray=normalize(uForward+q.x*uAspect*uRight+q.y*uUp);
  float y=max(ray.y,0.),day=smoothstep(.12,.42,uDaylight);
  float toward=max(0.,dot(uSun,ray)),above=smoothstep(.0,.16,y);
  vec3 sky=mix(uHorizon,uZenith,pow(smoothstep(.0,.94,y),.43));
  float haze=pow(toward,6.)*.086+pow(toward,32.)*.13;
  sky+=uDirect*haze*(1.-uRain*.7);
  // Two wind speeds and distinct cloud altitudes, with the brighter edge
  // facing the same directional light as the streets below.
  vec2 p=ray.xz/(y+.11)*1.45+vec2(uTime*.005,0.);
  float layer=fbm(p*vec2(1.,1.45));
  float wisps=noise(p*vec2(2.,7.)+vec2(uTime*.007,1.));
  float mass=layer+.12*wisps+.18*uRain;
  float cover=smoothstep(.45,.72,mass)*above;
  vec3 shade=mix(uHorizon,uZenith,.48+.4*smoothstep(.47,.88,mass));
  vec3 edge=uDirect*(.05+.16*pow(toward,4.))*(1.-smoothstep(.48,.8,mass));
  vec3 sun=uDirect*(smoothstep(.99988,.999955,toward)*4.+pow(toward,510.)*.52);
  // The night disc is small and dim. Stars fade before the horizon.
  vec2 cell=ray.xz*385.;
  float spark=step(.996,hash(floor(cell)))*(1.-smoothstep(.07,.32,length(fract(cell)-.5)));
  sky+=sun*mix(.18,1.,day)*(1.-uRain*.93)+vec3(.32,.39,.52)*spark*above*(1.-day);
  sky=mix(sky,shade+edge,cover*.96);
  frag=vec4(sky/(1.+sky),1.);
 }`;
 const POST_FS=`#version 300 es
 precision highp float;in vec2 uv;out vec4 frag;uniform sampler2D uScene;uniform vec2 uResolution;uniform float uTime;uniform float uRain;uniform float uDamage;uniform float uBloom;
 float hash(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}
 vec3 unpack(vec3 c){return min(c/max(vec3(.015),1.-c),vec3(12.));}
 vec3 aces(vec3 x){return clamp((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0.,1.);}
 uniform highp sampler2D uDepth;
 uniform float uContactScale;
 // Linear metres in the same .15–1000 m frustum used by the world.
 float eyeZ(vec2 at){
  return 150./(1000.-texture(uDepth,at).r*999.85);
 }
 float elevation(float d,float radius){
  return d*inversesqrt(radius*radius+d*d)*(1.-smoothstep(.12,.52,abs(d)));
 }
 float valley(vec2 axis,float z,float radius){
  // Opposite slopes cancel on a plane. Reject silhouettes beyond the
  // short contact radius rather than spreading them across the sky.
  float a=elevation(z-eyeZ(uv+axis),radius);
  float b=elevation(z-eyeZ(uv-axis),radius);
  return max(0.,a+b-.092);
 }
 float contacts(){
  if(uContactScale<=0.)return 1.;
  float z=eyeZ(uv);
  if(z>48.)return 1.;
  float stepPx=clamp(.046*uContactScale/z,1.,5.);
  float r=stepPx*z/uContactScale;
  vec2 d=stepPx/uResolution;
  float inner=valley(vec2(d.x,0.),z,r)+valley(vec2(0.,d.y),z,r);
  float outer=valley(d*1.8,z,2.546*r)+valley(vec2(d.x,-d.y)*1.8,z,2.546*r);
  return 1.-min(.44,(inner+.68*outer)*.195)*(1.-smoothstep(22.,48.,z));
 }
 vec3 antialias(vec2 coord){
  vec2 px=1./uResolution;vec3 a=texture(uScene,coord+vec2(-1.,-1.)*px).rgb,b=texture(uScene,coord+vec2(1.,-1.)*px).rgb;
  vec3 c=texture(uScene,coord+vec2(-1.,1.)*px).rgb,d=texture(uScene,coord+vec2(1.,1.)*px).rgb,m=texture(uScene,coord).rgb;
  vec3 luma=vec3(.299,.587,.114);float la=dot(a,luma),lb=dot(b,luma),lc=dot(c,luma),ld=dot(d,luma),lm=dot(m,luma);
  float lo=min(lm,min(min(la,lb),min(lc,ld))),hi=max(lm,max(max(la,lb),max(lc,ld)));
  if(hi-lo<max(.018,hi*.08))return m;
  vec2 dir=vec2(-((la+lb)-(lc+ld)),(la+lc)-(lb+ld));float reduce=max((la+lb+lc+ld)*.03125,.0078125);
  dir=clamp(dir/(min(abs(dir.x),abs(dir.y))+reduce),vec2(-6.),vec2(6.))*px;
  vec3 v=.5*(texture(uScene,coord+dir*(-.166667)).rgb+texture(uScene,coord+dir*.166667).rgb);
  vec3 w=v*.5+.25*(texture(uScene,coord-dir*.5).rgb+texture(uScene,coord+dir*.5).rgb);
  float lw=dot(w,luma);return lw<lo||lw>hi?v:w;
 }
 void main(){vec3 c=unpack(antialias(uv))*contacts();vec3 glow=vec3(0.);vec2 px=1./uResolution;
  if(uBloom>.01){for(int i=0;i<8;i++){float a=float(i)*.785398;vec2 off=vec2(cos(a),sin(a))*px*(3.+float(i%3)*3.);vec3 s=unpack(texture(uScene,uv+off).rgb);glow+=max(s-vec3(.7),0.);}c+=glow*.048*uBloom;}
  // Keep chroma in the shoulder and lift only the darkest toe.
  vec3 film=c*1.39;
  float luma=dot(film,vec3(.2126,.7152,.0722));
  vec3 hue=film*(aces(vec3(luma)).x/max(.0001,luma));
  c=mix(aces(film),hue,.18);
  c=pow(clamp(c,0.,1.),vec3(.91));
  float vignette=1.-smoothstep(.26,.85,length((uv-.5)*vec2(1.,.9)));c*=.78+vignette*.22;
  if(uRain>.01){
   // Thin far streaks and faster drops close to the lens.
   vec2 q=uv*vec2(uResolution.x/uResolution.y,1.);
   q.x+=q.y*.16;
   for(int i=0;i<2;i++){
    float k=float(i);
    vec2 rq=q*mix(vec2(218.,43.),vec2(115.,19.),k);
    rq.y+=uTime*(26.+8.*k);
    float seed=hash(floor(rq));
    float profile=1.-smoothstep(.006,.092,abs(fract(rq.x)-.5));
    float trail=profile*smoothstep(.973,1.,seed)*(1.-abs(fract(rq.y)*2.-1.));
    c+=vec3(.165,.198,.217)*trail*uRain;
   }
  }
  c+=(hash(gl_FragCoord.xy+fract(uTime)*100.)-.5)*.007;
  c=mix(c,c*vec3(1.,.3,.24),uDamage*(1.-vignette));frag=vec4(c,1.);
 }`;
 function compile(gl,vs,fs){
  const make=(type,source)=>{const s=gl.createShader(type);gl.shaderSource(s,source);gl.compileShader(s);if(!gl.getShaderParameter(s,gl.COMPILE_STATUS))throw new Error(gl.getShaderInfoLog(s));return s;};
  const p=gl.createProgram(),a=make(gl.VERTEX_SHADER,vs),b=make(gl.FRAGMENT_SHADER,fs);gl.attachShader(p,a);gl.attachShader(p,b);gl.linkProgram(p);gl.deleteShader(a);gl.deleteShader(b);if(!gl.getProgramParameter(p,gl.LINK_STATUS))throw new Error(gl.getProgramInfoLog(p));return p;
 }
 function geometry(){
  function mesh(){return{data:[],tri(a,b,c,uvs=[[0,0],[1,0],[1,1]]){let ab=b.map((v,i)=>v-a[i]),ac=c.map((v,i)=>v-a[i]),n=D.normalize(D.cross(ab,ac));[a,b,c].forEach((p,i)=>this.data.push(...p,...n,...uvs[i]));},quad(a,b,c,d){this.tri(a,b,c);this.tri(a,c,d,[[0,0],[1,1],[0,1]]);}};}
  let box=mesh();
  box.quad([-.5,-.5,.5],[.5,-.5,.5],[.5,.5,.5],[-.5,.5,.5]);box.quad([.5,-.5,-.5],[-.5,-.5,-.5],[-.5,.5,-.5],[.5,.5,-.5]);
  box.quad([.5,-.5,.5],[.5,-.5,-.5],[.5,.5,-.5],[.5,.5,.5]);box.quad([-.5,-.5,-.5],[-.5,-.5,.5],[-.5,.5,.5],[-.5,.5,-.5]);
  box.quad([-.5,.5,.5],[.5,.5,.5],[.5,.5,-.5],[-.5,.5,-.5]);box.quad([-.5,-.5,-.5],[.5,-.5,-.5],[.5,-.5,.5],[-.5,-.5,.5]);
  const bevel=mesh(),ring=(sx,sz,y)=>[[-.39*sx,y,.5*sz],[.39*sx,y,.5*sz],[.5*sx,y,.39*sz],[.5*sx,y,-.39*sz],[.39*sx,y,-.5*sz],[-.39*sx,y,-.5*sz],[-.5*sx,y,-.39*sz],[-.5*sx,y,.39*sz]];
  let rings=[ring(.92,.96,-.5),ring(1,1,-.32),ring(1,1,.26),ring(.91,.94,.5)];
  for(let j=0;j<3;j++)for(let i=0;i<8;i++)bevel.quad(rings[j][i],rings[j][(i+1)%8],rings[j+1][(i+1)%8],rings[j+1][i]);
  for(let i=1;i<7;i++){bevel.tri(rings[3][0],rings[3][i],rings[3][i+1]);bevel.tri(rings[0][0],rings[0][i+1],rings[0][i]);}
  const cabin=mesh();const p=[[-.5,-.5,.5],[.5,-.5,.5],[.5,-.5,-.5],[-.5,-.5,-.5],[-.40,.5,.15],[.40,.5,.15],[.40,.5,-.34],[-.40,.5,-.34]];
  cabin.quad(p[0],p[1],p[5],p[4]);cabin.quad(p[2],p[3],p[7],p[6]);cabin.quad(p[1],p[2],p[6],p[5]);cabin.quad(p[3],p[0],p[4],p[7]);cabin.quad(p[4],p[5],p[6],p[7]);
  const sphere=mesh();let lat=10,lon=14;
  const sp=(a,b)=>[Math.sin(a)*Math.cos(b)*.5,Math.cos(a)*.5,Math.sin(a)*Math.sin(b)*.5];
  for(let i=0;i<lat;i++)for(let j=0;j<lon;j++){let a=i/lat*Math.PI,b=j/lon*Math.PI*2,aa=(i+1)/lat*Math.PI,bb=(j+1)/lon*Math.PI*2;sphere.quad(sp(a,b),sp(a,bb),sp(aa,bb),sp(aa,b));}
  const wheel=mesh();for(let i=0;i<18;i++){let a=i/18*Math.PI*2,b=(i+1)/18*Math.PI*2,A=[-.5,Math.sin(a)*.5,Math.cos(a)*.5],B=[-.5,Math.sin(b)*.5,Math.cos(b)*.5],C=[.5,B[1],B[2]],E=[.5,A[1],A[2]];wheel.quad(A,E,C,B);wheel.tri([-.5,0,0],A,B);wheel.tri([.5,0,0],C,E);}
  for(let i=0;i<sphere.data.length;i+=8){const n=D.normalize(sphere.data.slice(i,i+3));sphere.data.splice(i+3,3,...n);}return{box:box.data,body:bevel.data,cabin:cabin.data,sphere:sphere.data,wheel:wheel.data};
 }
 class Renderer{
  constructor(canvas,world,quality='balanced'){
   this.canvas=canvas;this.world=world;this.quality=quality;this.gl=canvas.getContext('webgl2',{antialias:false,alpha:false,powerPreference:'high-performance',preserveDrawingBuffer:true});
   if(!this.gl)throw new Error('WebGL 2 no está disponible. Activa la aceleración gráfica o abre el juego en otro navegador.');
   this.resources=new D.GLResources(this.gl);this.disposed=false;
   const gl=this.gl;this.sceneProgram=compile(gl,VS,FS);this.basicSceneProgram=compile(gl,VS,BASIC_FS);this.shadowProgram=compile(gl,VS,SHADOW_FS);this.skyProgram=compile(gl,SCREEN_VS,SKY_FS);this.postProgram=compile(gl,SCREEN_VS,POST_FS);this.uniforms=new Map();
   this.meshes={};this.static={};this.dynamic={};this.camera={eye:[-8,4,0],target:[5,1,13],yaw:0,pitch:.22,mode:0,initialized:false};this.frame=0;this.rain=1;this.bloom=1;this.shadowSize=1024;
   for(const[name,data]of Object.entries(geometry())){this.meshes[name]=this.createMesh(data);this.static[name]=[];this.dynamic[name]=[];}
   this.emptyVAO=gl.createVertexArray();this.createSigns();this.createWhite();this.makeShadow();this.buildCity();
   for(const name of Object.keys(this.meshes)){this.meshes[name].chunks=this.chunkInstances(this.static[name]);this.meshes[name].dynamicBuffer=gl.createBuffer();}
   this.lights=new Float32Array(48);this.lightTime=-1;this.resize();
  }
  // Refuse stale generations and context loss before its DOM event.
  canRender(){return !this.disposed&&!this.resources?.disposed&&!this.gl.isContextLost();}
  dispose(){if(this.disposed)return;this.disposed=true;this.resources?.dispose();this.uniforms?.clear();for(const key of ['sectorGPU','hairParts','equipmentMeshes','lodHistory'])this[key]?.clear();this.motionTracker?.clear();this.meshes={};this.static={};this.dynamic={};this.humanTextures={};}
  uniform(program,name){let m=this.uniforms.get(program);if(!m){m={};this.uniforms.set(program,m);}if(!Object.prototype.hasOwnProperty.call(m,name))m[name]=this.gl.getUniformLocation(program,name);return m[name];}
  createMesh(data){const gl=this.gl,vao=gl.createVertexArray(),vbo=gl.createBuffer();gl.bindVertexArray(vao);gl.bindBuffer(gl.ARRAY_BUFFER,vbo);gl.bufferData(gl.ARRAY_BUFFER,new Float32Array(data),gl.STATIC_DRAW);for(const [i,size,offset]of [[0,3,0],[1,3,12],[2,2,24]]){gl.enableVertexAttribArray(i);gl.vertexAttribPointer(i,size,gl.FLOAT,false,32,offset);}return{vao,vbo,count:data.length/8};}
  add(list,mesh,x,y,z,sx,sy,sz,color,mat=0,emission=0,yaw=0,seed=0,detail=0,pitch=0,roll=0){
   if(this.playerSurfaceFrame)y=mat===37?this.playerSurfaceFrame.shadow:y+this.playerSurfaceFrame.lift;
   list[mesh].push(x,y,z,yaw,sx,sy,sz,mat,color[0],color[1],color[2],emission,pitch,roll,seed,detail);}
  createWhite(){let gl=this.gl;this.white=gl.createTexture();gl.bindTexture(gl.TEXTURE_2D,this.white);gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,1,1,0,gl.RGBA,gl.UNSIGNED_BYTE,new Uint8Array([0,0,0,255]));gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.NEAREST);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,gl.NEAREST);}
  createSigns(){
   const c=document.createElement('canvas');c.width=2048;c.height=1024;const ctx=c.getContext('2d');
   const signs=['VÉRTICE','HOTEL  NÁCAR','24 / SIETE','MERCADO','CINE  ROXY','TALLER  84','PUERTO CERO','RADIO 94.6','NOCHE AZUL','CASA LÍA','LA ESQUINA','CAFÉ CENTRAL','DISTRITO CERO','TRANSMISIÓN','PARQUE LIBRE','SALIDA'];
   ctx.fillStyle='#071316';ctx.fillRect(0,0,c.width,c.height);signs.forEach((s,i)=>{let x=(i%4)*512,y=Math.floor(i/4)*256;ctx.strokeStyle='#193133';ctx.lineWidth=6;ctx.strokeRect(x+8,y+8,496,240);ctx.textAlign='center';ctx.textBaseline='middle';ctx.font=`700 ${s.length>11?49:60}px Arial, sans-serif`;ctx.fillStyle=i%4===0?'#b9e2d8':i%4===1?'#ffd7a1':'#eef0d1';ctx.fillText(s,x+256,y+116);ctx.font='18px monospace';ctx.fillStyle='#79a59f';ctx.fillText(i===0?'EL FUTURO NOS PERTENECE':'D I S T R I T O   C E R O',x+256,y+181);});
   const gl=this.gl;this.signs=gl.createTexture();gl.bindTexture(gl.TEXTURE_2D,this.signs);gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL,true);gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,c);gl.generateMipmap(gl.TEXTURE_2D);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR_MIPMAP_LINEAR);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,gl.LINEAR);gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL,false);
  }
  targetBuffer(w,h,depth=true,sampleDepth=false){
   const gl=this.gl,fb=gl.createFramebuffer(),tex=gl.createTexture();gl.bindTexture(gl.TEXTURE_2D,tex);gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA8,w,h,0,gl.RGBA,gl.UNSIGNED_BYTE,null);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,gl.LINEAR);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE);gl.bindFramebuffer(gl.FRAMEBUFFER,fb);gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.COLOR_ATTACHMENT0,gl.TEXTURE_2D,tex,0);
   let db=null,depthTex=null;
   if(depth&&sampleDepth){
    depthTex=gl.createTexture();gl.bindTexture(gl.TEXTURE_2D,depthTex);
    gl.texImage2D(gl.TEXTURE_2D,0,gl.DEPTH_COMPONENT24,w,h,0,gl.DEPTH_COMPONENT,gl.UNSIGNED_INT,null);
    gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.NEAREST);
    gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,gl.NEAREST);
    gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE);
    gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE);
    gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.DEPTH_ATTACHMENT,gl.TEXTURE_2D,depthTex,0);
   }else if(depth){db=gl.createRenderbuffer();gl.bindRenderbuffer(gl.RENDERBUFFER,db);gl.renderbufferStorage(gl.RENDERBUFFER,gl.DEPTH_COMPONENT24,w,h);gl.framebufferRenderbuffer(gl.FRAMEBUFFER,gl.DEPTH_ATTACHMENT,gl.RENDERBUFFER,db);}
   if(gl.checkFramebufferStatus(gl.FRAMEBUFFER)!==gl.FRAMEBUFFER_COMPLETE)throw new Error('No se pudo crear el búfer de imagen.');return{fb,tex,db,depthTex,w,h};
  }
  deleteTarget(t){if(!t)return;const g=this.gl;g.deleteFramebuffer(t.fb);g.deleteTexture(t.tex);if(t.db)g.deleteRenderbuffer(t.db);if(t.depthTex)g.deleteTexture(t.depthTex);}
  makeShadow(){const gl=this.gl;this.shadowTex=gl.createTexture();gl.bindTexture(gl.TEXTURE_2D,this.shadowTex);gl.texImage2D(gl.TEXTURE_2D,0,gl.DEPTH_COMPONENT24,this.shadowSize,this.shadowSize,0,gl.DEPTH_COMPONENT,gl.UNSIGNED_INT,null);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.NEAREST);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,gl.NEAREST);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE);this.shadowFB=gl.createFramebuffer();gl.bindFramebuffer(gl.FRAMEBUFFER,this.shadowFB);gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.DEPTH_ATTACHMENT,gl.TEXTURE_2D,this.shadowTex,0);gl.drawBuffers([gl.NONE]);gl.readBuffer(gl.NONE);if(gl.checkFramebufferStatus(gl.FRAMEBUFFER)!==gl.FRAMEBUFFER_COMPLETE)throw new Error('El dispositivo no permite crear sombras WebGL.');}
  resize(){const gl=this.gl;if(this.disposed||gl.isContextLost())return;let q=this.quality==='eco'?.65:this.quality==='high'?1.2:.88,dpr=Math.min(window.devicePixelRatio||1,1.5),w=Math.max(320,Math.round((this.previewSize?.width||innerWidth)*dpr*q)),h=Math.max(240,Math.round((this.previewSize?.height||innerHeight)*dpr*q));if(this.canvas.width===w&&this.canvas.height===h&&this.scene&&!!this.scene.depthTex===(this.quality!=='eco'))return;this.canvas.width=w;this.canvas.height=h;this.lightVP=null;this.deleteTarget(this.scene);this.deleteTarget(this.reflection);this.scene=this.targetBuffer(w,h,true,this.quality!=='eco');this.reflection=this.targetBuffer(Math.max(256,Math.round(w*.5)),Math.max(180,Math.round(h*.5)));gl.bindFramebuffer(gl.FRAMEBUFFER,null);}
  buildCity(){
   const S=this.static,add=(...args)=>this.add(S,...args),r=D.rng(226);const asphalt=[.035,.045,.049],curb=[.29,.31,.30],concrete=[.21,.235,.25];
   add('box',0,-.30,0,872,.5,872,asphalt,2);add('box',0,-1.1,0,2000,.2,2000,[.02,.07,.08],7);
   for(const b of this.world.blocks){
    add('box',b.x,.055,b.z,62,.23,62,b.park?[.045,.07,.047]:curb,b.park?4:0);
    if(b.park){
     add('box',b.x,.19,b.z,5,.03,61,[.24,.255,.24],0);add('box',b.x,.19,b.z,61,.03,5,[.24,.255,.24],0);
     // Park vegetation is supplied by ReactiveWorld.
     continue;
    }
    // Stone seams make the raised pavement read at street level.
    for(let k=-2;k<=2;k++)add('box',b.x+k*10,.177,b.z,.026,.015,62,[.12,.14,.14],0);
   }
   for(const b of this.world.buildings){
    let col=b.style===1?[.115+b.tone*.07,.15+b.tone*.06,.17+b.tone*.07]:[.22+b.tone*.10,.225+b.tone*.065,.22+b.tone*.055];
    add('box',b.x,b.h/2+.16,b.z,b.w,b.h,b.d,col,1,0,0,b.seed,b.style);
    add('box',b.x,1.4,b.z,b.w+.22,2.5,b.d+.22,[.105,.12,.12],0);
    // Parapets, rooftop plant rooms and mechanical equipment.
    add('box',b.x,b.h+.30,b.z,b.w+.42,.28,b.d+.42,[.17,.19,.20],0);
    add('box',b.x+2,b.h+1.35,b.z-2,b.w*.47,2.0,b.d*.35,[.14,.165,.18],0);
    if(b.seed%3<1)add('box',b.x-3,b.h+3.2,b.z+1,.1,5.8,.1,[.28,.32,.34],3);
    if(b.h>58){add('box',b.x,b.h+.51,b.z+b.d/2,.14,.12,.16,[1,.12,.08],0,7);add('box',b.x,b.h*.79,b.z+b.d/2+.01,b.w,.055,.03,[.25,.7,.64],0,1.5);}
    for(let h=3.5;h<b.h;h+=12)add('box',b.x,h,b.z,b.w+.12,.16,b.d+.12,[.13,.16,.175],0);
    let road=Math.round(b.z/84)*84,side=Math.sign(road-b.z),front=b.z+side*(b.d/2+.21),yaw=side>0?0:Math.PI;
    add('box',b.x,2,front,b.w*.78,2.4,.15,[.045,.09,.09],6);
    add('box',b.x,3.43,front+side*.28,b.w*.85,.2,1.5,[.13,.16,.16],3);
    if(b.seed%4<1.8){let sign=b.sign;add('box',b.x,4.6,front+side*.05,Math.min(12,b.w*.7),2.6,.2,[1,1,1],10+sign,0,yaw);}
    if(b.seed%5<1){let rx=Math.round(b.x/84)*84,sign=Math.sign(rx-b.x);add('box',b.x+sign*(b.w/2+.22),7,b.z,3,6,.3,[.6,.95,.83],10+(b.sign%12),0,sign>0?Math.PI/2:-Math.PI/2);}
   }
   for(let i=-5;i<=5;i++)for(let j=-5;j<5;j++){
    const a=i*84,b=(j+.5)*84;
    for(let s of [-1,1]){
     add('box',a+s*.18,-.033,b,.08,.015,61,[.48,.40,.19],3);add('box',b,-.032,a+s*.18,61,.015,.08,[.48,.40,.19],3);
     add('box',a+s*9.6,-.031,b,.09,.016,61,[.56,.58,.54],3);add('box',b,-.031,a+s*9.6,61,.016,.09,[.56,.58,.54],3);
    }
    for(let k=0;k<5;k++){let q=j*84+16+k*12;add('box',a+7.5,-.029,q,.12,.015,4,[.44,.47,.45],3);add('box',q,-.029,a-7.5,4,.015,.12,[.44,.47,.45],3);}
   }
   for(let i=-5;i<=5;i++)for(let j=-5;j<=5;j++){
    let x=i*84,z=j*84;
    for(let s of [-1,1])for(let k=-3;k<=3;k++){
     add('box',x+k*2.3,-.025,z+s*8.4,1.18,.014,2.8,[.53,.54,.50],3);
     add('box',x+s*8.4,-.024,z+k*2.3,2.8,.014,1.18,[.53,.54,.50],3);
    }
    if(Math.abs(i)<5&&Math.abs(j)<5){
     add('box',x+11.8,2.4,z+11.8,.12,4.5,.12,[.17,.2,.2],3);add('box',x+11.8,4.9,z+11.8,.35,.92,.3,[.022,.028,.03],3);add('sphere',x+11.8,5.18,z+11.98,.16,.16,.08,[.9,.12,.045],0,4);
    }
   }
   // Street lamps are rendered from mutable simulation state.
   for(let j=-4;j<5;j++){


    // Bus shelter with glass, roof and bench.
    add('box',-13.5,2.7,j*84+46,2.8,.14,6,[.085,.10,.105],3);add('box',-14.7,1.4,j*84+46,.09,2.55,5.5,[.1,.17,.18],6);
    for(let s of [-1,1])add('box',-13.9,1.4,j*84+46+s*2.6,.12,2.5,.12,[.14,.17,.17],3);

   }
   // Story props are physical, not only floating map icons.
   add('box',13,.95,20,.65,1.8,.5,[.22,.32,.31],3);add('box',13,1.35,19.73,.48,.50,.035,[.1,.75,.64],0,1.1);
   for(const p of this.world.pois){
    if(p.type==='terminal'){add('box',p.x,1.05,p.z,1.5,2.1,.8,[.10,.13,.14],3);add('box',p.x,1.5,p.z-.43,1.1,.6,.03,[.38,.84,.72],0,2);}
    if(p.type==='job'||p.type==='race'){add('box',p.x,1.2,p.z,.25,2.4,.25,[.15,.2,.2],3);add('box',p.x,2.4,p.z,2.5,.8,.15,[.7,.9,.7],p.type==='job'?13:17,0,Math.PI);}
   }
  }
  tree(list,x,z,scale,r){this.add(list,'box',x,2*scale,z,.25*scale,4*scale,.25*scale,[.16,.13,.095],0);for(let i=0;i<4;i++)this.add(list,'sphere',x+(r()-.5)*2*scale,(4.2+r())*scale,z+(r()-.5)*2*scale,(2.4+r())*scale,3*scale,2.7*scale,[.08+r()*.025,.145,.105],8);}
  renderCar(c){
   const L=this.dynamic,a=c.yaw,col=c.color,body=D.vehicleBodyFrame(c,this.currentTime);
   const put=(mesh,x,y,z,sx,sy,sz,color,mat=0,em=0)=>this.add(L,mesh,...body.point(x,y,z),sx,sy,sz,color,mat,c.empUntil>this.currentTime?0:em,a,0,0,body.pitch,body.roll);
   put('body',0,.7,0,1.9,.70,4.45,col,5);put('box',0,.36,0,1.67,.22,3.8,[.025,.03,.03],3);
   put('cabin',0,1.25,-.25,1.64,.78,2.32,[.12,.19,.22],6);put('body',0,1.66,-.46,1.31,.075,1.23,col,5);
   put('box',0,1.17,-.57,1.67,.76,.055,col,5);put('box',0,.98,-.16,1.84,.05,2.2,col,5);
   for(let s of [-1,1]){
    put('body',s*.99,1.09,.48,.28,.16,.4,col,5);put('box',s*.97,.84,-.45,.025,.038,.29,[.45,.5,.49],3);
    for(const f of [-1,1]){
     const axle=body.wheel(s,f);
     const disc=(offset,width,diameter,color,mat)=>this.add(L,'wheel',...axle.point(offset),
      width,diameter,diameter,color,mat,0,axle.yaw,0,0,axle.pitch+axle.spin,axle.roll);
     disc(0,.27,.73,[.022,.026,.026],4);
     disc(.132,.025,.528,[.28,.32,.33],3);
     disc(.145,.024,.17,[.07,.09,.1],3);
    }
    put('body',s*.64,.79,2.09,.45,.19,.09,[.91,.96,.87],0,5);
    put('box',s*.64,.8,-2.12,.49,.12,.025,[.65,.016,.009],0,c.brake?9:3);
    put('box',s*.62,.51,2.18,.21,.06,.04,[.95,.7,.2],0,1.3);
   }
   put('box',0,.49,2.2,.74,.19,.025,[.022,.027,.028],3);put('box',0,.61,-2.22,.39,.13,.026,[.58,.63,.59],3);
   if(c.police){put('box',0,.82,.03,1.92,.26,1.34,[.63,.7,.7],0);put('box',0,1.77,-.45,.93,.08,.23,[.035,.05,.06],3);
    const blink=Math.sin(this.currentTime*13+c.id)>0;
    put('box',-.26,1.83,-.45,.39,.13,.22,[.08,.25,1],0,blink?9:1);put('box',.26,1.83,-.45,.39,.13,.22,[1,.02,.012],0,blink?1:9);
   }
  }
  renderPerson(n,isPlayer=false){
   const L=this.dynamic,a=n.yaw,co=Math.cos(a),si=Math.sin(a),baseY=n.y||0;
   const skin=isPlayer?[.52,.34,.24]:n.skin,coat=isPlayer?[.105,.135,.13]:n.coat;
   const trousers=isPlayer?[.045,.055,.061]:[.055,.067,.075],shoe=[.018,.022,.023],shirt=isPlayer?[.095,.115,.108]:coat;
   const speed=isPlayer?(n.moveSpeed||0):(n.speed||1.1),sprint=isPlayer?(n.sprintBlend||0):0;
   const pose=D.humanoidPose({phase:isPlayer?n.walk:n.phase,speed,sprint,y:baseY,vy:n.vy||0,turn:isPlayer?(n.turnRate||0)*.14:0,time:this.currentTime,landing:n.landing||0,crouch:n.crouch||0,carry:!!n.carry,reach:n.reach||0,stagger:n.stagger||0,dodge:n.dodge||0});
   const actorScale=n.seated?.86:1;const rootY=baseY+pose.hipBob-(n.crouch||0)*.25-(n.dodge||0)*.28;
   const world=(x,y,z)=>[n.x+(x*co+z*si)*actorScale,y*actorScale+rootY,n.z+(-x*si+z*co)*actorScale];
   const put=(mesh,x,y,z,sx,sy,sz,color,mat=0,pitch=0,roll=0,yawOff=0,em=0)=>{const q=world(x,y,z);this.add(L,mesh,q[0],q[1],q[2],sx*actorScale,sy*actorScale,sz*actorScale,color,mat,em,a+yawOff,0,0,pitch,roll);};
   const limb=(joint,len,pitch,roll,width,depth,color,mat=0)=>{
    const cp=Math.cos(pitch),sp=Math.sin(pitch),sr=Math.sin(roll),cr=Math.cos(roll);
    const d=[sr*cp,-cr*cp,-sp],mid=[joint[0]+d[0]*len*.5,joint[1]+d[1]*len*.5,joint[2]+d[2]*len*.5],end=[joint[0]+d[0]*len,joint[1]+d[1]*len,joint[2]+d[2]*len];
    put('body',mid[0],mid[1],mid[2],width,len,depth,color,mat,pitch,roll);return end;
   };
   // Pelvis and layered torso. Slight opposing yaw sells weight transfer without a skeletal mesh.
   put('body',0,.84,0,.34,.24,.24,trousers,0,0,pose.pelvisRoll,pose.pelvisYaw);
   put('body',0,1.08,-.005,.38,.34,.245,shirt,0,pose.spinePitch,pose.spineRoll,pose.shoulderYaw*.35);
   put('body',0,1.31,-.018,.46,.27,.27,coat,0,pose.spinePitch*.82,pose.spineRoll*.75,pose.shoulderYaw);
   put('body',0,1.43,-.02,.39,.09,.25,coat,0,pose.spinePitch*.7,pose.spineRoll*.55,pose.shoulderYaw);
   // Jacket hem and rear panel give the player a recognisable silhouette from the chase camera.
   if(isPlayer){put('body',0,1.17,-.145,.34,.34,.055,[.035,.046,.043],3,pose.spinePitch,pose.spineRoll,pose.shoulderYaw*.55);put('box',0,1.405,.145,.15,.035,.035,[.56,.67,.58],3,0,0,pose.shoulderYaw);}
   // Legs: independent hip, knee and ankle articulation, including airborne tuck.
   for(const [side,key] of [[-1,'left'],[1,'right']]){
    const lp=isPlayer?D.solveFootPose(n,side,rootY,pose[key]):pose[key],hip=[side*.115,.82,0],thigh=limb(hip,.43,lp.hip,side*-.018,.155,.17,trousers,0);
    put('sphere',thigh[0],thigh[1],thigh[2],.16,.14,.17,trousers,0,0,0);
    const shin=limb(thigh,.42,lp.hip+lp.knee,side*.012,.125,.145,trousers,0);
    put('sphere',shin[0],shin[1],shin[2],.13,.11,.14,trousers,0);
    const footPitch=lp.hip+lp.knee+lp.ankle;
    put('body',shin[0],Math.max(.075,shin[1]-.015),shin[2]+.07,.145,.13,.31,shoe,3,footPitch*.28,0);
   }
   // Clavicles and articulated arms counter-swing against the pelvis.
   for(const [side,key] of [[-1,'left'],[1,'right']]){
    const ap=pose[key],shoulder=[side*.285,1.36,-.015];
    put('sphere',shoulder[0],shoulder[1],shoulder[2],.17,.17,.18,coat,0,0,side*.04,pose.shoulderYaw);
    const elbow=limb(shoulder,.31,ap.shoulder,side*.075,.12,.135,coat,0);
    put('sphere',elbow[0],elbow[1],elbow[2],.12,.12,.13,coat,0);
    const hand=limb(elbow,.285,ap.shoulder-ap.elbow,side*.035,.10,.115,skin,0);
    put('sphere',hand[0],hand[1],hand[2],.105,.14,.09,skin,0,ap.shoulder-ap.elbow,side*.02);
   }
   // Neck and head: separate cranium, jaw, ears, hair and face plane improve readability at close camera distance.
   put('body',0,1.535,-.005,.13,.16,.13,skin,0,pose.headPitch*.45,pose.spineRoll*.25,pose.headYaw*.35);
   put('sphere',0,1.71,.005,.255,.30,.245,skin,0,pose.headPitch,pose.spineRoll*.16,pose.headYaw);
   put('body',0,1.62,.058,.20,.115,.19,skin,0,pose.headPitch,0,pose.headYaw);
   put('sphere',-.132,1.705,.002,.055,.08,.045,skin,0);put('sphere',.132,1.705,.002,.055,.08,.045,skin,0);
   put('sphere',0,1.812,-.015,.266,.13,.25,[.025,.022,.020],0,pose.headPitch,0,pose.headYaw);
   put('body',0,1.76,-.112,.245,.12,.075,[.025,.022,.020],0,pose.headPitch,0,pose.headYaw);
   put('body',0,1.675,.132,.055,.075,.045,skin,0,pose.headPitch,0,pose.headYaw);
   for(const side of [-1,1])put('box',side*.065,1.715,.127,.024,.017,.014,[.018,.016,.015],0,pose.headPitch,0,pose.headYaw);
   put('box',0,1.65,.14,.075,.018,.014,[.14,.055,.045],0,pose.headPitch,0,pose.headYaw);
  }
  updateDynamic(sim){
   for(const k of Object.keys(this.dynamic))this.dynamic[k].length=0;this.currentTime=sim.time;this.currentSim=sim;const p=sim.player;
   for(const c of sim.cars)if(D.distance(c,p)<235||c===sim.actor())this.renderCar(c);
   this.renderPlayer(sim);
   for(const n of sim.peds)if(!n.hidden&&D.distance(n,p)<90)this.renderPerson(n);
   const t=sim.target();if(t){let color=t.custom?[.22,.75,1]:[.72,.88,.30],radius=t.job&&sim.job.type==='race'?6:2.5;
    for(let k=0;k<24;k++){let a=k/24*Math.PI*2;this.add(this.dynamic,'box',t.x+Math.sin(a)*radius,.03,t.z+Math.cos(a)*radius,.16,.06,.6,color,0,2,a);}
    this.add(this.dynamic,'body',t.x,3.9+Math.sin(sim.time*2)*.16,t.z,.46,.46,.46,color,0,2,sim.time*.5,0,0,.65,.65);
    for(let i=1;i<sim.route.length;i++){let a=sim.route[i-1],b=sim.route[i],d=D.distance(a,b),yaw=Math.atan2(b.x-a.x,b.z-a.z);for(let j=7;j<d;j+=12){let x=D.lerp(a.x,b.x,j/d),z=D.lerp(a.z,b.z,j/d);if(Math.hypot(x-p.x,z-p.z)<110)this.add(this.dynamic,'box',x+Math.cos(yaw)*3.5,-.015,z-Math.sin(yaw)*3.5,.18,.025,2.1,color,0,.75,yaw);}}
   }
   for(const c of this.world.crates)if(!sim.collected.includes(c.id)&&D.distance(c,p)<90){this.add(this.dynamic,'body',c.x,.42,c.z,.7,.55,.5,[.24,.28,.14],3);this.add(this.dynamic,'box',c.x,.71,c.z,.4,.03,.25,[.73,.9,.30],0,2);}
   this.renderReactive(sim);
   for(const name of Object.keys(this.meshes)){const m=this.meshes[name];this.gl.bindBuffer(this.gl.ARRAY_BUFFER,m.dynamicBuffer);const data=this.dynamic[name],packed=new Float32Array(data.length),origin=this.renderOrigin||[0,0];for(let i=0;i<data.length;i++)packed[i]=data[i]-(i%16===0?origin[0]:i%16===2?origin[1]:0);this.gl.bufferData(this.gl.ARRAY_BUFFER,packed,this.gl.DYNAMIC_DRAW);m.dynamicCount=this.dynamic[name].length/16;}
  }
  updateCamera(sim,dt,{menu=false,photo=false,look=false}={}){
   const c=this.camera,p=sim.player,a=sim.actor();
   if(menu){
    // The opening shot frames the actual player and the borrowed sedan.
    // Returning to the menu elsewhere keeps the view near the current actor.
    const dolly=this.reducedMotion?0:Math.sin(sim.time*.079);
    if(p.x===5&&p.z===8&&sim.cars[0]?.x===5&&sim.cars[0]?.z===11){
     const aspect=this.canvas.width/this.canvas.height;
     const portrait=aspect<=10/9;
     c.eye=portrait?[8.38,1.64,16.55]:[10.44,1.19+.06*dolly,14.75+.42*dolly];
     c.target=portrait?[4.89,1.25,10.4]:[4.58,1.22,12.23+.1*dolly];
     this.fovOverride=portrait?1.11:Math.max(.64,2*Math.atan(.66/aspect));
    }else{
     c.eye=[p.x-10,4.1,p.z-10+dolly*2];c.target=[p.x+1,1.2,p.z+6];
    }
    c.initialized=false;return;
   }
   if(!photo&&!look){if(p.car!==null)c.yaw=D.turn(c.yaw,a.yaw,dt*1.6);}
   let distance=photo?c.photoDistance||10:p.car!==null?(c.mode===1?4.9:c.mode===2?17:8.5):(c.mode===2?10:4.3);
   let elevation=photo?c.pitch:.19+c.pitch*.6,base=p.car!==null?(photo?.85:1.1):(photo&&c.closeup?1.48:1.3);
   let target=[p.x,base+p.y,p.z],eye=[p.x-Math.sin(c.yaw)*distance*Math.cos(elevation),base+p.y+distance*Math.sin(elevation),p.z-Math.cos(c.yaw)*distance*Math.cos(elevation)];
   // Pull the camera forward when a building occludes the shoulder/chase view.
   for(let i=0;i<16;i++){let f=1-i/17,x=D.lerp(target[0],eye[0],f),z=D.lerp(target[2],eye[2],f);if(!this.world.blocked(x,z,.3)&&this.world.visible(p.x,p.z,x,z)){eye=[x,D.lerp(target[1],eye[1],f),z];break;}}
   if(!c.initialized){c.eye=eye;c.target=target;c.initialized=true;}else{c.eye=c.eye.map((v,i)=>D.damp(v,eye[i],photo?10:8,dt));c.target=c.target.map((v,i)=>D.damp(v,target[i],14,dt));}
  }
  // Metadata is computed once from immutable upload data, never from a mesh name.
  basicMaterialBatch(data){
   if(!(Array.isArray(data)||ArrayBuffer.isView(data))||!data.length||data.length%16)return false;
   for(let i=7;i<data.length;i+=16)if(!Number.isInteger(data[i])||data[i]<0||(data[i]>25 && data[i]!==shopDisplay.material))return false;
   return true;
  }
  chunkInstances(data){
   const groups=new Map(),gl=this.gl;
   for(let i=0;i<data.length;i+=16){const x=data[i],y=data[i+1],z=data[i+2],sx=data[i+4],sy=data[i+5],sz=data[i+6];const key=Math.max(sx,sz)>120?'global':Math.floor(x/84)+':'+Math.floor(z/84);let g=groups.get(key);if(!g){g={data:[],min:[Infinity,Infinity,Infinity],max:[-Infinity,-Infinity,-Infinity]};groups.set(key,g);}g.data.push(...data.slice(i,i+16));const r=Math.hypot(sx,sz)/2;for(let a=0;a<3;a++){const pos=[x,y,z][a],radius=a===1?sy/2:r;g.min[a]=Math.min(g.min[a],pos-radius);g.max[a]=Math.max(g.max[a],pos+radius);}}
   return [...groups.values()].map(g=>{g.buffer=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,g.buffer);gl.bufferData(gl.ARRAY_BUFFER,new Float32Array(g.data),gl.STATIC_DRAW);g.count=g.data.length/16;g.basicMaterials=this.basicMaterialBatch(g.data);delete g.data;return g;});
  }
  setFrustum(m){this.frustum=[];for(let r=0;r<3;r++)for(let sign of [-1,1])this.frustum.push([m[3]+sign*m[r],m[7]+sign*m[4+r],m[11]+sign*m[8+r],m[15]+sign*m[12+r]]);}
  visibleChunk(g){const o=this.renderOrigin||[0,0];return !this.frustum||this.frustum.every(p=>p[0]*((p[0]>=0?g.max[0]:g.min[0])-o[0])+p[1]*(p[1]>=0?g.max[1]:g.min[1])+p[2]*((p[2]>=0?g.max[2]:g.min[2])-o[1])+p[3]>=0);}
  drawMeshes(withTransparent=false){
   const gl=this.gl,original=gl.getParameter(gl.CURRENT_PROGRAM);
   const basic=original===this.sceneProgram?this.basicSceneProgram:null;
   // Uniform locations belong to their program. No getUniform/readback in this path.
   try{
   for(const program of basic?[basic,original]:[original]){
    gl.useProgram(program);gl.uniform1f(this.uniform(program,'uTime'),this.currentTime||0);
    if(this.browTexture){gl.activeTexture(gl.TEXTURE15);gl.bindTexture(gl.TEXTURE_2D,this.browTexture);gl.uniform1i(this.uniform(program,'uBrowFibres'),15);}
    if(this.appearanceTexture){gl.activeTexture(gl.TEXTURE7);gl.bindTexture(gl.TEXTURE_2D,this.appearanceTexture);gl.uniform1i(this.uniform(program,'uCharacterLooks'),7);}
    if(this.crowdTexture){gl.activeTexture(gl.TEXTURE3);gl.bindTexture(gl.TEXTURE_2D,this.crowdTexture);gl.uniform1i(this.uniform(program,'uCrowdBones'),3);}
    if(this.dualTexture){gl.activeTexture(gl.TEXTURE8);gl.bindTexture(gl.TEXTURE_2D,this.dualTexture);gl.uniform1i(this.uniform(program,'uCrowdDuals'),8);}
   }
   let program=original;
   const draw=m=>{
    gl.bindVertexArray(m.vao);const batches=m.chunks.filter(g=>this.visibleChunk(g));
    batches.push({buffer:m.dynamicBuffer,count:m.dynamicCount,dynamic:true});
    for(const batch of batches){
     const {buffer,count}=batch;if(!count)continue;
     const selected=basic&&!m.skinned&&!m.crowd&&!batch.dynamic&&batch.basicMaterials===true?basic:original;
     if(program!==selected){gl.useProgram(selected);program=selected;}
     gl.uniform1i(this.uniform(program,'uSkinned'),m.linearCrowd?3:m.crowd?2:m.skinned?1:0);
     if(m.skinned&&!m.crowd&&m.palette)gl.uniformMatrix4fv(this.uniform(program,'uBones[0]'),false,m.palette);
     const o=this.renderOrigin||[0,0];gl.uniform3fv(this.uniform(program,'uChunkOffset'),batch.dynamic?[0,0,0]:[(batch.baseX||0)-o[0],0,(batch.baseZ||0)-o[1]]);
     gl.bindBuffer(gl.ARRAY_BUFFER,buffer);for(let i=3;i<=6;i++){gl.enableVertexAttribArray(i);gl.vertexAttribPointer(i,4,gl.FLOAT,false,64,(i-3)*16);gl.vertexAttribDivisor(i,1);}
     // Only the high-detail skin batch has HM08 hand UVs. The two reduced
     // meshes share material 30 but retain the earlier procedural geometry.
     const hands=this.handDetailTexture&&m===this.meshes.hero_skin&&program===this.sceneProgram;
     if(hands){
      gl.activeTexture(gl.TEXTURE9);gl.bindTexture(gl.TEXTURE_2D,this.handDetailTexture);
      gl.uniform1i(this.uniform(program,'uHandPigment'),9);
      gl.uniform1i(this.uniform(program,'uUseHandPigment'),1);
     }
     try{gl.drawArraysInstanced(gl.TRIANGLES,0,m.count,count);}
     finally{if(hands)gl.uniform1i(this.uniform(program,'uUseHandPigment'),0);}
    }
   };
    const meshes=Object.values(this.meshes),shadow=original===this.shadowProgram;
    for(const m of meshes)if(!m.transparent&&(shadow||!m.browOverlay))draw(m);
    if(!shadow&&(withTransparent||this.browTexture)){
     gl.enable(gl.BLEND);gl.blendFunc(gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA);gl.depthMask(false);
     try{
      for(const m of meshes)if(m.browOverlay)draw(m);
      if(withTransparent)for(const m of meshes)if(m.transparent)draw(m);
     }finally{gl.depthMask(true);gl.disable(gl.BLEND);}
    }
   }finally{gl.useProgram(original);}
  }
  // All passes use the same linear-light colours and sun vector. The creator
  // keeps its calibrated inspection light, independent of the street weather.
  cityLight(){
   const mix=(a,b,t)=>a.map((v,i)=>D.lerp(v,b[i],t)),d=D.clamp(this.daylight||0,0,1);
   const lerpTime=(lo,hi)=>{const f=D.clamp((d-lo)/(hi-lo),0,1);return f*f*(3-2*f);};
   const wet=this.previewStudio?0:D.clamp(this.rain||0,0,1);
   const dawn=lerpTime(.04,.39),day=lerpTime(.36,.96);
   const light=(night,low,high)=>mix(mix(night,low,dawn),high,day);
   const sun=D.normalize(this.previewStudio?[-.55,.8,.42]:[-.55,.44-.29*dawn+.69*day,.42]);
   const direct=this.previewStudio?mix([1.4,1.65,1.9],[3.8,3.65,3.25],d):
    light([.48,.67,.99],[4.6,2.08,.84],[4.25,3.98,3.65]).map(v=>v*(1-.52*wet));
   const horizon=mix(light([.037,.068,.116],[1.05,.47,.256],[.72,.89,1.03]),
    light([.043,.075,.10],[.59,.37,.312],[.52,.635,.69]),wet);
   const zenith=mix(light([.003,.009,.024],[.071,.146,.265],[.064,.234,.55]),
    light([.009,.02,.035],[.084,.118,.162],[.145,.211,.275]),wet);
   return {sun,direct,horizon,zenith};
  }
  bindCityLight(program,light){
   const gl=this.gl;
   gl.uniform3fv(this.uniform(program,'uSun'),light.sun);
   gl.uniform3fv(this.uniform(program,'uDirect'),light.direct);
   gl.uniform3fv(this.uniform(program,'uZenith'),light.zenith);
   gl.uniform3fv(this.uniform(program,'uHorizon'),light.horizon);
  }
  sky(eye,target,up,time,aspect,fov){const gl=this.gl,p=this.skyProgram;gl.useProgram(p);this.bindCityLight(p,this.lightFrame||this.cityLight());gl.uniform1f(this.uniform(p,'uRain'),this.rain||0);gl.bindVertexArray(this.emptyVAO);gl.disable(gl.DEPTH_TEST);let forward=D.normalize(target.map((v,i)=>v-eye[i])),right=D.normalize(D.cross(forward,up)),skyUp=D.cross(right,forward);for(const [n,v]of [['uForward',forward],['uRight',right],['uUp',skyUp]])gl.uniform3fv(this.uniform(p,n),v);gl.uniform1f(this.uniform(p,'uTime'),time);gl.uniform1f(this.uniform(p,'uAspect'),aspect);gl.uniform1f(this.uniform(p,'uFov'),Math.tan(fov/2));gl.uniform1f(this.uniform(p,'uDaylight'),this.daylight||0);gl.drawArrays(gl.TRIANGLES,0,3);gl.enable(gl.DEPTH_TEST);}
  sceneUniforms(vp,eye,pass,sim,program=this.sceneProgram){this.setFrustum(vp);const gl=this.gl,p=program;gl.useProgram(p);gl.uniformMatrix4fv(this.uniform(p,'uVP'),false,vp);gl.uniformMatrix4fv(this.uniform(p,'uLightVP'),false,this.lightVP);gl.uniformMatrix4fv(this.uniform(p,'uReflectVP'),false,this.reflectVP);gl.uniform3fv(this.uniform(p,'uEye'),eye);gl.uniform1f(this.uniform(p,'uDaylight'),this.daylight||0);gl.uniform1f(this.uniform(p,'uStudio'),this.previewStudio?1:0);this.bindCityLight(p,this.lightFrame||this.cityLight());gl.uniform4fv(this.uniform(p,'uLights[0]'),this.lights);gl.uniform1f(this.uniform(p,'uTime'),sim.time);gl.uniform1f(this.uniform(p,'uRain'),this.rain);gl.uniform1i(this.uniform(p,'uPass'),pass);gl.uniform1i(this.uniform(p,'uShadows'),this.quality==='eco'||pass===1?0:1);gl.uniform1i(this.uniform(p,'uLightCount'),this.quality==='eco'?6:12);gl.uniform1f(this.uniform(p,'uShadowTexel'),1/this.shadowSize);
   const car=sim.player.car!==null?sim.actor():sim.cars[0],h=[car.x+Math.sin(car.yaw)*2.4,.75,car.z+Math.cos(car.yaw)*2.4];h[0]-=(this.renderOrigin?.[0]||0);h[2]-=(this.renderOrigin?.[1]||0);if(car.damage?.front>.8||car.empUntil>sim.time)h[1]=-1000;gl.uniform3fv(this.uniform(p,'uHeadPos'),h);gl.uniform3fv(this.uniform(p,'uHeadDir'),[Math.sin(car.yaw),-.05,Math.cos(car.yaw)]);
   for(const [i,n,tex]of [[0,'uShadow',this.shadowTex],[1,'uReflection',pass===1?this.white:this.reflection.tex],[2,'uSigns',this.signs]]){gl.activeTexture(gl.TEXTURE0+i);gl.bindTexture(gl.TEXTURE_2D,tex);gl.uniform1i(this.uniform(p,n),i);}
  }
  sceneLights(sim){return this.world.lights.filter((light,index)=>!sim.dynamics||sim.dynamics.lightActive(index));}
  render(sim){
   if(!this.canRender())return false;
   const gl=this.gl;this.frame++;this.updateDynamic(sim);const c=this.camera,aspect=this.canvas.width/this.canvas.height,fov=this.fovOverride||Math.PI*.36;this.lightFrame=this.cityLight();this.sun=this.lightFrame.sun;
   const o=this.renderOrigin||[0,0],eyeLocal=[c.eye[0]-o[0],c.eye[1],c.eye[2]-o[1]],targetLocal=[c.target[0]-o[0],c.target[1],c.target[2]-o[1]];const projection=D.M4.perspective(fov,aspect,.15,1000);this.vp=D.M4.multiply(projection,D.M4.lookAt(eyeLocal,targetLocal));
   const re=[eyeLocal[0],-eyeLocal[1],eyeLocal[2]],rt=[targetLocal[0],-targetLocal[1],targetLocal[2]];this.reflectVP=D.M4.multiply(projection,D.M4.lookAt(re,rt,[0,-1,0]));
   if(this.lightTime<sim.time-.35||this.lightTime<0||this.lightRevision!==sim.dynamics?.lightRevision||this.lightWorld!==sim.dynamics){const sorted=this.sceneLights(sim).sort((a,b)=>Math.hypot(a.x-c.target[0],a.z-c.target[2])-Math.hypot(b.x-c.target[0],b.z-c.target[2]));for(let i=0;i<12;i++){const l=sorted[i];this.lights.set(l?[l.x-o[0],l.y,l.z-o[1],l.downlight?-l.downlight:l.warm?1:0]:[0,-1000,0,0],i*4);}this.lightTime=sim.time;this.lightRevision=sim.dynamics?.lightRevision;this.lightWorld=sim.dynamics;}
   gl.enable(gl.DEPTH_TEST);gl.disable(gl.CULL_FACE);gl.disable(gl.BLEND);
   if(this.frame%3===1||!this.lightVP||this.shadowElevation!==this.sun[1]){this.shadowElevation=this.sun[1];let t=[Math.round(targetLocal[0]/4)*4,0,Math.round(targetLocal[2]/4)*4],eye=t.map((v,i)=>v+this.sun[i]*170);this.lightVP=D.M4.multiply(D.M4.ortho(this.previewStudio?-3:-110,this.previewStudio?3:110,this.previewStudio?-3:-110,this.previewStudio?3:110,1,350),D.M4.lookAt(eye,t));
    if(this.quality!=='eco'){gl.bindFramebuffer(gl.FRAMEBUFFER,this.shadowFB);gl.viewport(0,0,this.shadowSize,this.shadowSize);gl.clear(gl.DEPTH_BUFFER_BIT);gl.useProgram(this.shadowProgram);gl.uniform1f(this.uniform(this.shadowProgram,'uTime'),sim.time);gl.uniform1f(this.uniform(this.shadowProgram,'uDaylight'),this.daylight||0);gl.uniformMatrix4fv(this.uniform(this.shadowProgram,'uVP'),false,this.lightVP);this.setFrustum(this.lightVP);this.drawMeshes();}
   }
   if(this.rain>.01){gl.bindFramebuffer(gl.FRAMEBUFFER,this.reflection.fb);gl.viewport(0,0,this.reflection.w,this.reflection.h);gl.clear(gl.DEPTH_BUFFER_BIT);this.sky(re,rt,[0,-1,0],sim.time,aspect,fov);this.sceneUniforms(this.reflectVP,re,1,sim,this.basicSceneProgram);this.sceneUniforms(this.reflectVP,re,1,sim);this.drawMeshes(true);}
   gl.bindFramebuffer(gl.FRAMEBUFFER,this.scene.fb);gl.viewport(0,0,this.scene.w,this.scene.h);gl.clear(gl.DEPTH_BUFFER_BIT);this.sky(eyeLocal,targetLocal,[0,1,0],sim.time,aspect,fov);this.sceneUniforms(this.vp,eyeLocal,0,sim,this.basicSceneProgram);this.sceneUniforms(this.vp,eyeLocal,0,sim);this.drawMeshes(true);
   gl.bindFramebuffer(gl.FRAMEBUFFER,null);gl.viewport(0,0,this.canvas.width,this.canvas.height);gl.disable(gl.DEPTH_TEST);gl.useProgram(this.postProgram);gl.bindVertexArray(this.emptyVAO);gl.activeTexture(gl.TEXTURE0);gl.bindTexture(gl.TEXTURE_2D,this.scene.tex);gl.uniform1i(this.uniform(this.postProgram,'uScene'),0);
   gl.activeTexture(gl.TEXTURE1);gl.bindTexture(gl.TEXTURE_2D,this.scene.depthTex||this.white);
   gl.uniform1i(this.uniform(this.postProgram,'uDepth'),1);
   gl.uniform1f(this.uniform(this.postProgram,'uContactScale'),this.scene.depthTex&&!this.previewStudio?this.scene.h/(2*Math.tan(fov/2)):0);
   gl.activeTexture(gl.TEXTURE0);
   gl.uniform2f(this.uniform(this.postProgram,'uResolution'),this.canvas.width,this.canvas.height);gl.uniform1f(this.uniform(this.postProgram,'uTime'),sim.time);gl.uniform1f(this.uniform(this.postProgram,'uRain'),this.rain);gl.uniform1f(this.uniform(this.postProgram,'uBloom'),this.bloom);gl.uniform1f(this.uniform(this.postProgram,'uDamage'),Math.max((100-sim.player.health)/100,sim.actor().hit||0));gl.drawArrays(gl.TRIANGLES,0,3);
  }
  project(x,y,z){return D.M4.project(this.vp,[x-(this.renderOrigin?.[0]||0),y,z-(this.renderOrigin?.[1]||0)]);}
 }
 D.Renderer=Renderer;
})(DC);
