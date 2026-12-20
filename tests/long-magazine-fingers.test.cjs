'use strict';
const test=require('node:test'),assert=require('node:assert/strict');
const {D,R,scene}=require('./helpers/sidearm_sight.cjs');
const {shapeSDF,shapes}=require('./helpers/finger_surfaces.cjs');

D.Renderer=class {};
require('node:vm').runInThisContext(require('node:fs').readFileSync(require.resolve('../src/realism-renderer.js'),'utf8'));
const hand=new Map();
for(const part of [D.PlayerHands.skin,D.PlayerHands.nails]){
 const data=D.Realism.decode(part);
 for(let i=0;i<data.length;i+=16){
  if(data[i]>0)continue;
  const p=data.subarray(i,i+3),j=data.subarray(i+8,i+12),w=data.subarray(i+12,i+16);
  const bone=R.bones[j[w.indexOf(Math.max(...w))]][0];
  hand.set([...p,...j,...w].join(','),{p,j,w,digit:bone.match(/^([a-z]+)2L$/)?.[1]});
 }
}
const families=['smg','rifle','sniper','gauss','emp'];
function start(id){
 const s=scene(id);
 D.WeaponHandling.beginEquip(s).ready=1;
 s.equipment.ammo[id].loaded--;
 assert.ok(s.reloadWeapon());
 return s;
}

// A proximal knuckle can be close even when the distal pad floats.
// Evaluate each pad in the moving box's frame with the visible skin weights.
function pads(s,envelope){
 const m=D.WeaponHandling.present(s),actor=D.WeaponHandling.actor(s.player,m,s.equipment);
 const q=R.pose(actor,s.time),dq=D.DualQuaternion.pack(q.matrices);
 const point=p=>m.partPoint('magazine',p),origin=point([0,0,0]);
 const axes=[[1,0,0],[0,1,0],[0,0,1]].map(axis=>point(axis).map((x,i)=>x-origin[i]));
 const gaps=Object.fromEntries(R.fingers.L.map(f=>[f.name,Infinity]));
 const box=envelope||(m.displayItem==='pistol'?shapes.pistolMagazine:shapes.magazine);
 let min=Infinity;
 for(const {p,j,w,digit} of hand.values()){
  const v=D.DualQuaternion.transform(dq,p,j,w);
  v[1]+=q.rootY;
  const delta=v.map((x,i)=>x-origin[i]);
  const d=shapeSDF(axes.map(axis=>D.dot(axis,delta)),box);
  min=Math.min(min,d);
  if(digit)gaps[digit]=Math.min(gaps[digit],d);
 }
 return {min,gaps};
}

test('all five left pads follow each long detachable magazine with the actor upright and crouching',()=>{
 for(const id of families){
  const s=start(id),duration=s.equipment.reloading;
  for(const [phase,crouch,pitch] of [[.32,0,-.3],[.52,1,0],[.72,1,.3]]){
   s.equipment.reloading=duration*(1-phase);
   s.player.crouch=crouch;
   s.equipment.pitch=pitch;
   const {min,gaps}=pads(s);
   assert.ok(min>=0&&Object.keys(gaps).length===5&&Object.values(gaps).every(d=>d>=0&&d<.0015),
    JSON.stringify({id,phase,min,gaps}));
  }
 }
});

test('the supporting hand passes around the magazine on approach and after reseating',()=>{
 for(const id of ['smg','gauss']){
  const s=start(id),duration=s.equipment.reloading;
  for(const phase of [.08,.11,.14,.17,.2,.24,.84,.88,.91,.94,.97]){
   s.equipment.reloading=duration*(1-phase);
   const {min,gaps}=pads(s);
   assert.ok(min>=0,JSON.stringify({id,phase,min,gaps}));
  }
 }
});

test('cancelling with an extracted piece keeps the supporting hand on it until it seats',()=>{
 for(const [from,to] of [['smg','rifle'],['rifle','pistol'],['sniper','smg']]){
  const s=start(from);
  s.equipment.reloading*=.48;
  const ammo=JSON.stringify(s.equipment.ammo);
  assert.ok(s.equipWeapon(to));
  let attached=0;
  for(let i=0;i<60;i++){
   const m=D.WeaponHandling.present(s);
   if(!m.handoff)break;
   const {min,gaps}=pads(s);
   assert.ok(min>=0,JSON.stringify({from,to,i,min}));
   if(m.displayItem===from&&Math.hypot(...m.magazine.offset)>0){
    assert.ok(Object.values(gaps).every(d=>d>=0&&d<.0015),JSON.stringify({from,to,i,min,gaps}));
    attached++;
   }
   s.time+=1/60;s.equipmentStep(1/60,{});
  }
  assert.ok(attached>10);
  assert.equal(JSON.stringify(s.equipment.ammo),ammo);
 }
});

test('heavy reload keeps the magazine and palms forward of the waist while the piece is held',()=>{
 for(const id of ['gauss','emp']){
  const s=start(id),duration=s.equipment.reloading;
  Object.assign(s.player,{x:4,z:36,yaw:.63});
  const forward=p=>(p[0]-4)*Math.sin(.63)+(p[2]-36)*Math.cos(.63);
  for(const crouch of [0,1])for(const aimWeight of [0,1])for(const pitch of [-.3,0,.3]){
   s.player.crouch=crouch;
   for(const phase of [.24,.38,.52,.72,.84]){
    Object.assign(s.equipment,{aimWeight,pitch,reloading:duration*(1-phase)});
    const m=D.WeaponHandling.present(s),n=D.WeaponHandling.actor(s.player,m,s.equipment),q=R.pose(n,s.time);
    const points=[m.partPoint('magazine',m.magazine.pivot)];
    for(const k of ['L','R']){
     const {x,y,z}=R.palmPoint(q,n,k);
     points.push([x,y,z]);
    }
    const depths=points.map(forward);
    assert.ok(depths.every(d=>d>.245),JSON.stringify({id,phase,aimWeight,pitch,crouch,depths}));
   }
  }
 }
});

test('the hand still owns a seated magazine at capture and on rapid reselection',()=>{
 for(const phase of [.24,.26,.81,.84,.52]){
  const s=start('smg');
  s.equipment.reloading*=1-phase;
  assert.ok(s.equipWeapon('rifle'));
  const tick=()=>{s.time+=1/60;s.equipmentStep(1/60,{});};
  if(phase===.52){
   for(let i=0;i<17;i++)tick();
   assert.ok(s.equipWeapon('sniper'));
  }
  for(let i=0;i<=17;i++){
   const m=D.WeaponHandling.present(s);
   assert.equal(m.displayItem,'smg');
   assert.ok(m.magazine.attachedToHand,JSON.stringify({phase,i}));
   if(i===16)assert.ok(pads(s).min>=0);
   tick();
  }
 }
});

test('the left little finger clears the receiver when leaving and recovering the front support',()=>{
 // The receiver and magazine frames coincide before extraction and after seating.
 for(const id of ['smg','rifle','sniper','emp']){
  const s=start(id),duration=s.equipment.reloading;
  s.equipment.aimWeight=0;
  const receiver={kind:'box',p:[0,0,.08],s:[id==='emp'?.15:.10,.115,.31]};
  for(const phase of [.06,.08,.97]){
   s.equipment.reloading=duration*(1-phase);
   const {gaps}=pads(s,receiver);
   assert.ok(gaps.little>=0,JSON.stringify({id,phase,gaps}));
  }
 }
});
