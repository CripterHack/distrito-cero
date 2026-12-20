'use strict';
const test=require('node:test'),assert=require('node:assert/strict');
const {D,scene,sample}=require('./helpers/optics-contact.cjs');
function check(s){
 const hands=sample(s);
 for(const [side,h] of Object.entries(hands)){
  const where=JSON.stringify({side,aim:s.equipment.aimWeight,pitch:s.equipment.pitch,crouch:s.player.crouch,...h});
  assert.ok(h.points>4000,where);
  assert.ok(h.min>=0,where);
  assert.ok(h.front<126,where);
  for(const gap of Object.values(h.tips))assert.ok(gap>=0&&gap<2,where);
 }
}
test('all ten distal pads stay on the optical tubes without crossing their bodies or front rims',()=>{
 const s=scene('binoculars');
 D.WeaponHandling.beginEquip(s).ready=1;
 for(const crouch of [1,0])for(const pitch of [-.75,-.35,0,.375,.75]){
  Object.assign(s.player,{crouch,yaw:crouch?-1.82:.7,x:4,z:36});
  s.equipment.pitch=pitch;
  for(const aim of [.75,.904,1,.5,.25,0]){
   s.equipment.aimWeight=aim;
   check(s);
  }
 }
});
test('both hands keep fingertip contact through a native binocular raise and release',()=>{
 const s=scene('binoculars');
 D.WeaponHandling.beginEquip(s).ready=1;
 s.equipment.aimWeight=0;
 for(let i=0;i<120;i++){
  s.time+=1/60;
  s.equipment.pitch=-.75*Math.sin(Math.PI*i/120);
  s.equipmentStep(1/60,{aim:i<60});
  if(i===59)assert.ok(s.equipment.aimWeight>.99);
  if(i===119)assert.ok(s.equipment.aimWeight<.01);
  check(s);
 }
});
test('an optical grip nearer the eye preserves the wrist range including shallow downward views',()=>{
 const {R}=require('./helpers/optics-contact.cjs'),s=scene('binoculars');
 D.WeaponHandling.beginEquip(s).ready=1;
 const direction=(a,b)=>D.normalize(b.map((v,i)=>v-a[i]));
 let peak=0;
 for(const crouch of [0,1])for(let j=-15;j<=15;j++)for(const aimWeight of [1,.97,.904]){
  s.player.crouch=crouch;
  Object.assign(s.equipment,{pitch:j*.05,aimWeight});
  const m=D.WeaponHandling.present(s),q=R.pose(D.WeaponHandling.actor(s.player,m,s.equipment),s.time);
  for(const k of ['L','R']){
   const at=(name,p)=>{
    const i=R.ids[name+k];
    return R.transform(q.matrices.subarray(i*16,i*16+16),p||R.bones[i][2]);
   };
   const wrist=at('hand'),centre=at('hand',[k==='L'?-.2637:.2637,.827,.006]);
   const dot=D.dot(direction(at('forearm'),wrist),direction(wrist,centre));
   peak=Math.max(peak,Math.acos(D.clamp(dot,-1,1))*180/Math.PI);
  }
 }
 assert.ok(peak<80,'peak wrist angle '+peak);
});
