// Recibe el montaje de drawEquipment y la paleta de cada captura WebGL.
'use strict';
const fs=require('node:fs'),assert=require('node:assert/strict');
const {D,measure}=require('../../tests/helpers/optics-contact.cjs');
const round=mm=>Number(mm.toFixed(3));
function inspect(f){
 assert.deepEqual(f.skin.slice(3,7),[0,1,1,1]);
 const {origin,axes}=f.prop;
 // El origen del montaje y rootY están antes del desnivel, la cámara ya está en la calle.
 const root=[f.skin[0],f.rootY,f.skin[2]],lift=f.skin[1]-f.rootY;
 const relative=f.camera.eye.map((n,i)=>n-origin[i]-(i===1?lift:0));
 const [ex,ey,ez]=axes.map(axis=>1000*D.dot(axis,relative));
 const result={L:{},R:{}};
 for(const r of Object.values(result))Object.assign(r,{axial:0,camera:ez>130?0:null});
 let points=0;
 const hands=measure(new Float32Array(f.bones),root,axes,origin,0,(side,x,y,z)=>{
  points++;
  if(z<=130)return;
  const cx=side==='L'?-64:64;
  if(Math.hypot(x-cx,y)<43)result[side].axial++;
  if(z>=ez)return;
  // Intersección del rayo cámara–vértice con el plano de la superficie frontal.
  const t=(z-130)/(ez-z);
  if(Math.hypot(x-cx+(x-ex)*t,y+(y-ey)*t)<43)result[side].camera++;
 });
 assert.equal(points,8852);
 for(const [side,hand] of Object.entries(hands)){
  assert.equal(hand.points,4426);
  assert.ok(Object.values(hand.tips).every(Number.isFinite));
  const tipMm=Object.fromEntries(Object.entries(hand.tips).map(([digit,d])=>[digit,round(d)]));
  Object.assign(result[side],{tipMm,minMm:round(hand.min),inside:hand.inside,
          maxOverhangMm:round(Math.max(0,hand.front-130))});
 }
 return result;
}
const report=JSON.parse(fs.readFileSync(process.argv[2],'utf8'));
const rows={};
for(const [name,frame] of Object.entries(report.frames))rows[name]=inspect(frame);
console.log(JSON.stringify(rows));
