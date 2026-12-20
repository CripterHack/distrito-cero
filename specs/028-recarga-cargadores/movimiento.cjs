'use strict';
// Replay the same stationary reload at native simulation rate in each tree.
const assert=require('node:assert/strict');
const {D,R,scene}=require(process.cwd()+'/tests/helpers/sidearm_sight.cjs');
const xyz=p=>[p.x,p.y,p.z],mm=(a,b)=>1000*Math.hypot(...a.map((v,i)=>v-b[i]));
function pose(s){
 const m=D.WeaponHandling.present(s),a=D.WeaponHandling.actor(s.player,m,s.equipment),q=R.pose(a,s.time);
 const at=name=>q.matrices.subarray(R.ids[name]*16,R.ids[name]*16+16);
 return ['L','R'].map(k=>{
  const joint=bone=>R.transform(at(bone+k),R.bones[R.ids[bone+k]][2]);
  return {hand:at('hand'+k),wrist:joint('hand'),elbow:joint('forearm'),palm:xyz(R.palmPoint(q,a,k)),grip:xyz(m.palmContacts[k])};
 });
}
function cycle(id,crouch,pitch){
 const s=scene(id);
 Object.assign(s.player,{crouch,yaw:.7,x:4,z:36});
 Object.assign(s.equipment,{aimWeight:0,pitch});
 D.WeaponHandling.beginEquip(s).ready=1;
 s.equipment.ammo[id].loaded--;
 const before=s.equipment.ammo[id].loaded;
 let last=pose(s),frames=0;
 assert.ok(s.reloadWeapon());
 const peak={};
 while(s.equipment.reloading>0){
  assert.ok(++frames<=240);
  s.time+=1/60;s.equipmentStep(1/60,{});
  const current=pose(s);
  for(const k of [0,1]){
   const a=last[k],b=current[k];
   let trace=0;
   for(let i=0;i<3;i++)for(let j=0;j<3;j++)trace+=a.hand[4*i+j]*b.hand[4*i+j];
   const turn=Math.acos(D.clamp((trace-1)/2,-1,1))*180/Math.PI;
   const values={turn,palm:mm(a.palm,b.palm),wrist:mm(a.wrist,b.wrist),elbow:mm(a.elbow,b.elbow),gripError:mm(b.palm,b.grip)};
   for(const [name,v] of Object.entries(values)){
    assert.ok(Number.isFinite(v));
    if(!peak[name]||peak[name].value<v)peak[name]={value:v,step:frames,side:k?'R':'L'};
   }
  }
  last=current;
 }
 assert.equal(s.equipment.ammo[id].loaded,before+1);
 return {id,crouch,pitch,frames,peak};
}
const cycles=[];
for(const id of ['smg','rifle','sniper','gauss','emp']){
 for(const [crouch,pitch] of [[0,0],[1,-.3],[1,.3]])cycles.push(cycle(id,crouch,pitch));
}
console.log(JSON.stringify({version:require(process.cwd()+'/version.json').version,cycles},
 (k,v)=>typeof v==='number'?+v.toFixed(5):v,2));
