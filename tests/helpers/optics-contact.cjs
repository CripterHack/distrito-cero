/* QA only. Evaluate posed skin against the four capped cylinders on the
 * corresponding side of EquipmentGeometry. Distances are in millimetres. */
'use strict';
const fs=require('node:fs'),vm=require('node:vm');
const {D,R,scene}=require(process.cwd()+'/tests/helpers/sidearm_sight.cjs');
D.Renderer=class {};
vm.runInThisContext(fs.readFileSync('src/realism-renderer.js','utf8'));
const points=[];
for(const part of [D.PlayerHands.skin,D.PlayerHands.nails]){
 const data=D.Realism.decode(part),seen=new Set();
 for(let i=0;i<data.length;i+=16){
  const p=data.subarray(i,i+3),j=data.subarray(i+8,i+12),w=data.subarray(i+12,i+16);
  const key=[...p,...j,...w].join(',');
  if(seen.has(key))continue;
  seen.add(key);
  const bone=R.bones[j[w.indexOf(Math.max(...w))]][0],tip=bone.match(/^([a-z]+)2[LR]$/);
  points.push({p,j,w,side:p[0]<0?'L':'R',digit:tip?.[1]});
 }
}
function cylinder(radial,axial){
 return Math.min(Math.max(radial,axial),0)+Math.hypot(Math.max(radial,0),Math.max(axial,0));
}
function distance(r,z){
 return Math.min(cylinder(r-50,Math.max(-25-z,z-125)),cylinder(r-52,Math.max(108-z,z-126)),
  cylinder(r-43,Math.max(126-z,z-130)),cylinder(r-27,Math.max(-82-z,z+22)));
}
function hand(){
 return {min:Infinity,front:-Infinity,inside:0,points:0,tips:{index:Infinity,middle:Infinity,ring:Infinity,little:Infinity,thumb:Infinity}};
}
function measure(matrices,root,axes,origin,yaw=0,onPoint){
 const dq=D.DualQuaternion.pack(matrices),c=Math.cos(yaw),s=Math.sin(yaw),out={L:hand(),R:hand()};
 for(const {p,j,w,side,digit} of points){
  const a=D.DualQuaternion.transform(dq,p,j,w);
  const d=[a[0]*c+a[2]*s+root[0]-origin[0],a[1]+root[1]-origin[1],-a[0]*s+a[2]*c+root[2]-origin[2]];
  const x=D.dot(d,axes[0])*1000,y=D.dot(d,axes[1])*1000,z=D.dot(d,axes[2])*1000;
  const r=Math.hypot(x-(side==='L'?-64:64),y),gap=distance(r,z),h=out[side];
  if(onPoint)onPoint(side,x,y,z);
  h.points++;
  if(gap<0)h.inside++;
  h.min=Math.min(h.min,gap);
  h.front=Math.max(h.front,z);
  if(digit)h.tips[digit]=Math.min(h.tips[digit],gap);
 }
 return out;
}
function sample(s){
 const m=D.WeaponHandling.present(s),actor=D.WeaponHandling.actor(s.player,m,s.equipment),q=R.pose(actor,s.time);
 const axes=[[1,0,0],[0,1,0],[0,0,1]].map(v=>m.direction(v));
 return measure(q.matrices,[actor.x,q.rootY,actor.z],axes,m.origin,actor.yaw);
}
module.exports={D,R,scene,sample,measure};
