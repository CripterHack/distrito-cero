/* Run from the checkout under test. Keep one motion tracker per walk, as in
 * EquipmentRenderer.renderPerson and CastRenderer.drawCastPerson. */
'use strict';
const assert=require('node:assert/strict');
const fs=require('node:fs');
const {createHash}=require('node:crypto');
const {D,R,scene}=require(process.cwd()+'/tests/helpers/sidearm_sight.cjs');
const {samples,shapeSDF,shapes}=require(process.cwd()+'/tests/helpers/finger_surfaces.cjs');
const xyz=p=>[p.x,p.y,p.z],sub=(a,b)=>a.map((v,i)=>v-b[i]);
const mm=(a,b)=>1000*Math.hypot(...sub(a,b));
const ids=['smg','rifle','sniper','gauss','emp'];
const digits=R.fingers.L.map(f=>f.name);
const box=id=>id==='pistol'?shapes.pistolMagazine:shapes.magazine;
for(const id of [...ids,'pistol']){
 const meshes=D.EquipmentGeometry.build(id).filter(p=>p.role==='magazine');
 assert.ok(meshes.length,id);
 for(let i=0;i<3;i++){
  const coords=meshes.flatMap(m=>Array.from(m.data).filter((_,k)=>k%8===i));
  assert.ok(Math.abs(Math.min(...coords)-box(id).p[i]+box(id).s[i]/2)<1e-6,id);
  assert.ok(Math.abs(Math.max(...coords)-box(id).p[i]-box(id).s[i]/2)<1e-6,id);
 }
}

// Check the whole hand for penetration but only distal skin for touch.
const tips=[];
for(const {name,bones} of R.fingers.L){
 for(const v of samples['L'+name]){
  if(v.j[v.w.indexOf(Math.max(...v.w))]===R.ids[bones[2]])tips.push({...v,name});
 }
}
if(!D.Realism){
 D.Renderer=class {};
 require('node:vm').runInThisContext(fs.readFileSync('src/realism-renderer.js','utf8'));
}
const hand=new Map();
for(const part of [D.PlayerHands.skin,D.PlayerHands.nails]){
 const data=D.Realism.decode(part);
 for(let i=0;i<data.length;i+=16){
  if(data[i]>0)continue;
  const p=data.subarray(i,i+3),j=data.subarray(i+8,i+12),w=data.subarray(i+12,i+16);
  hand.set([...p,...j,...w].join(','),{p,j,w});
 }
}
assert.ok(hand.size>4000&&tips.length>1000);

function measure({mount,actor,q,palm},tick){
 const id=mount.displayItem,mag=mount.magazine,shape=box(id);
 const part=p=>mount.partPoint('magazine',p),origin=part([0,0,0]);
 const axes=[[1,0,0],[0,1,0],[0,0,1]].map(axis=>sub(part(axis),origin));
 const dq=D.DualQuaternion.pack(q.matrices),c=Math.cos(actor.yaw),sn=Math.sin(actor.yaw);
 function gap({p,j,w}){
  const [x,y,z]=D.DualQuaternion.transform(dq,p,j,w);
  const delta=[actor.x+x*c+z*sn-origin[0],q.rootY+y-origin[1],actor.z-x*sn+z*c-origin[2]];
  return 1000*shapeSDF(axes.map(axis=>D.dot(axis,delta)),shape);
 }
 const pads=Object.fromEntries(digits.map(k=>[k,Infinity]));
 for(const tip of tips)pads[tip.name]=Math.min(pads[tip.name],gap(tip));
 let closest=Infinity;
 for(const v of hand.values())closest=Math.min(closest,gap(v));
 assert.ok([closest,...Object.values(pads)].every(Number.isFinite));
 return {id,tick,closest,pads,speed:actor.motion.speed,offset:1000*Math.hypot(...mag.offset),
  attached:mag.attachedToHand,anchor:mm(palm,part(mag.surface))};
}

function walk(id,crouch){
 const s=scene(id),tracker=new D.MotionTracker(),p=s.player,e=s.equipment;
 const pitch=crouch?-.3:0;
 Object.assign(p,{x:4,z:36,crouch});
 Object.assign(e,{pitch,aimWeight:0});
 D.WeaponHandling.beginEquip(s).ready=1;
 s.peds.forEach(n=>n.hidden=true);
 s.dynamics.props=[];
 s.cars.forEach((c,i)=>Object.assign(c,{x:5000+i*6,z:5000,driver:null,parked:true,speed:0}));
 let t=0;
 function advance(aim=true){
  const yaw=Math.min(++t*.006,Math.PI/3);
  const direction=[Math.sin(yaw)*Math.cos(pitch),Math.sin(pitch),Math.cos(yaw)*Math.cos(pitch)];
  s.step(1/60,{throttle:.8,lookYaw:yaw,crouch:!!crouch,aim,aimRay:{origin:[p.x,1.6,p.z],direction}});
 }
 function pose(){
  const track=n=>tracker.update('player',n,s.time,false);
  const player=track(p),mount=D.WeaponHandling.present(s,player);
  const actor=track(D.WeaponHandling.actor(player,mount,e));
  const look=D.Appearance.actorLook(actor,true,s);
  const q=R.pose({...actor,neckDrop:D.CharacterFit.drop(look.neckLength)},s.time);
  assert.equal(q.scale,1);
  if(t>=30)assert.ok(!actor.motion.reset&&actor.motion.speed>.5);
  return {player,mount,actor,q,palm:xyz(R.palmPoint(q,actor,'L'))};
 }
 for(let i=0;i<30;i++){advance();pose();}
 e.ammo[id].loaded--;
 assert.ok(s.reloadWeapon(),id);
 return {s,advance,pose};
}

const displaced=r=>r.offset>1e-6;
function reload(id,crouch){
 const {s,advance,pose}=walk(id,crouch),e=s.equipment,initial={...e.ammo[id]};
 const rows=[];
 for(let tick=0;tick<=240;tick++){
  if(tick)advance();
  const row=measure(pose(),tick);
  assert.equal(row.id,id);
  rows.push(row);
  if(!e.reloading)break;
 }
 assert.equal(e.reloading,0);
 assert.equal(e.ammo[id].loaded,initial.loaded+1);
 assert.equal(e.ammo[id].reserve,initial.reserve-1);
 const moving=rows.filter(displaced);
 assert.ok(moving.length>40&&moving.every(r=>r.attached));
 return {id,crouch,rows,moving};
}

function cancel(id,crouch,to,scan=()=>true){
 const {s,advance,pose}=walk(id,crouch),e=s.equipment;
 const ammo=JSON.stringify(e.ammo),duration=e.reloading;
 // Keep the displayed mount from just before the switch, as in EquipmentUI.
 let before=pose(),tick=0;
 while(1-e.reloading/duration<.52&&tick<240){
  advance();
  before=pose();
  tick++;
 }
 const phase=1-e.reloading/duration,start=measure(before,tick);
 assert.equal(start.id,id);
 assert.ok(start.attached&&displaced(start));
 assert.ok(s.equipWeapon(to,before.player,before.mount));
 assert.equal(e.reloading,0);
 const outgoing=[],incoming=[];
 let jumpMm,finished=false;
 for(let i=0;i<=60;i++){
  if(i)advance(false);
  const now=pose(),old=now.mount.displayItem===id;
  if(!i)jumpMm=mm(before.palm,now.palm);
  if(!old)assert.equal(now.mount.displayItem,to);
  if(scan(i)){
   const target=old?outgoing:incoming;
   target.push(measure(now,i));
  }
  if(!now.mount.handoff){finished=!old;break;}
 }
 assert.ok(finished&&incoming.length>0);
 assert.equal(JSON.stringify(e.ammo),ammo);
 return {id,crouch,to,tick,phase,start,jumpMm,outgoing,incoming,returning:outgoing.filter(displaced)};
}

function clearance(rows){
 if(!rows.length)return {frames:0};
 const worst=rows.reduce((a,b)=>a.closest<b.closest?a:b);
 const tipsInside=rows.flatMap(r=>Object.values(r.pads)).filter(d=>d<0).length;
 return {frames:rows.length,inside:rows.filter(r=>r.closest<0).length,tipsInside,minMm:worst.closest,tick:worst.tick};
}
function contact(rows){
 if(!rows.length)return {frames:0};
 const values=rows.flatMap(r=>Object.values(r.pads));
 return {frames:rows.length,near:values.filter(d=>d>=0&&d<1.5).length,tips:values.length,
  minMm:Math.min(...values),maxMm:Math.max(...values),maxAnchorMm:Math.max(...rows.map(r=>r.anchor))};
}
function totals(rows){
 const byDigitMm=Object.fromEntries(digits.map(k=>{
  const gaps=rows.map(r=>r.pads[k]);
  return [k,[Math.min(...gaps),Math.max(...gaps)]];
 }));
 const {inside,tipsInside,minMm}=clearance(rows);
 return {...contact(rows),byDigitMm,inside,tipsInside,minSkinMm:minMm};
}
function audit(){
 const version=JSON.parse(fs.readFileSync('version.json')).version;
 const handlingSha256=createHash('sha256').update(fs.readFileSync('src/weapon-handling.js')).digest('hex');
 const reloads=[],switches=[];
 for(const id of ids)for(const crouch of [0,1]){
  reloads.push(reload(id,crouch));
  switches.push(cancel(id,crouch,id==='rifle'?'smg':'rifle'));
  if(!crouch&&['smg','rifle'].includes(id))switches.push(cancel(id,crouch,'pistol'));
 }
 const frames=reloads.flatMap(r=>r.rows).concat(switches.flatMap(r=>r.outgoing.concat(r.incoming)));
 const minSpeedMps=Math.min(...frames.map(r=>r.speed));
 return {version,handlingSha256,hz:60,minSpeedMps,skinAndNails:hand.size,distalSkin:tips.length,
  moving:totals(reloads.flatMap(r=>r.moving)),returning:totals(switches.flatMap(r=>r.returning)),
  outgoing:totals(switches.flatMap(r=>r.outgoing)),
  reloads:reloads.map(({id,crouch,rows,moving})=>({id,crouch,full:clearance(rows),moving:contact(moving)})),
  switches:switches.map(({id,crouch,to,tick,phase,jumpMm,outgoing,incoming,returning})=>
   ({id,crouch,to,tick,phase,jumpMm,outgoing:clearance(outgoing),incoming:clearance(incoming),returning:contact(returning)}))};
}
if(require.main===module){
 console.log(JSON.stringify(audit(),(_,v)=>typeof v==='number'?+v.toFixed(5):v,2));
}
module.exports={cancel};
