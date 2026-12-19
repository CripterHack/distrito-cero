"""Exercise the character sliders on the live player VAOs in a private WebGL2 page.

The neutral bone palette isolates bind-space fitting. The measurements describe
the sampled shapes. Check the hand uploads against the contact-test source,
then use posed draws to verify the trouser weights and jacket fold.
"""
import argparse
import hashlib
import json
from pathlib import Path

from playwright.sync_api import sync_playwright

from character_benchmark import FIX
from qa_support import launch_options


ROOT = Path(__file__).resolve().parents[1]
PROBE = r"""async matrix => {
 const D=DC, r=DC_APP.renderer, g=r.gl, A=D.Appearance;
 DC_APP.stopFrame();qaStopFrames();await r.humanReady;
 const check=(ok,message)=>{if(!ok)throw Error(message);};
 check(await r.playerOutfitReady,'Missing urban outfit');
 const sliders=['Build','Face','Neck','NeckLength','HairVolume'];
 for(const name of sliders){
  const input=document.getElementById('character'+name);
  check(input.min==='-100'&&input.max==='100'&&(!input.step||input.step==='1'),name);
 }
 const values=[-1,-.5,0,.5,1], neutral=A.default();
 const body=n=>r.lodParts[0].find(p=>p.name===n);
 const styles=A.hairstyles.map((_,i)=>r.getHairParts(i,0));
 const part=body('face'), face=r.meshes[part.key];
 check(part.material===40&&face.count>0&&face.count%3===0,'Unexpected face mesh');

 // Capture the real player palettes before transform feedback takes over the
 // instance attributes. Weapon handling and head turns can both close the armhole.
 DCCharacterBenchmark.init();
 const posed=[];
 function capture(pose,look,sample,phase){
  const result=DCCharacterBenchmark.applyCase({pose,look,sample,time:matrix.time,
   yaw:matrix.cameras['three-quarter'],light:'neutral',daylight:matrix.lights.neutral});
  check(result.storageUntouched&&result.liveSimulationUntouched,'Fixture side effect');
  check(r.dynamic.playerOutfit_jacket?.[15]===200,'Missing player jacket '+pose);
  for(const name of ['skin','nails']){
   const {key,material}=body(name), instance=r.dynamic[key];
   check(instance?.[15]===200&&instance[7]===material,'Missing player '+name+' '+pose);
  }
  if(phase)check(result.equipment?.phase===phase,'Wrong equipment phase '+pose);
  posed.push({pose,look,matrices:r.heroPalette.slice()});
 }
 const extreme={...neutral,...matrix.profiles.extreme};
 for(const look of [neutral,extreme]){
  capture('aim',look,matrix.poses.aim,'Apuntar');
  capture('reload',look,matrix.poses.reload,'Recargar');
 }
 for(const sign of [-1,1]){
  const neck=matrix.poses.neck;
  capture('turn'+sign,extreme,{...neck,actor:{...neck.actor,lookYaw:sign*.8,lookRoll:sign*.03}});
 }

 // Reuse the exact vertex shader object and player vertex arrays. Replace
 // only the instance attributes with one character at the origin, slot 0.
 const vs=g.getAttachedShaders(r.sceneProgram).find(s=>g.getShaderParameter(s,g.SHADER_TYPE)===g.VERTEX_SHADER);
 const program=g.createProgram(), fs=g.createShader(g.FRAGMENT_SHADER);
 g.shaderSource(fs,'#version 300 es\nprecision highp float;out vec4 color;void main(){color=vec4(1.);}');
 g.compileShader(fs);g.attachShader(program,vs);g.attachShader(program,fs);
 g.transformFeedbackVaryings(program,['vWorld','vNormal'],g.INTERLEAVED_ATTRIBS);g.linkProgram(program);
 check(g.getProgramParameter(program,g.LINK_STATUS),g.getProgramInfoLog(program));
 g.useProgram(program);
 const u=k=>g.getUniformLocation(program,k);
 g.uniform1i(u('uSkinned'),2);g.uniform1i(u('uCrowdBones'),3);
 g.uniform1f(u('uDaylight'),.5);
 for(const key of ['uVP','uLightVP','uReflectVP'])g.uniformMatrix4fv(u(key),false,D.M4.identity());
 const texture=(key,unit,buf)=>{
  g.activeTexture(g.TEXTURE0+unit);g.bindTexture(g.TEXTURE_2D,g.createTexture());
  for(const f of [g.TEXTURE_MIN_FILTER,g.TEXTURE_MAG_FILTER])g.texParameteri(g.TEXTURE_2D,f,g.NEAREST);
  g.texImage2D(g.TEXTURE_2D,0,g.RGBA32F,buf.length/4,1,0,g.RGBA,g.FLOAT,buf);
  g.uniform1i(u(key),unit);
 };
 const palette=new Float32Array(D.SkinRig.bones.length*8), pixels=new Float32Array(8);
 D.DualQuaternion.pack(D.SkinRig.rest(),palette,0);
 texture('uCrowdDuals',8,palette);texture('uCharacterLooks',9,pixels);
 const target=g.createBuffer();
 g.bindTransformFeedback(g.TRANSFORM_FEEDBACK,g.createTransformFeedback());
 g.bindBuffer(g.TRANSFORM_FEEDBACK_BUFFER,target);
 const maxCount=Math.max(...[...r.lodParts[0],...r.playerOutfitParts,...styles.flat()].map(p=>r.meshes[p.key].count));
 g.bufferData(g.TRANSFORM_FEEDBACK_BUFFER,maxCount*24,g.DYNAMIC_READ);
 g.bindBufferBase(g.TRANSFORM_FEEDBACK_BUFFER,0,target);
 g.enable(g.RASTERIZER_DISCARD);
 g.vertexAttrib4f(3,0,0,0,0);g.vertexAttrib4f(6,0,0,0,200);
 function source(mesh){
  const raw=new Float32Array(mesh.count*16);
  g.bindBuffer(g.ARRAY_BUFFER,mesh.vbo);g.getBufferSubData(g.ARRAY_BUFFER,0,raw);
  return raw;
 }
 const raw=source(face);
 const report={version:D.BuildInfo.version,faceTriangles:face.count/3,values,
  faceDraws:0,rigidDraws:0,hairDraws:0,maxNormalError:0,maxCpuDeltaMm:0,
  anchorDeltaMm:0,eyeDeltaMm:0,scalpDeltaMm:0,blinkTravelMm:0,flipped:0,minAreaRatio:1,
  styleTravelMm:[],landmarks:[],seams:[]};
 function draw(p,look,time=1,seat=0){
  const {build,face,neck,neckLength,hairStyle,hairVolume}=look;
  check(A.valid(look),'Invalid look');
  pixels.set([build,face,hairStyle,neck,neckLength,hairVolume,1,seat]);
  g.texSubImage2D(g.TEXTURE_2D,0,0,0,2,1,g.RGBA,g.FLOAT,pixels);
  const mesh=r.meshes[p.key], out=new Float32Array(mesh.count*6);
  g.bindVertexArray(mesh.vao);
  for(const i of [3,4,5,6])g.disableVertexAttribArray(i);
  g.vertexAttrib4f(4,1,1,1,p.material);g.vertexAttrib4f(5,...p.color,0);
  g.uniform1f(u('uTime'),time);
  g.beginTransformFeedback(g.POINTS);g.drawArrays(g.POINTS,0,mesh.count);g.endTransformFeedback();
  g.getBufferSubData(g.TRANSFORM_FEEDBACK_BUFFER,0,out);
  check(g.getError()===g.NO_ERROR&&!g.isContextLost(),'WebGL feedback '+p.key);
  let max=0;
  for(let j=0;j<out.length;j+=6){
   const n=out[j+3]**2+out[j+4]**2+out[j+5]**2;
   max=Math.max(max,Math.abs(n-1));
   if(!Number.isFinite(out[j]+out[j+1]+out[j+2]+n))throw Error('Non-finite '+p.key);
  }
  report.maxNormalError=Math.max(report.maxNormalError,max);
  return out;
 }
 const dist=(a,b,j,dy=0)=>Math.sqrt((a[j]-b[j])**2+(a[j+1]-b[j+1]-dy)**2+(a[j+2]-b[j+2])**2)*1000;
 function cross(points,j){
  const x=points[j+6]-points[j],y=points[j+7]-points[j+1],z=points[j+8]-points[j+2];
  const u=points[j+12]-points[j],v=points[j+13]-points[j+1],w=points[j+14]-points[j+2];
  return [y*w-z*v,z*u-x*w,x*v-y*u];
 }
 const ref=draw(part,neutral);
 const anchors=[],cpu=[],jaw=[],nose=[],lids=[],scalp=[];
 // Regions use metres in the undropped HM08 frame. Reserve the orbit above
 // 1.655 m, the attachment below the chin and the posterior cranial shell.
 for(let i=0;i<face.count;i++){
  const x=Math.abs(raw[i*16]),y=raw[i*16+1],z=raw[i*16+2];
  if(y>=1.655||y<=1.530||z<=0||(x>=.078&&y>=1.615))anchors.push(6*i);
  if(y>=1.655&&y<=1.681&&Math.abs(x-.03365)<.020&&z>.079)lids.push(6*i);
  if(y>1.69)scalp.push(6*i);
  if(i%131===0)cpu.push(i);
  if(y>1.57&&y<1.60&&z>.035)jaw.push(6*i);
  if(y>1.615&&y<1.66&&x<.012)nose.push(6*i+2);
 }
 check(jaw.length&&nose.length&&lids.length&&scalp.length,'Empty landmark region');
 const maxShift=(list,data,base)=>{
  let max=0;
  for(const j of list)max=Math.max(max,dist(data,base,j));
  return max;
 };
 function anchorsError(data,base){
  report.anchorDeltaMm=Math.max(report.anchorDeltaMm,maxShift(anchors,data,base));
  report.eyeDeltaMm=Math.max(report.eyeDeltaMm,maxShift(lids,data,base));
  report.scalpDeltaMm=Math.max(report.scalpDeltaMm,maxShift(scalp,data,base));
 }
 function inspect(look,base,data=draw(part,look)){
  const {face,neck,build,neckLength}=look;
  report.faceDraws++;
  anchorsError(data,base);
  for(const i of cpu){
   const xyz=raw.subarray(16*i,16*i+3);
   const shaped=A.shapePoint(xyz,40,build,face,neck);
   const fitted=D.CharacterFit.point(shaped,D.CharacterFit.drop(neckLength));
   for(let k=0;k<3;k++)report.maxCpuDeltaMm=Math.max(report.maxCpuDeltaMm,Math.abs(fitted[k]-data[6*i+k])*1000);
  }
  for(let j=0;j<data.length;j+=18){
   const [x,y,z]=cross(ref,j),[u,v,w]=cross(data,j);
   const mag=x*x+y*y+z*z;
   if(!mag)continue;
   if(x*u+y*v+z*w<=0)report.flipped++;
   report.minAreaRatio=Math.min(report.minAreaRatio,Math.sqrt((u*u+v*v+w*w)/mag));
  }
  return data;
 }
 // Every effective combination of the four face/neck controls at five stops.
 // Include all 32 corners of the five-dimensional range, although hair
 // volume normally only affects the separate groom attributes.
 for(const build of values)for(const neck of values)for(const neckLength of values){
  const look={...neutral,build,neck,neckLength};
  const base=draw(part,look);
  for(const face of values){
   inspect({...look,face,hairVolume:-face},base,face===0?base:undefined);
   if(Math.abs(face*build*neck*neckLength)===1)inspect({...look,face,hairVolume:face},base);
  }
 }
 for(let i=-100;i<=100;i++){
  const face=i/100, data=inspect({...neutral,face},ref);
  const sides=jaw.map(j=>data[j]);
  const width=(Math.max(...sides)-Math.min(...sides))*1000;
  const depth=Math.max(...nose.map(j=>data[j]))*1000;
  report.landmarks.push({face,width,depth});
 }
 // A closed or moving lid must retain exactly the same trajectory as the
 // neutral face. Use the same blink phase and the same neck fit for both.
 for(const time of [.0425,.085]){
  const base=draw(part,neutral,time);
  report.blinkTravelMm=Math.max(report.blinkTravelMm,maxShift(lids,base,ref));
  for(const face of values){
   const data=draw(part,{...neutral,face},time);
   anchorsError(data,base);
  }
 }
 for(const p of ['eye','iris','pupil','hair'].map(body)){
  const base=draw(p,neutral);
  for(const face of values)for(const neckLength of values){
   const data=draw(p,{...neutral,neckLength,face,build:face,neck:-face});
   const shift=D.CharacterFit.drop(0)-D.CharacterFit.drop(neckLength);
   for(let j=0;j<data.length;j+=6)report.anchorDeltaMm=Math.max(report.anchorDeltaMm,dist(data,base,j,shift));
   report.rigidDraws++;
  }
 }
 // Hair changes radially, while the neck shifts the whole head rigidly.
 // Measure the actual stroke from a fixed reference, in the same head space.
 const hairRefs=styles.map((parts,hairStyle)=>parts.map(p=>draw(p,{...neutral,hairStyle})));
 function groomTravel(look){
  const {hairStyle,neckLength}=look,shift=D.CharacterFit.drop(0)-D.CharacterFit.drop(neckLength);
  let max=0;
  for(const [index,p] of styles[hairStyle].entries()){
   const data=draw(p,look),ref=hairRefs[hairStyle][index];
   for(let j=0;j<data.length;j+=6)max=Math.max(max,dist(data,ref,j,shift));
   report.hairDraws++;
  }
  return max;
 }
 const withVolume=[];
 for(const [hairStyle,parts] of styles.entries()){
  const travels=values.map(hairVolume=>groomTravel({...neutral,hairStyle,hairVolume}));
  report.styleTravelMm.push(Math.max(...travels));
  if(parts.some(p=>r.meshes[p.key].groomMorph))withVolume.push(hairStyle);
  for(const hairVolume of values){
   const look={...neutral,hairStyle,hairVolume,neckLength:hairVolume,face:-hairVolume,build:1,neck:-1};
   for(const p of parts){
    const base=draw(p,{...neutral,hairStyle,hairVolume}),data=draw(p,look);
    const shift=D.CharacterFit.drop(0)-D.CharacterFit.drop(hairVolume);
    for(let j=0;j<data.length;j+=6)report.anchorDeltaMm=Math.max(report.anchorDeltaMm,dist(data,base,j,shift));
   }
  }
 }
 // Coprime strides modulo 201 visit every slider stop once per axis. The
 // other four sliders also move. This is a sample of their interactions.
 const axes=['face','build','neck','neckLength','hairVolume'], steps=[1,23,47,83,107];
 const seen=axes.map(()=>new Set());
 report.maxVolumeErrorMm=0;
 for(let i=0;i<201;i++){
  const hairStyle=withVolume[i%withVolume.length];
  const look={...neutral,hairStyle};
  for(const [j,key] of axes.entries()){
   const stop=(i*steps[j]+31*j)%201-100;
   seen[j].add(stop);
   look[key]=stop/100;
  }
  inspect(look,draw(part,{...look,face:0}));
  const expected=report.styleTravelMm[hairStyle]*Math.abs(look.hairVolume);
  report.maxVolumeErrorMm=Math.max(report.maxVolumeErrorMm,Math.abs(groomTravel(look)-expected));
 }
 check(seen.every(v=>v.size===201)&&withVolume.length===9,'Incomplete slider coverage');
 // The trouser seam is above the fitted relief field. Use the same pre-fit
 // VBO and a central-difference Jacobian on both seams and the sleeve caps.
 const urbanPart=name=>r.playerOutfitParts.find(p=>p.name===name);
 const cross3=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]];
 function transformedNormal(n,epsilon,at){
  const cols=[0,1,2].map(axis=>{
   const high=at(axis,epsilon),low=at(axis,-epsilon);
   return high.map((x,k)=>(x-low[k])/(2*epsilon));
  });
  const cof=cols.map((_,k)=>cross3(cols[(k+1)%3],cols[(k+2)%3]));
  const normal=[0,1,2].map(k=>cof.reduce((sum,c,t)=>sum+n[t]*c[k],0));
  const size=Math.hypot(...normal);
  return normal.map(v=>v/size);
 }
 const jacketRest=new Map();
 for(const p of [body('pants'),urbanPart('jeans'),urbanPart('jacket')]){
  const jacket=p.material===54;
  const mesh=r.meshes[p.key], src=source(mesh);
  const selected=[];
  for(let i=0;i<mesh.count;i++){
   const y=src[i*16+1];
   if(jacket ? y>1.38&&Math.abs(src[i*16])>.16 : y>.67&&y<.94&&Math.abs(src[i*16])<.12)selected.push(i);
  }
  check(selected.length>0,'Missing seam');
  const seam={material:p.material,corners:selected.length,maxPositionErrorMm:0,maxNormalError:0};
  for(const build of values){
   const data=draw(p,{...neutral,build}),epsilon=.00001;
   if(jacket)jacketRest.set(build,data);
   const shape=v=>{
    const point=A.shapePoint(v,p.material,build,0,0);
    return jacket?D.CharacterFit.point(point,D.CharacterFit.drop()):point;
   };
   for(const i of selected){
    const xyz=Array.from(src.subarray(i*16,i*16+3)),position=shape(xyz);
    const normal=transformedNormal(src.subarray(i*16+3,i*16+6),epsilon,(axis,h)=>{
     const v=xyz.slice();
     v[axis]+=h;
     return shape(v);
    });
    for(let k=0;k<3;k++){
     seam.maxPositionErrorMm=Math.max(seam.maxPositionErrorMm,1000*Math.abs(data[6*i+k]-position[k]));
     seam.maxNormalError=Math.max(seam.maxNormalError,Math.abs(data[6*i+k+3]-normal[k]));
    }
   }
  }
  report.seams.push(seam);
 }
 // A CPU-only fit would leave the original weights on the live mesh.
 // Check the actual uploads, including the zipper hardware and the UV flip.
 for(const part of [body('jacket'),body('pants'),body('metal'),urbanPart('jeans'),urbanPart('shirt'),urbanPart('jacket')]){
  const {name,material,key}=part, actual=source(r.meshes[key]);
  const urban=material>=54;
  const src=(urban?D.PlayerOutfitData:D.HeroAsset).parts.find(p=>p.name===name);
  const expected=urban?D.PlayerOutfitData.decode(src):D.Realism.decode(src);
  if(name==='pants'||name==='jeans')D.GarmentFit.jeans(expected,urban);
  if(name==='pants'){D.GarmentFit.knees(expected);D.GarmentFit.lining(expected);}
  if(urban){
   if(name==='jacket')D.JacketFit.fit(expected);
   if(name==='shirt')D.JacketFit.frontSeam(expected);
   for(let i=7;i<expected.length;i+=16)expected[i]=1-expected[i];
  }else D.GarmentFit.hem(expected,name);
  check(expected.length===actual.length&&actual.every((x,i)=>x===expected[i]),'Incorrect VBO '+key);
 }
 // The contact tests use the new LOD0 shell. Verify that the active player
 // arrays bind that exact stream, including normals, UVs, joints and weights.
 report.handVbos=[];
 for(const name of ['skin','nails']){
  const part=body(name), mesh=r.meshes[part.key], asset=D.PlayerHands[name];
  check(part.material===asset.material&&part.vertices===asset.vertices&&mesh.count===asset.vertices,
   'Incorrect player hand metadata '+name);
  g.bindVertexArray(mesh.vao);
  for(const loc of [0,1,2,7,8]){
   check(g.getVertexAttrib(loc,g.VERTEX_ATTRIB_ARRAY_BUFFER_BINDING)===mesh.vbo,'Wrong hand buffer '+name);
  }
  const actual=source(mesh), expected=D.Realism.decode(asset);
  check(g.getBufferParameter(g.ARRAY_BUFFER,g.BUFFER_SIZE)===expected.byteLength,'Wrong hand buffer size '+name);
  let matchedCorners=0;
  for(let i=0;i<actual.length;i+=16){
   let k=0;
   while(k<16&&actual[i+k]===expected[i+k])k++;
   if(k===16)matchedCorners++;
  }
  report.handVbos.push({name,corners:mesh.count,matchedCorners});
 }
 // Keep the measured cloth relief from the identity palette when comparing
 // the skinned legs. ShapePoint alone omits the transferred folds.
 const legRest=new Map([-1,0,1].map(build=>[build,draw(body('pants'),{...neutral,build})]));
 report.maxBendErrorMm=0;
 report.jacketMotion=[];
 const steering=[-.5,-.24,.5].map(steerAngle=>{
  const car={x:0,z:0,yaw:0,steerAngle};
  return {...D.carPoint(car,-.38,-.20),yaw:0,y:-.29,seated:true,seatBlend:1,handTargets:D.VehicleCabin.hands(car)};
 });
 function checkRig(matrices,looks,{pose,handTargets,seatBlend=0}){
  const seat=handTargets?0:seatBlend;
  const deltaMm=(v,out,k)=>1000*Math.hypot(v[0]-out[k],v[1]-out[k+1],v[2]-out[k+2]);
  D.DualQuaternion.pack(matrices,palette,0);
  g.activeTexture(g.TEXTURE0+8);
  g.texSubImage2D(g.TEXTURE_2D,0,0,0,palette.length/4,1,g.RGBA,g.FLOAT,palette);
  g.activeTexture(g.TEXTURE0+9);
  for(const part of [body('pants'),urbanPart('jeans'),urbanPart('jacket')]){
   const jacket=part.material===54;
   if((pose||handTargets)&&!jacket)continue;
   const src=source(r.meshes[part.key]);
   for(const look of looks){
    const {build,face,neck,neckLength}=look;
    const out=draw(part,look,1,seat);
    const controls=jacket&&D.JacketFit.pose(matrices,build);
    let errorMm=0,travelMm=0,normalCorners=0,normalError=0;
    for(let i=0;i<src.length;i+=16){
     // Use the measured surface across the knee and gathered ankle.
     const leg=part.material===32&&src[i+1]>.09&&src[i+1]<=.67;
     if(!jacket&&!leg&&(src[i+1]<=.67||src[i+1]>1.025))continue;
     const joints=src.subarray(i+8,i+12),weights=src.subarray(i+12,i+16);
     const k=i/16*6;
     const bind=src.subarray(i,i+3);
     const rest=leg?legRest.get(build).subarray(k,k+3):A.shapePoint(bind,part.material,build,face,neck);
     const p=jacket?D.CharacterFit.point(D.JacketFit.flex(rest,joints,weights,build,seat),D.CharacterFit.drop(neckLength)):rest;
     const skin=D.DualQuaternion.transform(palette,p,joints,weights);
     if(pose)travelMm=Math.max(travelMm,deltaMm(skin,out,k));
     const q=jacket?D.JacketFit.motion(controls,skin,bind,joints,weights):skin;
     errorMm=Math.max(errorMm,deltaMm(q,out,k));
     // Reuse the unposed normal below the neck masks. Avoid the two
     // slope changes of the cuff taper and sample every 31st corner.
     const y=bind[1],eps=.000001;
     if(pose&&i%(31*16)===0&&y>.91+eps&&y<1.446&&Math.abs(y-1.03)>eps){
      const n=jacketRest.get(build).subarray(k+3,k+6);
      const expected=transformedNormal(n,eps,(axis,h)=>{
       // Differentiate along the skinned bind axes with fixed weights.
       const v=p.slice(),b=Array.from(bind);
       v[axis]+=h;b[axis]+=h;
       const s=D.DualQuaternion.transform(palette,v,joints,weights);
       return D.JacketFit.motion(controls,s,b,joints,weights);
      });
      for(let a=0;a<3;a++)normalError=Math.max(normalError,Math.abs(expected[a]-out[k+3+a]));
      normalCorners++;
     }
    }
    if(pose)report.jacketMotion.push({pose,build,travelMm,errorMm,normalCorners,normalError});
    report.maxBendErrorMm=Math.max(report.maxBendErrorMm,errorMm);
   }
  }
 }
 for(const actor of [...steering,{moveSpeed:6.1,walk:1.1,sprintBlend:1},{crouch:1},{seated:true,seatBlend:.8},{seated:true,seatBlend:1},{moveSpeed:6.1,walk:Math.PI/2}]){
  const rig=D.SkinRig.pose({...actor,neckDrop:D.CharacterFit.drop()},matrix.time);
  checkRig(rig.matrices,[-1,0,1].map(build=>({...neutral,build})),actor);
 }
 for(const {matrices,look,pose} of posed)checkRig(matrices,[look],{pose});
 return report;
}"""


def run(html):
    raw = html.read_bytes()
    with sync_playwright() as pw, pw.chromium.launch(**launch_options()) as browser:
        page = browser.new_page(viewport={'width': 320, 'height': 300})
        # Allow boot, then avoid spending test time on unrelated menu frames.
        freeze = '''(()=>{const request=window.requestAnimationFrame;
        window.requestAnimationFrame=fn=>request(t=>{if(!window.DC_APP)fn(t);});})();'''
        page.set_content(raw.decode().replace('<script>', '<script>'+FIX+freeze, 1), timeout=180000)
        page.wait_for_function('!!window.DC_APP', polling=50, timeout=180000)
        page.add_script_tag(content=(ROOT/'tools/qa/character_stage.js').read_text())
        result = page.evaluate(PROBE, json.loads((ROOT/'tests/benchmarks/characters.json').read_text()))
        result.update(browser=browser.version, htmlSha256=hashlib.sha256(raw).hexdigest())
    return result


def verify(r):
    assert r['faceDraws'] == 5**4 + 16 + 201 + 201 and r['rigidDraws'] == 4 * 5**2
    assert [p['name'] for p in r['handVbos']] == ['skin', 'nails']
    for part in r['handVbos']:
        assert part['matchedCorners'] == part['corners'] > 0, part
    # A 5 μm tolerance is 1/20 of the asset's 0.1 mm position increment.
    assert r['maxBendErrorMm'] < .005, r['maxBendErrorMm']
    # Agreement with a no-op CPU reference alone would hide a disabled correction.
    assert len(r['jacketMotion']) == 6
    for row in r['jacketMotion']:
        assert row['travelMm'] > .1 and row['errorMm'] < .005, row
        assert row['normalCorners'] > 0 and row['normalError'] < .001, row
    assert r['maxNormalError'] < 1e-5, r['maxNormalError']
    assert r['maxCpuDeltaMm'] < .005, r['maxCpuDeltaMm']
    assert r['flipped'] == 0 and r['minAreaRatio'] > 0
    assert r['anchorDeltaMm'] < .005, r['anchorDeltaMm']
    assert r['blinkTravelMm'] > 1, 'The neutral lid must actually close'
    # The buzz cut and bald style have no volume control.
    assert r['maxVolumeErrorMm'] < .005, r['maxVolumeErrorMm']
    assert len(r['styleTravelMm']) == 11
    for style, travel in enumerate(r['styleTravelMm']):
        assert (travel == 0 if style in (1, 3) else travel > 1), (style, travel)
    points = r['landmarks']
    assert len(points) == 201
    # Mirror the 10 and 6 mm movement gates used by the CPU landmarks.
    # Width spans two sides so its maximum increment is twice the depth gate.
    for key, minimum, jump in [('width', 10, .5), ('depth', 6, .25)]:
        assert points[-1][key] - points[0][key] >= minimum, key
        for a, b in zip(points, points[1:]):
            assert 0 < b[key] - a[key] < jump, (key, a, b)
    assert [p['material'] for p in r['seams']] == [32, 56, 54]
    for seam in r['seams']:
        assert seam['maxPositionErrorMm'] < .005, seam
        assert seam['maxNormalError'] < .001, seam


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--html', type=Path, default=ROOT/'index.html')
    parser.add_argument('--out', type=Path)
    args = parser.parse_args()
    result = run(args.html)
    if args.out:
        args.out.parent.mkdir(exist_ok=True, parents=True)
        args.out.write_text(json.dumps(result, indent=2)+'\n')
    print({**result, 'landmarks': result['landmarks'][::50]}, flush=True)
    verify(result)
