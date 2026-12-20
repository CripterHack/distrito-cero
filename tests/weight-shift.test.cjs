'use strict';
const test=require('node:test'),assert=require('node:assert/strict');
const fs=require('node:fs'),vm=require('node:vm');
for(const name of ['core','character-motion','skin-rig','market-ped-data','market-ped-pose','market-ped-eyes']){
 vm.runInThisContext(fs.readFileSync('src/'+name+'.js','utf8'));
}
const R=DC.SkinRig,TAU=Math.PI*2;
const bone=(q,key)=>q.matrices.subarray(R.ids[key]*16,R.ids[key]*16+16);
const point=(q,key)=>R.transform(bone(q,key),R.bones[R.ids[key]][2]);
const yaw=(q,key)=>Math.atan2(bone(q,key)[8],bone(q,key)[10]);
const walk={moveSpeed:1.4},run={moveSpeed:6.2,sprintBlend:1};
const span=values=>Math.max(...values)-Math.min(...values);
const dist=(a,b)=>Math.hypot(...a.map((v,i)=>v-b[i]));

test('free gait transfers weight to the supporting hip and preserves alternate heel strikes',()=>{
 for(const actor of [walk,run]){
  const {duty}=DC.NaturalMotion.gait(actor.moveSpeed,actor.sprintBlend);
  for(const [side,sign] of [['L',-1],['R',1]]){
   const phase=sign===1?Math.PI:0;
   const heel=R.pose({...actor,walk:phase},.5);
   const middle=R.pose({...actor,walk:phase+duty*Math.PI},.5);
   const shift=point(middle,'pelvis')[0]*sign;
   assert.ok(middle.feet[side].contact);
   assert.ok(shift>(actor===walk?.018:.008)&&shift<.04,'mid-stance transfer '+shift);
   assert.ok(yaw(heel,'pelvis')*sign<-.03&&yaw(heel,'chest')*sign>.04);
   assert.ok(Math.abs(yaw(heel,'head'))<Math.abs(yaw(heel,'chest'))*.65);
   assert.ok(point(heel,'hand'+side)[2]<-.04);
  }
 }
});

test('elbow and wrist follow the arm through free walking and running instead of staying locked',()=>{
 for(const actor of [walk,run]){
  const samples=Array.from({length:48},(_,i)=>R.pose({...actor,walk:i*TAU/48},1));
  for(const [side,k] of [['left','L'],['right','R']]){
   const elbow=samples.map(q=>q.pose[side].elbow);
   assert.ok(span(elbow)>(actor===walk?.14:.32),'elbow excursion '+span(elbow));
   assert.ok(Math.min(...elbow)>.07&&Math.max(...elbow)<1.7);
   const wrist=samples.map(q=>{
    const f=bone(q,'forearm'+k),h=bone(q,'hand'+k);
    return f[8]*h[4]+f[9]*h[5]+f[10]*h[6];
   });
   assert.ok(span(wrist)>.05);
   for(const q of samples){
    assert.ok(Math.abs(dist(point(q,'upperArm'+k),point(q,'forearm'+k))-Math.hypot(.0423,.300))<1e-5);
    assert.ok(Math.abs(dist(point(q,'forearm'+k),point(q,'hand'+k))-Math.hypot(.0099,.250))<1e-5);
   }
  }
 }
});

test('idle shifts recover slowly without moving the feet or changing an explicit contact pose',()=>{
 const poses=Array.from({length:90},(_,i)=>R.pose({variant:2},i/8));
 const transfer=span(poses.map(q=>point(q,'pelvis')[0]));
 assert.ok(transfer>.007&&transfer<.03,'idle range '+transfer);
 assert.ok(span(poses.map(q=>point(q,'upperArmL')[2]))>.006);
 for(const k of ['L','R'])for(const q of poses)assert.ok(dist(q.feet[k].ankle,poses[0].feet[k].ankle)<1e-5);
 for(const actor of [{seated:true},{accessPhase:'open'},{carry:true},{y:.3},{handTargets:{L:{weight:0}}},{weaponPose:{aim:1,brace:.9,reload:0,kick:0}}]){
  assert.ok(Math.abs(point(R.pose({...actor,...walk,walk:1},1),'pelvis')[0])<1e-6);
 }
});

test('double support, swing and run preserve the foot targets through each stride',()=>{
 for(const moveSpeed of [.03,.3,.9,1.4,2,3.3,4.4,6.2,8]){
  for(const crouch of [0,1]){
   const n={moveSpeed,crouch,sprintBlend:moveSpeed>=5?1:0};
   for(let i=0;i<40;i++){
    const q=R.pose({...n,walk:TAU*i/40},1);
    for(const k of ['L','R']){
     const f=q.feet[k];
     assert.ok(f.reachError<.002,JSON.stringify({n,i,k,reach:f.reachError}));
     assert.ok(dist(f.ankle,[f.x,f.y,f.z])<.002);
    }
   }
  }
 }
});

class Street {
 chooseLOD(n,player,distance){return distance<16?0:1;}
 add(list,...v){list.push(v);}
}
DC.Renderer=Street;
DC.MarketPedAsset=DC.MarketPedPose;
vm.runInThisContext(fs.readFileSync('src/market-ped-renderer.js','utf8'));
function street(){
 const r=Object.create(DC.Renderer.prototype),size=R.paletteStride;
 Object.assign(r,{dynamic:[],castStats:{actors:0,lod:[0,0,0],triangles:0},
  posePixels:new Float32Array(size*2),currentSim:{},camera:{eye:[0,2,4]},
  marketPedLoaded:true,marketPedMotion:new WeakMap(),meshes:{marketPed0:{count:15},marketPed1:{count:6}}});
 const n=Object.freeze({personId:'m:6',visualModel:'mercado-higgsfield',x:0,z:0,yaw:0,phase:0,moveSpeed:0});
 return (x,z,t=1,d=4)=>{
  r.castCursor=1;r.currentTime=t;r.camera.eye=[0,2,d];
  r.currentSim.player={x,z};r.renderPerson(n);
  return {matrices:r.posePixels.slice(size),gaze:r.dynamic.at(-2)[7][0]-1};
 };
}
test('the resident follows a nearby passerby with the chest and head, preserving both feet and authored bone lengths',()=>{
 const settled=(x,z,d=4)=>{
  const draw=street();draw(x,z,0,d);return draw(x,z,1,d);
 };
 const neutral=settled(10,10),rig=DC.MarketPedData.pose;
 const position=(q,i)=>R.transform(q.matrices.subarray(16*i,16*i+16),rig.globalBind.slice(i*3,i*3+3));
 for(const sign of [-1,1]){
  const pose=settled(2*sign,2);
  const neck=(yaw(pose,'neck')-yaw(neutral,'neck'))*sign;
  const head=(yaw(pose,'head')-yaw(neutral,'head'))*sign;
  const chest=(yaw(pose,'chest')-yaw(neutral,'chest'))*sign;
  assert.ok(head>.21&&head<.42&&neck<head&&neck>chest&&chest>.03,JSON.stringify({head,neck,chest}));
  assert.ok(pose.gaze*sign>0&&pose.gaze*sign<DC.MarketPedEyes.gaze.maxShift);
  for(const id of [0,8,9,10,14,15,16])assert.deepEqual(pose.matrices.slice(id*16,id*16+16),neutral.matrices.slice(id*16,id*16+16));
  for(const [i,p] of rig.parents.entries()){
   if(p<0)continue;
   assert.ok(Math.abs(dist(position(pose,i),position(pose,p))-dist(position(neutral,i),position(neutral,p)))<1e-5);
  }
  assert.deepEqual(pose,settled(2*sign,2,24));
 }
 assert.deepEqual(neutral,settled(1,-2));
});
test('head follows eyes gradually and freezes at a paused timestamp',()=>{
 const draw=street();
 draw(10,10);
 const initial=draw(2,2,1.02),rest=street()(10,10,1.02);
 const excursion=yaw(initial,'head')-yaw(rest,'head');
 assert.ok(excursion>.01&&excursion<.08,'first response '+excursion);
 assert.deepEqual(draw(2,2,1.02),initial);
 const steady=draw(2,2,2);
 assert.ok(yaw(steady,'head')-yaw(street()(10,10,2),'head')>.21);
 assert.ok(Math.abs(yaw(draw(1,-2,4),'head')-yaw(street()(10,10,4),'head'))<.001);
});
test('an unavailable player position leaves the resident in its authored pose',()=>{
 const sample=street();
 const neutral=street()(0,20);
 assert.deepEqual(sample(NaN,2),neutral);
 assert.deepEqual(sample(0,20,2),street()(0,20,2));
});

test('inspection holds the fitted collar in its authored frame through breathing and directed looks',()=>{
 const tracker=new DC.MotionTracker();
 for(const time of [.2,1.25,3.46])for(const neckDrop of [-.02,0,.018])for(const lookYaw of [-.62,0,.62]){
  const actor={moveSpeed:0,walk:0,neckDrop,lookYaw,lookPitch:.14,lookRoll:.03*Math.sign(lookYaw)};
  const studio=tracker.update('player',actor,time,true);
  const expected=R.pose({...studio,handTargets:{}},time);
  const displayed=R.pose(studio,time);
  for(const key of ['pelvis','chest','clavicleL','clavicleR','neck','head'])
   assert.deepEqual(bone(displayed,key),bone(expected,key),key+' drifts away from the fitted pose');
  const street=tracker.update('player',actor,time,false);
  assert.notDeepEqual(bone(R.pose(street,time),'pelvis'),bone(displayed,'pelvis'));
 }
 // Full strides remain available for checking the fit in the creator.
 for(const actor of [walk,run])for(const phase of [.5,1.5,3.14,5]){
  const preview=R.pose({...actor,walk:phase,motion:{inPlace:true}},1);
  const running=R.pose({...actor,walk:phase},1);
  assert.deepEqual(bone(preview,'pelvis'),bone(running,'pelvis'));
 }
});

test('the eyes acquire a new visitor before the resident turns, including on a clock reset',()=>{
 for(const distance of [4,24]){
  const left=street(),right=street();
  for(const time of [8,8,1]){
   const a=left(-2,2,time,distance),b=right(2,2,time,distance);
   assert.ok(a.gaze<0&&b.gaze>0);
   assert.ok(a.matrices.every((x,i)=>x===b.matrices[i]),'first fixation moved the entire skull');
  }
  const a=left(-2,2,1.08,distance),b=right(2,2,1.08,distance);
  assert.ok(yaw(b,'head')-yaw(a,'head')>.12);
  assert.deepEqual(left(-2,2,1.08,distance),a);
 }
});
