'use strict';
const test=require('node:test'),assert=require('node:assert/strict');
const {D,R,scene}=require('./helpers/sidearm_sight.cjs');
const {samples,shapeSDF,shapes,stats}=require('./helpers/finger_surfaces.cjs');

D.Renderer=class {};
require('node:vm').runInThisContext(require('node:fs').readFileSync(require.resolve('../src/realism-renderer.js'),'utf8'));

function handPoints(palmOnly){
 const points=new Map();
 for(const part of palmOnly?[D.PlayerHands.skin]:[D.PlayerHands.skin,D.PlayerHands.nails]){
  const data=D.Realism.decode(part);
  for(let i=0;i<data.length;i+=16){
   if(data[i]>0)continue;
   const p=data.subarray(i,i+3),j=data.subarray(i+8,i+12),w=data.subarray(i+12,i+16);
   if(palmOnly&&j[w.indexOf(Math.max(...w))]!==R.ids.handL)continue;
   points.set([...p,...j,...w].join(','),{p,j,w});
  }
 }
 return points;
}

function setup(progress=0){
 const s=scene('pistol');
 D.WeaponHandling.beginEquip(s).ready=1;
 s.equipment.ammo.pistol.loaded-=3;
 if(progress){
  assert.ok(s.reloadWeapon());
  s.equipment.reloading*=1-progress;
 }
 return s;
}

// Audit the distal skin independently of the proximal knuckle. A minimum over
// the whole digit can hide the end of a finger hovering above the front face.
function pads(s){
 const m=D.WeaponHandling.present(s),actor=D.WeaponHandling.actor(s.player,m,s.equipment);
 const q=R.pose(actor,s.time),dq=D.DualQuaternion.pack(q.matrices);
 const point=p=>m.partPoint('magazine',p),origin=point([0,0,0]);
 const axes=[[1,0,0],[0,1,0],[0,0,1]].map(axis=>point(axis).map((x,i)=>x-origin[i]));
 const gaps={};
 for(const {name,bones} of R.fingers.L){
  const tip=R.ids[bones[2]];
  let min=Infinity;
  for(const {p,j,w} of samples['L'+name]){
   if(j[w.indexOf(Math.max(...w))]!==tip)continue;
   const v=D.DualQuaternion.transform(dq,p,j,w);
   v[1]+=q.rootY;
   const delta=v.map((x,i)=>x-origin[i]);
   min=Math.min(min,shapeSDF(axes.map(axis=>D.dot(axis,delta)),shapes.pistolMagazine));
  }
  gaps[name]=min;
 }
 return gaps;
}

test('the supporting little finger clears the seated pistol magazine through a full reload',()=>{
 const s=setup();
 const check=()=>{
  const {min}=stats(s,'L','little','pistolMagazine');
  assert.ok(min>=0,'little finger penetrates the magazine by '+(-1000*min)+' mm');
 };
 check();
 assert.ok(s.reloadWeapon());
 for(let i=0;i<160&&s.equipment.reloading;i++){
  s.time+=1/60;s.equipmentStep(1/60,{aim:true});check();
 }
 assert.equal(s.equipment.reloading,0);
});

test('all five left distal pads follow the extracted pistol magazine, including return on selection',()=>{
 for(const [phase,crouch,pitch] of [[.272,0,0],[.32,0,0],[.52,1,-.3],[.72,1,.3]]){
  const s=setup(phase);s.player.crouch=crouch;s.equipment.pitch=pitch;
  const check=()=>{
   const gaps=pads(s);
   assert.ok(Object.values(gaps).every(d=>d>=0&&d<.0015),JSON.stringify({phase,gaps}));
  };
  check();
  assert.ok(s.equipWeapon('rifle'));
  for(let frame=1;frame<=17;frame++){
   s.time+=1/60;s.equipmentStep(1/60,{});
   if(frame%4===0||frame===17)check();
  }
 }
});

test('the left index stays clear as it settles around the right hand after reload',()=>{
 const {report}=require('./helpers/hand_support.cjs');
 const s=setup(.94);
 for(let percent=94;percent<=99;percent+=.5){
  s.equipment.reloading=(1-percent/100)*D.Equipment.get('pistol').reload;
  const {Lindex,Rmiddle}=report(s).values;
  assert.ok(Math.min(Lindex.min,Rmiddle.min)>-.002,JSON.stringify({percent,Lindex,Rmiddle}));
 }
});

test('the released palm travels outside the right ring finger on a change to a long arm',()=>{
 const {segmentDistance}=require('./helpers/hand_support.cjs');
 const palm=handPoints(true);
 assert.ok(palm.size>0);
 const ring=R.fingers.R.find(f=>f.name==='ring'),offset=R.ids.ring2R*16;
 for(const id of ['rifle','smg','shotgun']){
  const s=setup(.52);s.equipment.aimWeight=.2;
  assert.ok(s.equipWeapon(id));
  for(let tick=1;tick<=39;tick++){
   s.time+=1/60;s.equipmentStep(1/60,{});
   if(tick<31)continue;
   const m=D.WeaponHandling.present(s),q=R.pose(D.WeaponHandling.actor(s.player,m,s.equipment),s.time);
   const dq=D.DualQuaternion.pack(q.matrices),tip=q.matrices.subarray(offset,offset+16);
   const a=R.transform(tip,ring.joints[2]),b=R.transform(tip,ring.tip);
   let distance=Infinity;
   for(const {p,j,w} of palm.values()){
    distance=Math.min(distance,segmentDistance(D.DualQuaternion.transform(dq,p,j,w),a,b));
   }
   assert.ok(distance>ring.radius,JSON.stringify({id,tick,distance}));
  }
 }
});

test('the left thumb leaves the seated magazine before the pistol disappears during a cancelled reload',()=>{
 const penetrations={};
 for(const id of ['revolver','smg','rifle','shotgun']){
  const s=setup(.52);
  let checked=0,destination,lastGap;
  s.equipment.aimWeight=.2;
  assert.ok(s.equipWeapon(id));
  // Sample through the last visible pistol frame, even if the handoff
  // lands one tick beyond the nominal midpoint due to rounding.
  for(let i=0;i<120;i++){
   const mount=D.WeaponHandling.present(s);
   if(mount.displayItem!=='pistol'){destination=mount.displayItem;break;}
   if(i>=76){
    checked++;
    const pose=R.pose(D.WeaponHandling.actor(s.player,mount,s.equipment),s.time);
    const {min}=stats(s,'L','thumb','pistolMagazine',{pose,mount});
    lastGap=min;
    if(min<0)penetrations[id]=Math.min(penetrations[id]||0,min);
   }
   s.time+=1/240;s.equipmentStep(1/240,{});
  }
  assert.equal(destination,id);
  assert.ok(checked>=32,id);
  assert.ok(lastGap>0,id);
 }
 assert.deepEqual(penetrations,{});
});

test('the whole left hand clears the incoming long arm before taking the foregrip',()=>{
 const points=handPoints(false);
 assert.ok(points.size>4000);
 for(const id of ['rifle','smg','shotgun']){
  const s=setup(.52);s.equipment.aimWeight=.2;
  assert.ok(s.equipWeapon(id));
  let checked=0;
  for(let tick=1;tick<=54;tick++){
   s.time+=1/60;s.equipmentStep(1/60,{});
   const m=D.WeaponHandling.present(s);
   if(m.displayItem!==id)continue;
   const q=R.pose(D.WeaponHandling.actor(s.player,m,s.equipment),s.time);
   const dq=D.DualQuaternion.pack(q.matrices);
   // In the shotgun the same box is fixed to the body of the prop.
   const axes=[[1,0,0],[0,1,0],[0,0,1]].map(axis=>m.direction(axis));
   let gap=Infinity;
   for(const {p,j,w} of points.values()){
    const v=D.DualQuaternion.transform(dq,p,j,w);
    v[1]+=q.rootY;
    const delta=v.map((val,i)=>val-m.origin[i]);
    gap=Math.min(gap,shapeSDF(axes.map(axis=>D.dot(axis,delta)),shapes.magazine));
   }
   assert.ok(gap>=0,JSON.stringify({id,tick,gap}));
   checked++;
  }
  assert.ok(checked>=27,id);
 }
});
