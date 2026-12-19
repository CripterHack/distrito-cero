'use strict';
const test=require('node:test'),assert=require('node:assert/strict');
const {D,R,scene}=require('./helpers/sidearm_sight.cjs');
const sub=(a,b)=>a.map((v,i)=>v-b[i]);
const dotAngle=(a,b)=>Math.acos(D.clamp(D.dot(D.normalize(a),D.normalize(b)),-1,1))*180/Math.PI;
function read(s){
 const m=D.WeaponHandling.present(s),actor=D.WeaponHandling.actor(s.player,m,s.equipment);
 const q=R.pose(actor,s.time),matrix=i=>q.matrices.subarray(i*16,i*16+16);
 return ['L','R'].map((k,i)=>{
  const point=(name,p)=>{const j=R.ids[name+k];return R.transform(matrix(j),p||R.bones[j][2]);};
  const wrist=point('hand'),elbow=point('forearm'),centre=point('hand',[i?.2637:-.2637,.827,.006]);
  const bend=dotAngle(sub(wrist,elbow),sub(centre,wrist));
  const arm=matrix(R.ids['forearm'+k]);
  // The segment axis alone cannot reveal a flipped sleeve.
  return {bend,radial:arm.subarray(0,3),axis:arm.subarray(4,7)};
 });
}
function fixture(){
 const s=scene('binoculars');
 D.WeaponHandling.beginEquip(s).ready=1;
 return s;
}
test('both wrists unfold as the binocular overlay goes away',()=>{
 const s=fixture();
 for(const crouch of [0,1]){
  s.player.crouch=crouch;
  Object.assign(s.equipment,{aimWeight:1,pitch:0});
  s.time+=1/60;s.equipmentStep(1/60,{aim:false});
  assert.ok(s.equipment.aimWeight>.90&&s.equipment.aimWeight<.91);
  for(const {bend} of read(s))assert.ok(bend<70,'first visible wrist bend '+bend);
 }
});
test('optical forearms rotate continuously through transport, observation and return',()=>{
 const s=fixture();
 let worstBend=0,worstStep=0;
 for(const crouch of [0,1])for(const pitch of [-.75,0,.75]){
  s.player.crouch=crouch;
  Object.assign(s.equipment,{aimWeight:0,pitch});
  let prev=read(s);
  for(let i=0;i<150;i++){
   s.time+=1/60;s.equipmentStep(1/60,{aim:i<75});
   const pose=read(s);
   pose.forEach(({bend,radial,axis},j)=>{
    worstBend=Math.max(worstBend,bend);
    worstStep=Math.max(worstStep,dotAngle(radial,prev[j].radial),dotAngle(axis,prev[j].axis));
   });
   prev=pose;
  }
 }
 console.log({worstBend,worstStep});
 assert.ok(worstBend<90,'backward wrist '+worstBend);
 assert.ok(worstStep<20,'forearm frame step '+worstStep);
});
test('the posed skin and nails leave both binocular objectives clear',()=>{
 // Measure in tube coordinates, independently of camera framing and zoom.
 const fs=require('node:fs'),vm=require('node:vm');
 D.Renderer=class {};
 vm.runInThisContext(fs.readFileSync(require.resolve('../src/realism-renderer.js'),'utf8'));
 const skin=[];
 for(const part of [D.PlayerHands.skin,D.PlayerHands.nails]){
  const data=D.Realism.decode(part),seen=new Set();
  for(let i=0;i<data.length;i+=16){
   const p=data.subarray(i,i+3),bones=data.subarray(i+8,i+12),weights=data.subarray(i+12,i+16);
   const key=[...p,...bones,...weights].join(',');
   if(seen.has(key))continue;
   seen.add(key);
   skin.push({p,bones,weights});
  }
 }
 assert.ok(skin.length>0);
 const s=fixture();
 Object.assign(s.player,{x:4,z:36,yaw:0,y:0});
 for(const pitch of [0,.75,-.75])for(const crouch of [0,1])for(const aimWeight of [1,.904,.75,.5,.25,0]){
  s.player.crouch=crouch;
  Object.assign(s.equipment,{aimWeight,pitch});
  const m=D.WeaponHandling.present(s),actor=D.WeaponHandling.actor(s.player,m,s.equipment);
  const q=R.pose(actor,s.time),dq=D.DualQuaternion.pack(q.matrices);
  const origin=m.point(0,0,.130),axes=[[1,0,0],[0,1,0],[0,0,1]].map(a=>sub(m.point(...a),m.point(0,0,0)));
  let nearest=Infinity;
  for(const {p,bones,weights} of skin){
   const v=D.DualQuaternion.transform(dq,p,bones,weights);
   const d=sub([v[0]+s.player.x,v[1]+q.rootY,v[2]+s.player.z],origin);
   if(D.dot(d,axes[2])>0)nearest=Math.min(nearest,Math.hypot(Math.abs(D.dot(d,axes[0]))-.064,D.dot(d,axes[1])));
  }
  assert.ok(nearest>=.043,JSON.stringify({pitch,crouch,aimWeight,nearest}));
 }
});
