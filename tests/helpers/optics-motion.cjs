'use strict';
// Run from the tree being measured. Use its fitted pupils, not the unfitted
// sclera or the sighting landmarks from the sidearm rig.
const {D,R,scene}=require(process.cwd()+'/tests/helpers/sidearm_sight.cjs');
if(!D.Realism){
 D.Renderer=class {};
 require('node:vm').runInThisContext(require('node:fs').readFileSync('src/realism-renderer.js','utf8'));
}
const sub=(a,b)=>a.map((v,i)=>v-b[i]),angle=x=>Math.acos(D.clamp(x,-1,1))*180/Math.PI;
const data=D.Realism.decode(D.HeroAsset.parts.find(p=>p.name==='pupil'));
const shape=D.EquipmentGeometry.build('binoculars');
function landmarks(sign){
 const eye=[],rim=[];
 for(let i=0;i<data.length;i+=16)
  if(sign*data[i]>0&&data[i+2]>.103)eye.push(data.slice(i,i+3));
 for(const {data} of shape)for(let i=0;i<data.length;i+=8)
  if(sign*data[i]>0&&data[i+2]<-.04)rim.push(data.slice(i,i+3));
 const edge=Math.min(...rim.map(p=>p[2]));
 const centre=points=>[0,1,2].map(i=>{
  const a=points.map(p=>p[i]);
  if(!a.length)throw Error('missing optical reference');
  return (Math.min(...a)+Math.max(...a))*.5;
 });
 return {pupil:centre(eye),ocular:centre(rim.filter(p=>p[2]<edge+.00001))};
}
const eyes={L:landmarks(-1),R:landmarks(1)};
function read(s){
 const m=D.WeaponHandling.present(s),n=D.WeaponHandling.actor(s.player,m,s.equipment),q=R.pose(n,s.time);
 return readPose(m,n,q);
}
function readPose(m,n,q){
 const matrix=name=>q.matrices.subarray(R.ids[name]*16,R.ids[name]*16+16);
 const at=(name,p)=>R.transform(matrix(name),p||R.bones[R.ids[name]][2]);
 const c=Math.cos(n.yaw),sn=Math.sin(n.yaw),axis=m.direction([0,0,1]);
 return ['L','R'].map(k=>{
  const wrist=at('hand'+k),elbow=at('forearm'+k),centre=at('hand'+k,[k==='L'?-.2637:.2637,.827,.006]);
  const dir=D.normalize(sub(centre,wrist)),bend=angle(D.dot(dir,D.normalize(sub(wrist,elbow))));
  const {pupil,ocular}=eyes[k],p=at('head',D.CharacterFit.point(pupil,m.neckDrop));
  const eye=[n.x+p[0]*c+p[2]*sn,q.rootY+p[1],n.z-p[0]*sn+p[2]*c];
  const delta=sub(m.point(...ocular),eye),depth=D.dot(delta,axis);
  const miss=Math.hypot(...sub(delta,axis.map(x=>x*depth)));
  return {elbow,dir,bend,hand:matrix('hand'+k),depth:depth*1000,miss:miss*1000};
 });
}
function compare(a,b){
 let trace=0;
 for(let i=0;i<3;i++)for(let j=0;j<3;j++)trace+=a.hand[i*4+j]*b.hand[i*4+j];
 return {turn:angle((trace-1)*.5),swing:angle(D.dot(a.dir,b.dir)),elbow:1000*Math.hypot(...sub(a.elbow,b.elbow)),bend:b.bend};
}
function cycle(s,crouch,pitch,rate=60){
 s.time=1.25;
 Object.assign(s.player,{x:4,z:36,y:0,yaw:0,crouch});
 Object.assign(s.equipment,{aimWeight:0,pitch});
 D.WeaponHandling.beginEquip(s).ready=1;
 let prev=read(s);
 const half=Math.round(rate*1.25),peak={},first={},last={};
 for(let i=1;i<=2*half;i++){
  s.time+=1/rate;s.equipmentStep(1/rate,{aim:i<=half});
  const now=read(s);
  for(let j=0;j<2;j++){
   const delta=compare(prev[j],now[j]);
   for(const [key,value] of Object.entries(delta)){
    if(!Number.isFinite(value))throw Error("Invalid optical measurement "+key+" at step "+i);
    if(!peak[key]||peak[key].value<value)peak[key]={value,tick:i,side:j?'R':'L'};
    if(i===half+1)first[key]=Math.max(first[key]||0,value);
   }
   if(i===half)last.miss=Math.max(last.miss||0,now[j].miss);
  }
  if(i===half)last.raised=s.equipment.aimWeight;
  prev=now;
 }
 last.lowered=s.equipment.aimWeight;
 return {crouch,pitch,rate,peak,first,last};
}
module.exports={D,R,scene,read,readPose,compare,cycle,eyes};
