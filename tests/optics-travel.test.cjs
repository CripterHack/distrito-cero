'use strict';
const test=require('node:test'),assert=require('node:assert/strict');
const {D,scene,read,compare,cycle}=require('./helpers/optics-motion.cjs');

test('both eyepieces line up with the fitted pupils under pitch, translation and neck adjustment',()=>{
 const s=scene('binoculars');
 D.WeaponHandling.beginEquip(s).ready=1;
 for(const neckLength of [-1,0,1])for(const crouch of [0,1])for(const pitch of [-.75,-.3,0,.3,.75]){
  s.appearance.neckLength=neckLength;
  Object.assign(s.player,{crouch,x:9,z:27,yaw:crouch?1.32:-.7});
  Object.assign(s.equipment,{aimWeight:1,pitch});
  for(const {miss,depth,bend} of read(s)){
   const detail=JSON.stringify({neckLength,crouch,pitch,miss,depth,bend});
   assert.ok(miss<5,detail);
   assert.ok(depth>10&&depth<60,detail);
   assert.ok(bend<80,detail);
  }
 }
});

test('the whole hand turns gradually, including the first visible step after releasing the optics',()=>{
 const s=scene('binoculars');
 for(const crouch of [0,1])for(const pitch of [-.75,0,.75]){
  const row=cycle(s,crouch,pitch),detail=JSON.stringify(row);
  assert.ok(row.last.raised>.99&&row.last.lowered<.01,detail);
  assert.ok(row.peak.turn.value<10&&row.peak.swing.value<10,detail);
  assert.ok(row.peak.elbow.value<45,detail);
  assert.ok(row.peak.bend.value<80,detail);
  assert.ok(row.last.miss<5,detail);
 }
});

test('raising straight from the selector does not double the acceleration of the elbows',()=>{
 const s=scene('unarmed');
 for(const crouch of [0,1])for(const pitch of [-.75,0,.75]){
  s.player.crouch=crouch;
  s.equipment=D.Equipment.initial();
  s.equipment.pitch=pitch;
  assert.ok(s.equipWeapon('binoculars'));
  const before=D.Equipment.snapshot(s.equipment);
  let prev=read(s);
  for(let i=1;i<=32;i++){
   s.time+=1/60;s.equipmentStep(1/60,{aim:true});
   const now=read(s);
   for(const k of [0,1]){
    const {elbow,turn}=compare(prev[k],now[k]);
    assert.ok(elbow<45&&turn<10,JSON.stringify({pitch,crouch,i,k,elbow,turn}));
   }
   prev=now;
  }
  assert.ok(s.equipment.aimWeight>.95);
  assert.deepEqual(D.Equipment.snapshot(s.equipment),before);
 }
});

test('interrupted optical motion agrees at common instants at 30, 60 and 120 Hz',()=>{
 const s=scene('binoculars');
 function sample(rate){
  const frames=[];
  s.time=1.25;
  Object.assign(s.player,{crouch:1,yaw:.83});
  Object.assign(s.equipment,{aimWeight:0,pitch:0});
  D.WeaponHandling.beginEquip(s).ready=1;
  let prev=read(s);
  for(let i=0;i<rate*2;i++){
   const t=i/rate;
   s.time+=1/rate;
   s.equipmentStep(1/rate,{aim:t<.3||(t>=.4&&t<1.3)});
   const pose=read(s);
   for(let k=0;k<2;k++){
    const turn=compare(prev[k],pose[k]).turn;
    assert.ok(turn<10*60/rate,JSON.stringify({rate,i,k,turn}));
   }
   if((i+1)%(rate/30)===0)frames.push(pose);
   prev=pose;
  }
  assert.ok(frames[8][0].miss<frames[11][0].miss);
  assert.ok(frames[38][0].miss<5);
  return frames;
 }
 const reference=sample(60);
 for(const rate of [30,120]){
  const other=sample(rate);
  for(const [i,row] of other.entries())for(const k of [0,1]){
   const diff=compare(reference[i][k],row[k]);
   assert.ok(diff.elbow<.01&&diff.turn<.1,JSON.stringify({rate,i,k,diff}));
  }
 }
});
