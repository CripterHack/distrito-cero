/* Measure each posed hand in the frame of the adjacent optical tube.
 * Resolve runtime modules in cwd and the recorded palette hashes beside this script. */
'use strict';
const fs=require('node:fs'),vm=require('node:vm'),path=require('node:path');
const {createHash}=require('node:crypto');
const assert=require('node:assert/strict');
const {D,R,scene,eyeBind}=require(process.cwd()+'/tests/helpers/sidearm_sight.cjs');
D.Renderer=class {};
vm.runInThisContext(fs.readFileSync('src/realism-renderer.js','utf8'));
const sub=(a,b)=>a.map((x,i)=>x-b[i]);
const round=x=>Number((1000*x).toFixed(3));
const skin={L:[],R:[]};
for(const part of [D.PlayerHands.skin,D.PlayerHands.nails]){
 const data=D.Realism.decode(part),seen=new Set();
 for(let i=0;i<data.length;i+=16){
  const p=data.subarray(i,i+3),bones=data.subarray(i+8,i+12),weights=data.subarray(i+12,i+16);
  const key=[...p,...bones,...weights].join(',');
  if(seen.has(key))continue;
  seen.add(key);
  skin[p[0]<0?'L':'R'].push({p,bones,weights});
 }
}
const s=scene('binoculars'),tracker=new D.MotionTracker(4);
Object.assign(s.player,{x:4,z:36,yaw:0,y:0,vy:0,vx:0,vz:0,car:null,moveSpeed:0,walk:0,sprintBlend:0,seatBlend:0,seated:false,health:100});
D.WeaponHandling.beginEquip(s).ready=1;
function measure({profile,crouch,pitch,aim,pose}){
 s.appearance={...D.Appearance.presets.find(p=>p.id===profile).look,outfit:profile==='nomada'?0:1};
 Object.assign(s.equipment,{aimWeight:aim,pitch,aiming:false});
 s.player.crouch=crouch;
 tracker.clear();
 const track=p=>tracker.update('player',p,s.time,false);
 const player=track(s.player),m=D.WeaponHandling.present(s,player);
 const actor=track(D.WeaponHandling.actor(player,m,s.equipment)),q=R.pose(actor,s.time);
 assert.equal(createHash('sha256').update(q.matrices).digest('hex'),pose);
 const frame=D.DualQuaternion.pack(q.matrices);
 const toWorld=v=>[v[0]+s.player.x,v[1]+q.rootY,v[2]+s.player.z];
 const axes=[[1,0,0],[0,1,0],[0,0,1]].map(v=>sub(m.point(...v),m.point(0,0,0)));
 const result={profile,crouch,pitch,aim};
 for(const k of ['L','R']){
  const side=k==='L'?-1:1;
  const head=q.matrices.subarray(R.ids.head*16,R.ids.head*16+16);
  const eye=toWorld(R.transform(head,D.CharacterFit.point([side*eyeBind[0],eyeBind[1],eyeBind[2]],m.neckDrop)));
  const delta=sub(m.point(side*.064,0,-.082),eye);
  const origin=m.point(side*.064,0,.130);
  let projected=0,inside=0,depth=0,nearest=Infinity;
  for(const {p,bones,weights} of skin[k]){
   const v=toWorld(D.DualQuaternion.transform(frame,p,bones,weights));
   const rel=sub(v,origin),[x,y,z]=axes.map(axis=>D.dot(rel,axis)),r=Math.hypot(x,y);
   // Only count points strictly in front of the glass and within its projected radius.
   if(z>0){
    nearest=Math.min(nearest,r);
    if(r<.043)projected++;
   }
   // A capped cylinder proxy for the central body, not for the glass or the front rim.
   if(z<-.005 && z>-.155 && r<.050){
    inside++;
    depth=Math.max(depth,Math.min(.050-r,-.005-z,z+.155));
   }
  }
  result[k]={inside,depthMm:round(depth),projected,nearestAxisMm:nearest===Infinity?null:round(nearest),
   ocularOffsetMm:delta.map(round),ocularDistanceMm:round(Math.hypot(...delta))};
 }
 return result;
}
const version=JSON.parse(fs.readFileSync('version.json')).version;
const group={'0.20.48':'prev','0.20.49':'current'}[version];
assert.ok(group,'Expected v0.20.48 or v0.20.49');
const poses=JSON.parse(fs.readFileSync(path.join(__dirname,'prismaticos.json')))[group];
const report={version,points:{L:skin.L.length,R:skin.R.length},samples:poses.map(measure)};
console.log(JSON.stringify(report,null,2));
