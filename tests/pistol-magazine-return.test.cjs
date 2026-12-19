'use strict';
const test=require('node:test');
const assert=require('node:assert/strict');
const {D,R,scene}=require('./helpers/sidearm_sight.cjs');
const distance=(a,b)=>Math.hypot(...a.map((v,i)=>v-b[i]));

function read(s){
 const m=D.WeaponHandling.present(s);
 const actor=D.WeaponHandling.actor(s.player,m,s.equipment);
 const q=R.pose(actor,s.time);
 const palms=['L','R'].map(k=>{
  const p=R.palmPoint(q,actor,k);
  return [p.x,p.y,p.z];
 });
 return {m,palms,matrices:q.matrices,part:m.partPoint('magazine',m.magazine.pivot)};
}

function check(to,phase,reverseAt,crouch,aimWeight,pitch){
 const s=scene('pistol'),e=s.equipment;
 s.player.crouch=crouch;
 Object.assign(e,{aimWeight,pitch});
 D.WeaponHandling.beginEquip(s).ready=1;
 e.ammo.pistol.loaded-=3;
 assert.equal(s.reloadWeapon(),true);
 e.reloading*=1-phase;
 const ammo=JSON.stringify(e.ammo);
 const initial=read(s);
 assert.equal(initial.m.magazine.attachedToHand,true);
 const select=(item,shown)=>{
  assert.equal(s.equipWeapon(item),true);
  const first=read(s);
  assert.equal(first.m.displayItem,shown.m.displayItem);
  assert.ok(distance(first.part,shown.part)<1e-5,'piece moved on selection');
  assert.ok(first.matrices.every((v,i)=>Math.abs(v-shown.matrices[i])<1e-5),'pose moved on selection');
  return first;
 };
 let previous=select(to,initial);
 assert.equal(e.reloading,0);
 assert.equal(e.reloadId,null);
 let samples=0;
 for(let i=0;i<=(reverseAt??0)+56;i++){
  if(i===reverseAt)previous=select('pistol',previous);
  s.time+=1/60;
  s.equipmentStep(1/60,{});
  const current=read(s),{m}=current;
  const label=to+' phase '+phase+' frame '+i+' reverse '+reverseAt;
  for(const [j,p] of current.palms.entries())assert.ok(distance(p,previous.palms[j])<.030,label+' palm '+j);
  if(m.displayItem===previous.m.displayItem)assert.ok(distance(current.part,previous.part)<.030,label+' piece');
  else assert.ok(Math.hypot(...previous.m.magazine.offset)<.001,label+' switch before seating');
  if(m.displayItem==='pistol'&&Math.hypot(...m.magazine.offset)>.00001){
   const socket=m.partPoint('magazine',m.magazine.surface);
   const gap=distance(current.palms[0],socket);
   assert.ok(gap<.012,label+' unsupported magazine, gap '+gap);
   assert.equal(m.magazine.attachedToHand,true);
   assert.equal(m.handoff.freeHand,null);
   assert.deepEqual(m.grips.L.fingers,initial.m.grips.L.fingers);
   samples++;
  }
  assert.equal(JSON.stringify(e.ammo),ammo);
  previous=current;
 }
 assert.ok(samples>0);
 assert.equal(previous.m.handoff,null);
 assert.equal(previous.m.displayItem,reverseAt===null?to:'pistol');
 assert.equal(previous.m.magazine.attachedToHand,false);
}

test('the left hand returns a cancelled pistol magazine before changing props',()=>{
 for(const id of ['rifle','smg','shotgun','revolver'])check(id,.52,null,0,.2,0);
});
test('reselecting the pistol mid-return preserves the visible grip and ammo',()=>{
 for(const id of ['rifle','revolver'])for(const [frame,phase] of [[0,.36],[9,.52],[16,.72],[24,.52]]){
  check(id,phase,frame,1,1,-.3);
 }
});
test('a high reversal keeps the returning pistol magazine within left-arm reach',()=>{
 check('rifle',.35,17,0,1,.75);
});
