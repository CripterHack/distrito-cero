'use strict';
const test=require('node:test'),assert=require('node:assert/strict');
const {D,R,scene}=require('./helpers/sidearm_sight.cjs');
const pistol=D.Equipment.get('pistol');
const xyz=p=>[p.x,p.y,p.z];
const distance=(a,b)=>Math.hypot(...a.map((v,i)=>v-b[i]));
function setup(){
 const s=scene('pistol');
 D.WeaponHandling.beginEquip(s).ready=1;
 return s;
}
function sample(s,phase){
 const e=s.equipment;
 e.reloading=(1-phase)*pistol.reload;
 e.reloadId=e.reloading?'pistol':null;
 const m=D.WeaponHandling.present(s);
 const n=D.WeaponHandling.actor(s.player,m,e),q=R.pose(n,s.time);
 const palms=['L','R'].map(k=>xyz(R.palmPoint(q,n,k)));
 return {m,palms,clip:m.partPoint('magazine',m.magazine.pivot)};
}
function forward(player,p){
 return (p[0]-player.x)*Math.sin(player.yaw)+(p[2]-player.z)*Math.cos(player.yaw);
}

test('pistol reload keeps both palms and the detached piece forward of the waist',()=>{
 const s=setup();
 Object.assign(s.player,{x:4,z:36,yaw:.63});
 // Fast landmarks in the actor frame. The surface test measures the actual garments.
 for(const crouch of [0,1])for(const aimWeight of [.2,0,1])for(const pitch of [0,-.3,.3]){
  Object.assign(s.equipment,{aimWeight,pitch});s.player.crouch=crouch;
  for(const phase of [.52,0,.08,.16,.26,.38,.66,.78,.88,.96,1]){
   const {m,palms,clip}=sample(s,phase),label=JSON.stringify({aimWeight,crouch,pitch,phase});
   for(const [i,k] of ['L','R'].entries()){
    const z=forward(s.player,palms[i]);
    assert.ok(z>.245,label+' palm '+k+' at '+z);
    assert.ok(distance(palms[i],xyz(m.palmContacts[k]))<.012,label+' unreachable '+k);
   }
   if(m.magazine.attachedToHand){
    assert.ok(forward(s.player,clip)>.245,label+' magazine');
    assert.ok(distance(palms[0],m.partPoint('magazine',m.magazine.surface))<.012,label+' detached hand');
   }
  }
 }
});
test('pistol extraction and seating stay continuous at 60 Hz and return to the same pose',()=>{
 const s=setup();
 for(const [aim,pitch] of [[0,0],[.2,0],[1,0],[1,.3],[1,.75],[1,-.75]]){
  Object.assign(s.equipment,{aimWeight:aim,pitch});
  const idle=sample(s,1);
  let prev=idle;
  for(let frame=0;frame<=75;frame++){
   const next=sample(s,frame/75);
   for(const [i,p] of [...next.palms,next.clip].entries()){
    const delta=distance(p,[...prev.palms,prev.clip][i]);
    assert.ok(delta<.030,'aim '+aim+' pitch '+pitch+' frame '+frame+' point '+i+' step '+delta);
   }
   prev=next;
  }
  assert.deepEqual(prev.palms,idle.palms);
  assert.deepEqual(prev.clip,idle.clip);
 }
});
test('the pre-existing gameplay trace does not move with the visual pistol pose',()=>{
 // v0.20.47 reference at the same simulation time. No recoil before the first shot.
 const s=setup();s.equipment.aimWeight=0;
 const before=s.equipment.ammo.pistol.loaded;
 assert.equal(s.fireWeapon(pistol),true);
 const trace=s.weaponEffects.find(x=>x.kind==='trace');
 assert.ok(distance(trace.from,[.045,1.2009523021152888,.5174006981089101])<1e-7);
 assert.equal(s.equipment.ammo.pistol.loaded,before-1);
});
test('reloading immediately after selection follows the moving player and transfers ammo once',()=>{
 const s=setup(),e=s.equipment;
 e.handling.ready=0;e.ammo.pistol.loaded-=3;
 const {loaded,reserve}=e.ammo.pistol,dt=1/60;
 assert.equal(s.reloadWeapon(),true);
 const tracker=new D.MotionTracker(4);
 for(let i=0;i<85;i++){
  Object.assign(s.player,{yaw:.8+i*.004,x:4+i*.01,z:36+i*.016,walk:i*.12,moveSpeed:1.3,crouch:i/85});
  s.time+=dt;s.equipmentStep(dt,{aim:i>22&&i<50});
  const a=tracker.update('player',s.player,s.time,false);
  const m=D.WeaponHandling.present(s,a);
  const actor=tracker.update('player',D.WeaponHandling.actor(a,m,e),s.time,false);
  const q=R.pose(actor,s.time);
  for(const k of ['L','R']){
   const palm=xyz(R.palmPoint(q,actor,k));
   assert.ok(forward(s.player,palm)>.245,'palm '+k+' frame '+i);
   assert.ok(distance(palm,xyz(m.palmContacts[k]))<.012);
  }
  if(i<74)assert.equal(e.ammo.pistol.loaded,loaded);
  if(i>75)assert.equal(e.ammo.pistol.loaded,loaded+3);
 }
 assert.equal(e.ammo.pistol.reserve,reserve-3);
 assert.equal(e.reloading,0);
 assert.equal(e.reloadId,null);
});
