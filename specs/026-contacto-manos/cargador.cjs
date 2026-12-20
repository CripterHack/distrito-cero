'use strict';
// Run from the checkout under test. The sampled vertices use the game's skin
// weights. The bounds come from the visible mesh, not the contact solver.
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const {D,R,scene}=require(process.cwd()+'/tests/helpers/sidearm_sight.cjs');
const {shapeSDF,shapes}=require(process.cwd()+'/tests/helpers/finger_surfaces.cjs');
const {segmentDistance,report}=require(process.cwd()+'/tests/helpers/hand_support.cjs');
D.Renderer=class {};
vm.runInThisContext(fs.readFileSync('src/realism-renderer.js','utf8'));
const sub=(a,b)=>a.map((n,i)=>n-b[i]),mm=d=>Number((1000*d).toFixed(4));
const mesh=D.EquipmentGeometry.build('pistol').find(p=>p.role==='magazine').data;
const bounds=[0,1,2].map(i=>{
 const values=new Set();
 for(let j=i;j<mesh.length;j+=8)values.add(mesh[j]);
 assert.equal(values.size,2);
 return [Math.min(...values),Math.max(...values)];
});
const box={kind:'box',p:bounds.map(([a,b])=>(a+b)/2),s:bounds.map(([a,b])=>b-a)};
const digits=R.fingers.L.map(f=>f.name),points=new Map();
for(const part of [D.PlayerHands.skin,D.PlayerHands.nails]){
 const data=D.Realism.decode(part);
 for(let i=0;i<data.length;i+=16){
  const p=data.subarray(i,i+3),j=data.subarray(i+8,i+12),w=data.subarray(i+12,i+16);
  if(p[0]>0)continue;
  const bone=R.bones[j[w.indexOf(Math.max(...w))]][0];
  points.set([...p,...j,...w].join(','),{p,j,w,bone});
 }
}
const s=scene('pistol');
function start(){
 s.time=1.25;s.equipment=D.Equipment.initial();
 assert.ok(s.equipWeapon('pistol'));
 s.equipment.handling.ready=1;s.equipment.aimWeight=.2;
 s.equipment.ammo.pistol.loaded-=3;
 assert.ok(s.reloadWeapon());
}
function tick(){s.time+=1/60;s.equipmentStep(1/60,{});}
function sample(){
 const m=D.WeaponHandling.present(s),actor=D.WeaponHandling.actor(s.player,m,s.equipment),q=R.pose(actor,s.time);
 const dq=D.DualQuaternion.pack(q.matrices);
 const vtx=({p,j,w})=>D.DualQuaternion.transform(dq,p,j,w);
 const out={};
 if(m.displayItem==='pistol'){
  const point=p=>m.partPoint('magazine',p),origin=point([0,0,0]);
  const axes=[[1,0,0],[0,1,0],[0,0,1]].map(axis=>sub(point(axis),origin));
  const minima={};let min=Infinity,inside=0;
  for(const v of points.values()){
   const p=vtx(v);
   // scene() keeps the root at x=z=yaw=0 throughout the sweep.
   p[1]+=q.rootY;
   const delta=sub(p,origin),d=shapeSDF(axes.map(axis=>D.dot(delta,axis)),box);
   min=Math.min(min,d);if(d<0)inside++;
   minima[v.bone]=Math.min(minima[v.bone]??Infinity,d);
  }
  out.offset=mm(Math.hypot(...m.magazine.offset));
  out.closest=mm(min);out.inside=inside;
  out.pads=Object.fromEntries(digits.map(k=>[k,mm(minima[k+'2L'])]));
 }
 return {m,q,vtx,out};
}
function reload(){
 start();
 let ticks=0,held=0,penetrations=0,worst=0,largest=0;
 while(ticks<160){
  const {out}=sample();
  if(out.inside)penetrations++;
  worst=Math.min(worst,out.closest);
  if(out.offset>0){held++;largest=Math.max(largest,...Object.values(out.pads));}
  if(!s.equipment.reloading)break;
  tick();ticks++;
 }
 assert.equal(s.equipment.reloading,0);assert.ok(held>0);
 return {frames:ticks+1,held,penetrations,worst,largest};
}
function cancel(id){
 start();s.equipment.reloading*=.48;
 const ammo=JSON.stringify(s.equipment.ammo);
 assert.ok(s.equipWeapon(id));
 const ring=R.fingers.R.find(f=>f.name==='ring'),offset=16*R.ids.ring2R;
 let axis=Infinity,nearestTick=0,step17,held=0,largest=0,release=null;
 const incoming=id==='revolver'?null:{frames:0,inside:0,closest:Infinity,nearestTick:null};
 for(let i=0;i<=54;i++){
  if(i)tick();
  const {m,q,vtx,out}=sample();
  if(incoming&&m.displayItem===id){
   // Same rigid box on all three props, fixed to the body on the shotgun.
   const axes=[[1,0,0],[0,1,0],[0,0,1]].map(axis=>m.direction(axis));
   let gap=Infinity;
   for(const v of points.values()){
    const p=vtx(v);p[1]+=q.rootY;
    const delta=sub(p,m.origin);
    gap=Math.min(gap,shapeSDF(axes.map(axis=>D.dot(delta,axis)),shapes.magazine));
   }
   incoming.frames++;
   if(gap<0)incoming.inside++;
   if(mm(gap)<incoming.closest){incoming.closest=mm(gap);incoming.nearestTick=i;}
  }
  if(out.offset>0){held++;largest=Math.max(largest,...Object.values(out.pads));}
  if(i===17)step17=out;
  if(i>=19&&out.offset===0&&(!release||out.closest<release.closest)){
   release={tick:i,closest:out.closest,thumb:out.pads.thumb};
  }
  if(i<31||i>39)continue;
  const mat=q.matrices.subarray(offset,offset+16);
  const a=R.transform(mat,ring.joints[2]),b=R.transform(mat,ring.tip);
  for(const v of points.values())if(v.bone==='handL'){
   const d=segmentDistance(vtx(v),a,b);
   if(d<axis){axis=d;nearestTick=i;}
  }
 }
 assert.equal(JSON.stringify(s.equipment.ammo),ammo);
 return {id,held,largest,step17,release,incoming,nearestTick,palmToRingAxis:mm(axis)};
}
const cases=[0,.272,.52,.97,1].map(phase=>{
 start();s.equipment.reloading*=1-phase;
 const {m,q,out}=sample();
 const {Lindex,Rmiddle}=report(s,{mount:m,pose:q}).values;
 return {phase,...out,indexMiddleCapsules:mm(Math.min(Lindex.min,Rmiddle.min))};
});
console.log(JSON.stringify({points:points.size,cases,reload:reload(),
 changes:['rifle','smg','shotgun','revolver'].map(cancel)},null,2));
