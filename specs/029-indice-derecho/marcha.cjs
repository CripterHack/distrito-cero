/* Same walking setup and switch timing as SPEC 028. Run from the checkout under test. */
'use strict';
const fs=require('node:fs'),assert=require('node:assert/strict');
const {createHash}=require('node:crypto');
const {D,R,scene}=require(process.cwd()+'/tests/helpers/sidearm_sight.cjs');
const sub=(a,b)=>a.map((v,i)=>v-b[i]);
const ids=['smg','rifle','sniper','gauss','emp'];
const reloadItems=[...ids,'pistol','revolver'],items=[...reloadItems,'shotgun','launcher'];
const surfaces=['guard','trigger','body','front','tube','drum','thumbBody','thumbGuard','thumbTrim','thumbDrum','thumbTube'];
const sha=name=>createHash('sha256').update(fs.readFileSync('src/'+name+'.js')).digest('hex');
const source={version:JSON.parse(fs.readFileSync('version.json')).version,
 handling:sha('weapon-handling'),geometry:sha('equipment-geometry')};

// Use the visible piece, including during a handoff. Recover bounds from the
// rendered boxes, so differences between prop revisions enter both audits.
function shapeSDF([x,y,z],{p,s}){
 const a=Math.abs(x-p[0])-s[0]/2,b=Math.abs(y-p[1])-s[1]/2,c=Math.abs(z-p[2])-s[2]/2;
 return Math.hypot(Math.max(0,a),Math.max(0,b),Math.max(0,c))+Math.min(0,Math.max(a,b,c));
}
function boxes(id){
 const candidates=[];
 for(const part of D.EquipmentGeometry.build(id)){
  if(part.role==='grip')continue;
  for(let offset=0;offset+288<=part.data.length;offset+=288){
   const points=Array.from({length:36},(_,i)=>Array.from(part.data.slice(offset+i*8,offset+i*8+3)));
   if(new Set(points.map(v=>v.join())).size!==8)continue;
   const axes=[0,1,2].map(i=>[...new Set(points.map(p=>p[i]))].sort((a,b)=>a-b));
   if(axes.every(a=>a.length===2)){
    candidates.push({role:part.role,p:axes.map(([a,b])=>(a+b)/2),s:axes.map(([a,b])=>b-a)});
   }
  }
 }
 function find(y,z,role='body',x=0){
  const matches=candidates.filter(c=>c.role===role&&Math.abs(c.p[0]-x)<1e-6&&Math.hypot(y-c.p[1],z-c.p[2])<.018);
  assert.equal(matches.length,1,id+' '+role+' '+y);
  return matches[0];
 }
 const trigger=find(-.055,.052),guard=find(-.086,.066),body=find(0,.08);
 const trim=find(-.075,-.016,'body',.032);
 if(id==='revolver')return {trigger,guard,body,trim};
 const front=id==='pistol'?find(-.18,-.016,'magazine'):find(-.135,.12,ids.includes(id)?'magazine':'body');
 return {trigger,guard,body,trim,front};
}
const geometry=Object.fromEntries(items.map(id=>[id,boxes(id)]));

// Check all 16 corners of both ends against the mesh. The drum is solid.
// The launcher has a second ring at each end for its hollow tube.
function cylinder(id,outer,inner,z0,z1){
 const points=[];
 for(const m of D.EquipmentGeometry.build(id)){
  for(let k=0;k<m.data.length;k+=8)points.push(m.data.subarray(k,k+3));
 }
 const edge=points.find(([x,,z])=>Math.abs(x-outer)<1e-7&&Math.abs(z-z0)<1e-7);
 assert.ok(edge,id);
 const axis=edge[1];
 const sector=Math.PI/8,half=sector/2;
 for(const z of [z0,z1])for(const radius of [outer,inner].filter(Boolean))for(let i=0;i<16;i++){
  const corner=[radius*Math.cos(i*sector),axis+radius*Math.sin(i*sector),z];
  assert.ok(points.some(p=>Math.hypot(...sub(corner,p))<1e-7));
 }
 return ([x,y,z])=>{
  const a=Math.abs(Math.atan2(y-axis,x))%sector-half,r=Math.hypot(x,y-axis);
  function polygon(radius){
   const d=r*Math.cos(a)-radius*Math.cos(half),end=Math.abs(r*Math.sin(a))-radius*Math.sin(half);
   return end>0?Math.hypot(d,end):d;
  }
  const wall=inner?Math.max(polygon(outer),-polygon(inner)):polygon(outer),cap=Math.max(z0-z,z-z1);
  return Math.hypot(Math.max(0,wall),Math.max(0,cap))+Math.min(0,Math.max(wall,cap));
 };
}
const tubeGap=cylinder('launcher',.105,.067,-.33,.65),drumGap=cylinder('revolver',.057,0,.035,.125);
D.Renderer=class {};
require('node:vm').runInThisContext(fs.readFileSync('src/realism-renderer.js','utf8'));
const index=new Map(),thumb=new Map(),left=new Map();
for(const part of [D.PlayerHands.skin,D.PlayerHands.nails]){
 const data=D.Realism.decode(part);
 for(let i=0;i<data.length;i+=16){
  const p=data.subarray(i,i+3),j=data.subarray(i+8,i+12),w=data.subarray(i+12,i+16);
  const bone=R.bones[j[w.indexOf(Math.max(...w))]][0];
  if(p[0]<0)left.set([...p,...j,...w].join(','),{p,j,w,bone});
  if(/^thumb[012]R$/.test(bone))thumb.set([...p,...j,...w].join(','),{p,j,w});
  if(/^index[012]R$/.test(bone))index.set([...p,...j,...w].join(','),{p,j,w,pad:bone==='index2R'&&part===D.PlayerHands.skin});
 }
}
assert.ok(thumb.size>400&&index.size>500&&[...index.values()].some(v=>v.pad));

function coordinates({mount,actor,q}){
 const dq=D.DualQuaternion.pack(q.matrices);
 const c=Math.cos(actor.yaw),sn=Math.sin(actor.yaw);
 function frame(project){
  const origin=project([0,0,0]);
  const axes=[[1,0,0],[0,1,0],[0,0,1]].map(axis=>sub(project(axis),origin));
  return v=>{const delta=sub(v,origin);return axes.map(axis=>D.dot(axis,delta));};
 }
 function point([x,y,z]){return [actor.x+x*c+z*sn,q.rootY+y,actor.z-x*sn+z*c];}
 return {point,dq,frame,local:frame(p=>mount.point(...p))};
}
function measure(sample,tick){
 const {mount,actor,q}=sample,id=mount.displayItem,parts=geometry[id];
 const {point,dq,frame,local}=coordinates(sample);
 const front=parts.front?.role==='magazine'?frame(p=>mount.partPoint('magazine',p)):local;
 const gaps={guard:Infinity,trigger:Infinity,body:Infinity,pad:Infinity,rest:Infinity,
  thumbBody:Infinity,thumbGuard:Infinity,thumbTrim:Infinity};
 if(parts.front)gaps.front=Infinity;
 if(id==='launcher')gaps.thumbTube=gaps.tube=Infinity;
 if(id==='revolver')gaps.thumbDrum=gaps.drum=Infinity;
 const offset=R.ids.index2R*16;
 const tip=point(R.transform(q.matrices.subarray(offset,offset+16),R.fingers.R.find(f=>f.name==='index').tip));
 for(const {p,j,w,pad} of index.values()){
  const v=point(D.DualQuaternion.transform(dq,p,j,w)),u=local(v);
  if(id==='launcher')gaps.tube=Math.min(gaps.tube,tubeGap(u));
  if(id==='revolver')gaps.drum=Math.min(gaps.drum,drumGap(u));
  const trigger=shapeSDF(u,parts.trigger),guard=shapeSDF(u,parts.guard);
  if(pad){gaps.pad=Math.min(gaps.pad,trigger);gaps.rest=Math.min(gaps.rest,guard);}
  gaps.trigger=Math.min(gaps.trigger,trigger);
  gaps.guard=Math.min(gaps.guard,guard);
  gaps.body=Math.min(gaps.body,shapeSDF(u,parts.body));
  if(parts.front)gaps.front=Math.min(gaps.front,shapeSDF(front===local?u:front(v),parts.front));
 }
 for(const {p,j,w} of thumb.values()){
  const u=local(point(D.DualQuaternion.transform(dq,p,j,w)));
  gaps.thumbBody=Math.min(gaps.thumbBody,shapeSDF(u,parts.body));
  gaps.thumbGuard=Math.min(gaps.thumbGuard,shapeSDF(u,parts.guard));
  gaps.thumbTrim=Math.min(gaps.thumbTrim,shapeSDF(u,parts.trim));
  if(id==='launcher')gaps.thumbTube=Math.min(gaps.thumbTube,tubeGap(u));
  if(id==='revolver')gaps.thumbDrum=Math.min(gaps.thumbDrum,drumGap(u));
 }
 assert.ok(Object.values(gaps).every(Number.isFinite));
 return {tick,id,speed:actor.motion.speed,tip:local(tip),world:tip,...gaps};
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
 function advance(aim=true,fire=false){
  const yaw=Math.min(++t*.006,Math.PI/3);
  const direction=[Math.sin(yaw)*Math.cos(pitch),Math.sin(pitch),Math.cos(yaw)*Math.cos(pitch)];
  s.step(1/60,{throttle:.8,lookYaw:yaw,crouch:!!crouch,aim,fire,aimRay:{origin:[p.x,1.6,p.z],direction}});
 }
 function pose(){
  const track=n=>tracker.update('player',n,s.time,false);
  const player=track(p),mount=D.WeaponHandling.present(s,player);
  const actor=track(D.WeaponHandling.actor(player,mount,e));
  const look=D.Appearance.actorLook(actor,true,s);
  const q=R.pose({...actor,neckDrop:D.CharacterFit.drop(look.neckLength)},s.time);
  assert.equal(q.scale,1);
  if(t>=30)assert.ok(!actor.motion.reset&&actor.motion.speed>.5);
  return {player,mount,actor,q};
 }
 for(let i=0;i<30;i++){advance();pose();}
 return {s,advance,pose};
}

function route(id,crouch,action,to,back){
 const {s,advance,pose}=walk(id,crouch),e=s.equipment,rows=[];
 if(action==='fire'){
  const start=e.ammo[id].loaded;
  for(let t=0;t<=60;t++){
   if(t)advance(true,t<=30);
   const row=measure(pose(),t);
   assert.equal(row.id,id);
   row.pressed=e.handling.triggerWeight>=.99;
   if(t)row.step=1000*Math.hypot(...sub(row.tip,rows.at(-1).tip));
   rows.push(row);
  }
  assert.ok(e.shotSerial>0&&start-e.ammo[id].loaded===e.shotSerial);
  assert.ok(rows.some(r=>r.pressed)&&e.handling.triggerWeight<.001);
 }else{
  const firing=action==='quick';
  if(firing){
   for(let i=0;i<14;i++){advance(true,true);pose();}
   assert.ok(e.shotSerial>0&&e.handling.triggerWeight>.99);
  }else{
   e.ammo[id].loaded--;
   assert.ok(s.reloadWeapon());
  }
  const ammo=JSON.stringify(e.ammo),duration=D.Equipment.get(id).reload;
  if(action==='reload'){
   for(let t=0;t<=240;t++){
    if(t)advance();
    rows.push(measure(pose(),t));
    if(!e.reloading)break;
   }
   assert.ok(!e.reloading&&e.ammo[id].loaded===D.Equipment.get(id).mag);
  }else{
   let before=pose();
   if(!firing){
    for(let t=0;t<240&&1-e.reloading/duration<.52;t++){advance();before=pose();}
    assert.ok(e.reloading&&1-e.reloading/duration>=.52);
   }
   let prior=measure(before,-1);
   assert.ok(s.equipWeapon(to,before.player,before.mount));
   for(let t=0;t<=75;t++){
    if(t)advance(false);
    let now=pose();
    if(t===back){
     prior=measure(now,t);
     assert.ok(now.mount.handoff&&s.equipWeapon(id,now.player,now.mount));
     now=pose();
    }
    const row=measure(now,t);
    if(t===0||t===back){
     row.jump=1000*Math.hypot(...sub(row.world,prior.world));
     row.animated=!!now.mount.handoff;
    }
    assert.ok(row.id===id||row.id===to);
    rows.push(row);
    if(!now.mount.handoff)break;
   }
   assert.equal(rows.at(-1).id,back?id:to);
   assert.ok(!e.reloading&&!e.handling.handoff);
   assert.equal(JSON.stringify(e.ammo),ammo);
  }
 }
 return {id,crouch,action,to,back,shots:e.shotSerial,rows};
}

function summary(rows,idle=false){
 const result={frames:rows.length};
 for(const name of surfaces){
  const measured=rows.filter(r=>Number.isFinite(r[name]));
  if(!measured.length)continue;
  const min=measured.reduce((a,b)=>a[name]<=b[name]?a:b);
  result[name]={frames:measured.length,inside:measured.filter(r=>r[name]<0).length,minMm:min[name]*1000,id:min.id,tick:min.tick};
 }
 for(const [name,flag] of [['animated',true],['instant',false]]){
  const changes=rows.filter(r=>r.animated===flag);
  if(changes.length)result[name]={count:changes.length,maxTipJumpMm:Math.max(...changes.map(r=>r.jump))};
 }
 result.thumbTrim.maxMm=1000*Math.max(...rows.map(r=>r.thumbTrim));
 const pressed=rows.filter(r=>r.pressed);
 if(idle){
  const gaps=rows.map(r=>1000*r.rest);
  result.rest={near:gaps.filter(d=>d>=0&&d<1.5).length,minMm:Math.min(...gaps),maxMm:Math.max(...gaps)};
 }
 if(pressed.length){
  for(const [name,frames] of [['pressed',pressed],['fifth',rows.filter(r=>r.tick===5)]]){
   const gaps=frames.map(r=>1000*r.pad);
   result[name]={frames:gaps.length,near:gaps.filter(d=>d>=0&&d<1.5).length,minMm:Math.min(...gaps),maxMm:Math.max(...gaps)};
  }
  result.maxTipStepMm=Math.max(...rows.map(r=>r.step||0));
 }
 return result;
}
function audit(){
 const routes=[];
 for(const id of items)for(const crouch of [0,1]){
  routes.push(route(id,crouch,'fire'));
  if(reloadItems.includes(id))routes.push(route(id,crouch,'reload'));
  if(ids.includes(id)){
   routes.push(route(id,crouch,'switch',id==='rifle'?'smg':'rifle'));
   if(!crouch&&['smg','rifle'].includes(id))routes.push(route(id,crouch,'switch','pistol'));
  }
 }
 for(const id of ['smg','rifle']){
  routes.push(route(id,0,'quick','pistol'),route('pistol',0,'quick',id));
  routes.push(route('pistol',0,'reverse',id),route(id,0,'reselect','pistol',12),route('pistol',0,'reselect',id,12));
 }
 routes.push(route('rifle',1,'quick','smg'),route('smg',1,'quick','rifle'));
 for(const id of ['rifle','pistol'])routes.push(route(id,0,'quick','revolver'),route('revolver',0,'quick',id));
 const all=routes.flatMap(r=>r.rows),groups={};
 for(const action of ['fire','reload','switch','reverse','reselect','quick']){
  const rows=routes.filter(r=>r.action===action).flatMap(r=>r.rows);
  const idle=action!=='quick'&&action!=='fire';
  groups[action]=summary(rows,idle);
  if(action==='fire'||action==='reload'){
   groups[action].detachable=summary(rows.filter(r=>ids.includes(r.id)),idle);
   for(const id of ['pistol','revolver'])groups[action][id]=summary(rows.filter(r=>r.id===id),idle);
  }
  if(action==='switch'||action==='reverse')groups[action].visiblePistol=summary(rows.filter(r=>r.id==='pistol'),idle);
 }
 assert.equal(source.handling,sha('weapon-handling'));
 assert.equal(source.geometry,sha('equipment-geometry'));
 return {...source,hz:60,minSpeedMps:Math.min(...all.map(r=>r.speed)),vertices:index.size,thumbVertices:thumb.size,frames:all.length,groups,
  routes:routes.map(({rows,...info})=>{
   const inside={};
   for(const name of surfaces)if(rows.some(r=>name in r))inside[name]=rows.filter(r=>r[name]<0).length;
   return {...info,frames:rows.length,inside};
  })};
}
// Additional controls. Sample the actual polygonal drum against the whole
// support hand at known reload phases, separately from the 60 Hz walks.
function support(crouch){
 const {s,pose}=walk('revolver',crouch);
 s.equipment.ammo.revolver.loaded--;
 assert.ok(s.reloadWeapon()&&left.size>4000);
 const duration=s.equipment.reloading;
 return [0,13,24,40,52,72,84,94,100].map(percent=>{
  s.equipment.reloading=duration*(1-percent/100);
  if(percent===100)s.equipment.reloadId=null;
  const {dq,point,local}=coordinates(pose());
  let minMm=Infinity,inside=0,nearest,guardBone;
  let thumbMm=Infinity,indexTipMm=Infinity,guardMm=Infinity,bodyMm=Infinity;
  for(const {p,j,w,bone} of left.values()){
   const u=local(point(D.DualQuaternion.transform(dq,p,j,w))),d=1000*drumGap(u);
   if(bone.startsWith('thumb'))thumbMm=Math.min(thumbMm,d);
   if(bone==='index2L')indexTipMm=Math.min(indexTipMm,d);
   const guard=1000*shapeSDF(u,geometry.revolver.guard);
   if(guard<guardMm){guardMm=guard;guardBone=bone;}
   bodyMm=Math.min(bodyMm,1000*shapeSDF(u,geometry.revolver.body));
   if(d<0)inside++;
   if(d<minMm){minMm=d;nearest=bone;}
  }
  assert.ok([minMm,guardMm,bodyMm,thumbMm,indexTipMm].every(Number.isFinite));
  return {crouch,percent,inside,minMm,nearest,thumbMm,indexTipMm,guardMm,guardBone,bodyMm};
 });
}
function taps(){
 const {s,advance,pose}=walk('rifle',0),clicks=[];
 for(let held=1;held<=5;held++){
  const shots=s.equipment.shots;
  let nearest=Infinity,step=0,peak=0,minGuard=Infinity,minBox=Infinity;
  for(let t=0;t<=38;t++){
   if(t)advance(true,t<=held);
   const r=measure(pose(),t);
   peak=Math.max(peak,s.equipment.handling.triggerWeight);
   if(r.pad<nearest){nearest=r.pad;step=t;}
   minGuard=Math.min(minGuard,r.guard);
   minBox=Math.min(minBox,r.front);
  }
  assert.equal(s.equipment.shots-shots,1);
  clicks.push({held,peak,step,padMm:1000*nearest,guardMm:1000*minGuard,boxMm:1000*minBox});
 }
 return {...source,clicks,leftVertices:left.size,drumSupport:[...support(0),...support(1)]};
}
console.log(JSON.stringify(process.argv.includes('--tap')?taps():audit(),(_,v)=>typeof v==='number'?+v.toFixed(5):v,2));
