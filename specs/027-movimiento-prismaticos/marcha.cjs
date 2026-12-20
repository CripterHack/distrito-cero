/* Run from the checkout being measured. Use the same motion tracker path as
 * EquipmentRenderer.renderPerson and CastRenderer.drawCastPerson. */
'use strict';
const assert=require('node:assert/strict');
const fs=require('node:fs');
const {createHash}=require('node:crypto');
const {D,R,scene,measure}=require(process.cwd()+'/tests/helpers/optics-contact.cjs');
// The instrumentation comes from v0.20.51 in both runs.
const {readPose,compare}=require('../../tests/helpers/optics-motion.cjs');
const length=(a,b)=>Math.hypot(...a.map((v,i)=>v-b[i]));
const position=p=>[p.x,p.y,p.z];

function route({crouch,pitch,neckLength},scan=()=>true){
 const s=scene('binoculars'),tracker=new D.MotionTracker(),p=s.player,e=s.equipment;
 Object.assign(p,{x:4,z:36,crouch});
 Object.assign(e,{aimWeight:0,pitch});
 s.appearance.neckLength=neckLength;
 D.WeaponHandling.beginEquip(s).ready=1;
 // Keep gait, camera input and braking in the simulation, without traffic.
 s.peds.forEach(n=>n.hidden=true);
 s.dynamics.props=[];
 s.cars.forEach((c,i)=>Object.assign(c,{x:5000+i*6,z:5000,driver:null,parked:true,speed:0}));
 const maxima={},prior={},raised={},track=n=>tracker.update('player',n,s.time,false);
 const skin={hands:0,inside:0,tips:0,near:0,tipMinMm:Infinity,tipMaxMm:-Infinity};
 const path={distanceM:0,maxSpeed:0,finalSpeed:0,yaw:0};
 for(let tick=0;tick<=180;tick++){
  if(tick){
   const yaw=D.clamp((tick-15)/110,0,1)*Math.PI/3;
   const direction=[Math.sin(yaw)*Math.cos(pitch),Math.sin(pitch),Math.cos(yaw)*Math.cos(pitch)];
   const start=position(p);
   s.step(1/60,{aim:tick>30&&tick<=105,crouch:!!crouch,throttle:tick<=125?1:0,
    lookYaw:yaw,aimRay:{origin:[p.x,1.6,p.z],direction}});
   path.distanceM+=length(start,position(p));
  }
  const tracked=track(p),mount=D.WeaponHandling.present(s,tracked);
  const actor=track(D.WeaponHandling.actor(tracked,mount,e));
  const look=D.Appearance.actorLook(actor,true,s);
  const q=R.pose({...actor,neckDrop:D.CharacterFit.drop(look.neckLength)},s.time);
  assert.equal(q.scale,1);
  assert.equal(actor.motion.reset,tick===0);
  if(tick===105)assert.ok(e.aimWeight>.99&&actor.motion.speed>.5);
  if(tick===180)assert.ok(e.aimWeight<.01);
  path.maxSpeed=Math.max(path.maxSpeed,actor.motion.speed);
  path.finalSpeed=actor.motion.speed;
  path.yaw=p.yaw;
  if(tick&&scan(tick)){
   const axes=[[1,0,0],[0,1,0],[0,0,1]].map(v=>mount.direction(v));
   const hands=measure(q.matrices,[actor.x,q.rootY,actor.z],axes,mount.origin,actor.yaw);
   for(const k of ['L','R']){
    const h=hands[k];
    assert.ok(h.points>4000);
    skin.hands++;
    skin.inside+=Number(h.inside>0);
    for(const gap of Object.values(h.tips)){
     assert.ok(Number.isFinite(gap));
     skin.tips++;
     skin.near+=Number(gap>=0&&gap<2);
     skin.tipMinMm=Math.min(skin.tipMinMm,gap);
     skin.tipMaxMm=Math.max(skin.tipMaxMm,gap);
    }
   }
  }
  const arms=readPose(mount,actor,q);
  for(const side of ['L','R']){
   const bind=name=>R.bones[R.ids[name+side]][2];
   const at=(name,point=bind(name))=>{
    const i=16*R.ids[name+side];
    return R.transform(q.matrices.subarray(i,i+16),point);
   };
   const arm=arms[side==='L'?0:1],{elbow,miss,depth}=arm,wrist=at('hand');
   if(tick===105){
    assert.ok(Number.isFinite(miss)&&Number.isFinite(depth));
    raised[side]={missMm:miss,depthMm:depth};
   }
   if(tick){
    const armError=Math.abs(length(at('upperArm'),elbow)-length(bind('upperArm'),bind('forearm')));
    const forearmError=Math.abs(length(elbow,wrist)-length(bind('forearm'),bind('hand')));
    const delta=compare(prior[side],arm);
    const values={
     elbowStepMm:delta.elbow,wristBendDeg:delta.bend,
     handStepDeg:delta.swing,handRotationDeg:delta.turn,
     segmentErrorMm:1000*Math.max(armError,forearmError),
     palmErrorMm:1000*length(position(R.palmPoint(q,actor,side)),position(mount.palmContacts[side]))
    };
    for(const [name,value] of Object.entries(values)){
     assert.ok(Number.isFinite(value));
     if(!maxima[name]||value>maxima[name].value)maxima[name]={value,tick,side};
    }
   }
   prior[side]=arm;
  }
 }
 assert.ok(path.distanceM>2&&path.maxSpeed>1&&path.finalSpeed<.02&&path.yaw>1);
 return {crouch,pitch,neckLength,path,raised,maxima,skin};
}

const cases=[
 {crouch:0,pitch:0,neckLength:0},
 {crouch:0,pitch:-.75,neckLength:1},
 {crouch:0,pitch:.75,neckLength:1},
 {crouch:1,pitch:0,neckLength:-1},
 {crouch:1,pitch:-.75,neckLength:-1},
 {crouch:1,pitch:.75,neckLength:1}
];
if(require.main===module){
 const version=JSON.parse(fs.readFileSync('version.json')).version;
 const handlingSha256=createHash('sha256').update(fs.readFileSync('src/weapon-handling.js')).digest('hex');
 const routes=cases.map(c=>route(c));
 console.log(JSON.stringify({version,handlingSha256,routes},(_,v)=>typeof v==='number'?+v.toFixed(6):v,2));
}
module.exports={route,cases};
