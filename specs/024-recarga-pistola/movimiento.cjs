/* Measure the same game poses in two checkouts. The clock is fixed to remove
 * breathing differences. Only the reload progress advances, in 1/60 s steps. */
'use strict';
const assert=require('node:assert/strict');
const {createHash}=require('node:crypto');
const {readFileSync}=require('node:fs');
const {D,R,scene}=require(process.cwd()+'/tests/helpers/sidearm_sight.cjs');
const s=scene('pistol'),e=s.equipment,w=D.Equipment.get('pistol');
const tracker=new D.MotionTracker(4);
D.WeaponHandling.beginEquip(s).ready=1;
s.appearance={...D.Appearance.presets.find(p=>p.id==='nomada').look};
const xyz=p=>[p.x,p.y,p.z];
const minus=(a,b)=>a.map((v,i)=>v-b[i]);
const distance=(a,b)=>Math.hypot(...minus(a,b));
const round=v=>Number(v.toFixed(3));
const frames=Math.round(w.reload*60);
const runs=[];
for(const crouch of [0,1])for(const aim of [0,.2,1])for(const pitch of (aim===1?[-.75,-.3,0,.3,.75]:[0])){
 s.player.crouch=crouch;
 Object.assign(e,{aimWeight:aim,pitch,aiming:false});
 let previous=null,at52,contact=0;
 const maxStep={left:0,right:0,magazine:0},minForward={};
 for(let i=0;i<=frames;i++){
  e.reloading=w.reload*(1-i/frames);e.reloadId=i===frames?null:'pistol';
  tracker.clear();
  const track=p=>tracker.update('player',p,s.time,false);
  const a=track(s.player),m=D.WeaponHandling.present(s,a);
  const actor=track(D.WeaponHandling.actor(a,m,e)),q=R.pose(actor,s.time);
  const left=xyz(R.palmPoint(q,actor,'L')),right=xyz(R.palmPoint(q,actor,'R'));
  const current={left,right,magazine:m.partPoint('magazine',m.magazine.pivot)};
  if(m.magazine.attachedToHand)contact=Math.max(contact,1000*distance(left,m.partPoint('magazine',m.magazine.surface)));
  for(const [key,p] of Object.entries(current)){
   if(previous)maxStep[key]=Math.max(maxStep[key],1000*distance(previous[key],p));
   minForward[key]=Math.min(minForward[key]??Infinity,1000*(p[2]-s.player.z));
  }
  if(i===Math.round(frames*.52)){
   const at=(bone,bind=R.bones[R.ids[bone]][2])=>R.transform(q.matrices.subarray(R.ids[bone]*16,R.ids[bone]*16+16),bind);
   const wrist=at('handL'),elbow=at('forearmL'),hand=at('handL',[-.2637,.827,.006]);
   const cos=D.dot(D.normalize(minus(wrist,elbow)),D.normalize(minus(hand,wrist)));
   at52={palmCentreMm:hand.map(v=>round(v*1000)),bendDegrees:round(Math.acos(D.clamp(cos,-1,1))*180/Math.PI)};
  }
  previous=current;
 }
 const rounded=obj=>Object.fromEntries(Object.entries(obj).map(([k,v])=>[k,round(v)]));
 runs.push({crouch,aim,pitch,at52,maxStepMm:rounded(maxStep),minForwardMm:rounded(minForward),maxContactErrorMm:round(contact)});
}
// Compare the original simulation path, excluding the cosmetic pose of the prop.
// Sample every item so that the new caller cannot accidentally affect another tool.
const origins=createHash('sha256');
let count=0;
for(const {id} of D.Equipment.catalog){
 e.selected=id;D.WeaponHandling.beginEquip(s);
 for(const aimWeight of [0,.2,1])for(const ready of [0,.65,1])for(const pitch of [-.3,0,.3])for(const crouch of [0,1]){
  Object.assign(e,{pitch,aimWeight});e.handling.ready=ready;s.player.crouch=crouch;
  const v=D.WeaponHandling.shotOrigin?.(s)??D.Equipment.mount(s).muzzle;
  assert.ok(v.every(Number.isFinite));
  origins.update(JSON.stringify(v));count++;
 }
}
const htmlSha256=createHash('sha256').update(readFileSync('index.html')).digest('hex');
console.log(JSON.stringify({htmlSha256,frames:frames+1,runs,traceOrigins:count,traceSha256:origins.digest('hex')},null,2));
