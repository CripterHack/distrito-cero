'use strict';
// Ejecutar desde las fuentes de la versión capturada, con el report.json de apoyo.
// La pose y las distancias de piel se toman de las matrices que usó WebGL.
const fs=require('node:fs'),assert=require('node:assert/strict'),vm=require('node:vm');
const {D,R,scene}=require(process.cwd()+'/tests/helpers/sidearm_sight.cjs');
const {shapeSDF}=require(process.cwd()+'/tests/helpers/finger_surfaces.cjs');
const data=fs.readFileSync(process.argv[2]),report=JSON.parse(data);
D.Renderer=class {};
vm.runInThisContext(fs.readFileSync('src/realism-renderer.js','utf8'));
const hand=[D.PlayerHands.skin,D.PlayerHands.nails].map(part=>D.Realism.decode(part));
const mesh=D.EquipmentGeometry.build('rifle').find(piece=>piece.role==='magazine').data;
const limits=[0,1,2].map(i=>{
 const values=new Set();
 for(let j=i;j<mesh.length;j+=8)values.add(mesh[j]);
 assert.equal(values.size,2);
 return [Math.min(...values),Math.max(...values)];
});
const box={kind:'box',p:limits.map(([a,b])=>(a+b)/2),s:limits.map(([a,b])=>b-a)};
const sub=(p,q)=>p.map((n,j)=>n-q[j]);
const mm=x=>Number((x*1000).toFixed(4));

function measure(row){
 const s=scene('pistol'),c=row.case;
 Object.assign(s.player,{x:4,z:36,yaw:0,y:0,vy:0,vx:0,vz:0,car:null,moveSpeed:0,walk:0,
                        crouch:0,sprintBlend:0,seatBlend:0,seated:false,health:100});
 s.setIdentity('Referencia',c.look);
 s.time=c.time;s.equipment=D.Equipment.initial();
 assert.ok(s.equipWeapon('pistol'));
 s.equipment.handling.ready=1;s.equipment.aimWeight=c.sample.aim;
 s.equipment.ammo.pistol.loaded-=3;
 assert.ok(s.reloadWeapon());
 s.equipment.reloading*=1-c.sample.reload;
 assert.ok(s.equipWeapon('rifle'));
 for(let i=0;i<c.tick;i++){s.time+=1/60;s.equipmentStep(1/60,{});}
 const mount=D.WeaponHandling.present(s),actor=D.WeaponHandling.actor(s.player,mount,s.equipment);
 assert.equal(mount.displayItem,'rifle');
 const pose=R.pose(actor,s.time);
 assert.equal(pose.rootY,row.rootY);
 assert.equal(row.bones.length,pose.matrices.length);
 assert.ok(row.bones.every((v,i)=>Math.abs(v-pose.matrices[i])<1e-6),'La pose difiere de WebGL');
 const point=p=>mount.partPoint('magazine',p),origin=point([0,0,0]);
 const axes=[[1,0,0],[0,1,0],[0,0,1]].map(axis=>sub(point(axis),origin));
 const dq=D.DualQuaternion.pack(new Float32Array(row.bones));
 let palm=Infinity,closest=Infinity;
 for(const a of hand)for(let i=0;i<a.length;i+=16){
  if(a[i]>0)continue;
  const j=a.subarray(i+8,i+12),w=a.subarray(i+12,i+16);
  const bone=R.bones[j[w.indexOf(Math.max(...w))]][0];
  const p=D.DualQuaternion.transform(dq,a.subarray(i,i+3),j,w);
  const delta=sub(p.map((v,k)=>v+[s.player.x,row.rootY,s.player.z][k]),origin);
  const gap=shapeSDF(axes.map(axis=>D.dot(delta,axis)),box);
  if(bone==='handL')palm=Math.min(palm,gap);
  closest=Math.min(closest,gap);
 }
 assert.ok(Number.isFinite(palm)&&Number.isFinite(closest));
 return {closestMm:mm(closest),palmMm:mm(palm)};
}

const frames=report.frames.filter(row=>row.visible==='rifle');
assert.deepEqual(frames.map(r=>r.key),['paso34','paso35']);
const source=require('node:crypto').createHash('sha256').update(data).digest('hex');
console.log(JSON.stringify({source,frames:Object.fromEntries(frames.map(f=>[f.key,measure(f)]))}));
