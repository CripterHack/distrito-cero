// Compara la vista axial y la cámara a tres cuartos en las seis poses de pie.
// Con el instrumento horizontal sus ejes coinciden con los del mundo.
'use strict';
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const {D}=require('../../tests/helpers/finger_surfaces.cjs');
D.Renderer=class {};
vm.runInThisContext(fs.readFileSync('src/realism-renderer.js','utf8'));
const points={L:[],R:[]};
for(const part of [D.PlayerHands.skin,D.PlayerHands.nails]){
 const data=D.Realism.decode(part),seen=new Set();
 for(let i=0;i<data.length;i+=16){
  const p=data.subarray(i,i+3),bones=data.subarray(i+8,i+12),weights=data.subarray(i+12,i+16);
  const key=[...p,...bones,...weights].join(',');
  if(seen.has(key))continue;
  seen.add(key);
  points[p[0]<0?'L':'R'].push({p,bones,weights});
 }
}
for(const k of ['L','R'])assert.equal(points[k].length,4426);
const sub=(x,y)=>x.map((v,i)=>v-y[i]);
function project(f){
 assert.equal(f.case.sample.pitch,0);
 assert.equal(f.case.sample.actor.crouch,0);
 assert.deepEqual(f.skin.slice(3,7),[0,1,1,1]);
 const origin=k=>{
  const {x,y,z,local}=f.equipment.palms[k];
  return sub([x,y,z],local);
 };
 const base=origin('L');
 assert.ok(Math.hypot(...sub(base,origin('R')))<1e-10);
 // El renderizador aplica el desnivel de la calle al actor y al objeto.
 base[1]+=f.skin[1]-f.rootY;
 const dq=D.DualQuaternion.pack(new Float32Array(f.bones));
 const counts={};
 for(const k of ['L','R']){
  const lens=[base[0]+(k==='L'?-.064:.064),base[1],base[2]+.130];
  const [cx,cy,cz]=sub(f.camera.eye,lens);
  assert.ok(cz>0);
  let axial=0,camera=0;
  for(const {p,bones,weights} of points[k]){
   const v=D.DualQuaternion.transform(dq,p,bones,weights);
   const [x,y,z]=v.map((u,i)=>u+f.skin[i]-lens[i]);
   if(z<=0)continue;
   if(Math.hypot(x,y)<.043)axial++;
   if(z>=cz)continue;
   // Intersección de la recta cámara–vértice con el plano de la lente z=0.
   const t=z/(cz-z);
   if(Math.hypot(x+(x-cx)*t,y+(y-cy)*t)<.043)camera++;
  }
  counts[k]={axial,camera};
 }
 return counts;
}
const {frames}=JSON.parse(fs.readFileSync(process.argv[2],'utf8'));
const result={};
for(let i=0;i<6;i++)result['paso'+i]=project(frames['paso'+i]);
console.log(JSON.stringify(result));
