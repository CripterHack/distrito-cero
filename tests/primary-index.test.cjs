'use strict';
const test=require('node:test'),assert=require('node:assert/strict');
const {D,R,scene}=require('./helpers/sidearm_sight.cjs');
const {shapeSDF,shapes}=require('./helpers/finger_surfaces.cjs');
D.Renderer=class {};
require('node:vm').runInThisContext(require('node:fs').readFileSync(require.resolve('../src/realism-renderer.js'),'utf8'));

const points=new Map(),thumb=new Map(),support=new Map();
for(const part of [D.PlayerHands.skin,D.PlayerHands.nails]){
 const data=D.Realism.decode(part);
 for(let i=0;i<data.length;i+=16){
  const p=data.subarray(i,i+3),j=data.subarray(i+8,i+12),w=data.subarray(i+12,i+16);
  const bone=R.bones[j[w.indexOf(Math.max(...w))]][0];
  if(p[0]<0)support.set([...p,...j,...w].join(','),{p,j,w,bone});
  if(/^thumb[012]R$/.test(bone))thumb.set([...p,...j,...w].join(','),{p,j,w});
  if(/^index[012]R$/.test(bone))points.set([...p,...j,...w].join(','),{p,j,w,pad:part===D.PlayerHands.skin&&bone==='index2R'});
 }
}
const guard={kind:'box',p:[0,-.086,.066],s:[.059,.019,.11]};
const trigger={kind:'box',p:[0,-.055,.052],s:[.026,.065,.024]};
const items=['rifle','smg','sniper','gauss','emp','shotgun','launcher','pistol','revolver'];
const directions=[[1,0,0],[0,1,0],[0,0,1]];
// Only the index is measured. Use the displayed prop and the animated
// magazine frame even when the selected item is already different.
function measure(s){
 const m=D.WeaponHandling.present(s),id=m.displayItem;
 const q=R.pose(D.WeaponHandling.actor(s.player,m,s.equipment),s.time);
 const dq=D.DualQuaternion.pack(q.matrices),axes=directions.map(m.direction);
 const sidearm=id==='pistol'||id==='revolver',radius=id==='gauss'||id==='emp'?.075:.05;
 const body={kind:'box',p:[0,0,.08],s:sidearm?[.061,.07,.23]:[2*radius,.115,.31]};
 const moving=['rifle','smg','sniper','gauss','emp','pistol'].includes(id);
 const box=id==='pistol'?shapes.pistolMagazine:shapes.magazine;
 const origin=m.partPoint('magazine',[0,0,0]);
 const basis=directions.map(axis=>m.partPoint('magazine',axis).map((v,k)=>v-origin[k]));
 const gaps={guard:Infinity,trigger:Infinity,body:Infinity,box:Infinity,drum:Infinity};
 let rest=Infinity,pressed=Infinity;
 for(const {p,j,w,pad} of points.values()){
  const world=D.DualQuaternion.transform(dq,p,j,w);world[1]+=q.rootY;
  const delta=world.map((v,k)=>v-m.origin[k]),local=axes.map(axis=>D.dot(delta,axis));
  const a=shapeSDF(local,guard),b=shapeSDF(local,trigger);
  if(pad){rest=Math.min(rest,a);pressed=Math.min(pressed,b);}
  gaps.guard=Math.min(gaps.guard,a);gaps.trigger=Math.min(gaps.trigger,b);
  gaps.body=Math.min(gaps.body,shapeSDF(local,body));
  if(id==='revolver'){
   const [x,y,z]=local;
   gaps.drum=Math.min(gaps.drum,Math.max(Math.hypot(x,y)-.057,Math.abs(z-.08)-.045));
  }else if(moving){
   const offset=world.map((v,k)=>v-origin[k]);
   gaps.box=Math.min(gaps.box,shapeSDF(basis.map(axis=>D.dot(offset,axis)),box));
  }else gaps.box=Math.min(gaps.box,shapeSDF(local,box));
 }
 return {id,gaps,rest,pressed};
}
function clear(s,where){
 const v=measure(s);
 for(const [part,d] of Object.entries(v.gaps))assert.ok(d>.0003,`${v.id} ${where} ${part} ${d*1000} mm`);
 return v;
}

test('the right index rests outside the guard and keeps the long magazine clear during reload',()=>{
 for(const id of items){
  const s=scene(id);D.WeaponHandling.beginEquip(s).ready=1;
  const rest=measure(s);
  if(id==='rifle')assert.ok(rest.gaps.box>0,`index inside magazine by ${-rest.gaps.box*1000} mm`);
  assert.ok(rest.rest>.0003&&rest.rest<.0015&&rest.pressed>.01,id);
  s.equipment.ammo[id].loaded--;
  assert.ok(s.reloadWeapon());
  const duration=s.equipment.reloading;
  for(const phase of [.13,.32,.52,.84,.98]){
   s.equipment.reloading=duration*(1-phase);
   s.player.crouch=phase>.5?1:0;s.equipment.pitch=phase-.5;
   clear(s,'reload '+phase);
  }
 }
});
test('the right pad reaches the trigger without cutting through the prop along the arc',()=>{
 for(const id of items){
  const s=scene(id),h=D.WeaponHandling.beginEquip(s);h.ready=1;
  const count=id==='rifle'?100:10;
  for(let i=0;i<=count;i++){
   h.triggerWeight=i/count;
   const v=clear(s,'trigger '+h.triggerWeight);
   if(i===count)assert.ok(v.pressed<.0015,`${id}: pad ${v.pressed}`);
  }
 }
});
test('interrupting a press and reselecting the outgoing prop follows the same index path',()=>{
 for(const [from,to] of [['rifle','pistol'],['revolver','smg'],['sniper','rifle']]){
  const s=scene(from),h=D.WeaponHandling.beginEquip(s);h.ready=1;h.triggerWeight=1;
  for(const target of [to,from]){
   const before=D.WeaponHandling.present(s).grips.R;
   assert.ok(s.equipWeapon(target));
   const after=D.WeaponHandling.present(s).grips.R;
   assert.deepEqual(after.fingers.index,before.fingers.index);
   assert.equal(after.indexLift,before.indexLift);
   const change=s.equipment.handling.handoff;
   assert.ok(change);
   for(let step=0;step<=(target===from?20:9);step++){
    change.age=change.duration*step/20;
    clear(s,'handoff '+step);
   }
  }
 }
});
test('the revolver drum leaves the common index path clear beneath the receiver',()=>{
 const tube=D.EquipmentGeometry.build('revolver').find(p=>p.material===3&&Math.abs(p.color[0]-.43)<.001);
 const heights=[];
 for(let i=0;i<tube.data.length;i+=8){
  const [x,y,z]=tube.data.subarray(i,i+3);
  if((Math.abs(z-.035)<1e-6||Math.abs(z-.125)<1e-6)&&Math.abs(x)<1e-6)heights.push(y);
 }
 assert.ok(Math.abs(Math.min(...heights)+.057)<1e-6&&Math.abs(Math.max(...heights)-.057)<1e-6);
});

test('the distal pad makes contact during a short live press and clears the trigger on release',()=>{
 const s=scene('rifle');
 D.WeaponHandling.beginEquip(s).ready=1;
 const tick=fire=>{s.time+=1/60;s.equipmentStep(1/60,{aim:true,fire,firePressed:fire&&!s.equipment.shots});};
 for(let i=0;i<5;i++)tick(true);
 assert.ok(s.equipment.shots>0);
 const active=clear(s,'live press');
 assert.ok(active.pressed<.0015,`pad gap ${active.pressed*1000} mm`);
 for(let i=0;i<25;i++)tick(false);
 assert.ok(clear(s,'release').rest<.0015);
});

test('the right thumb clears the wide receiver and lies alongside the upper grip trim',()=>{
 const s=scene('gauss'),m=D.Equipment.mount(s);
 const q=R.pose(D.WeaponHandling.actor(s.player,m,s.equipment),s.time);
 const dq=D.DualQuaternion.pack(q.matrices),axes=directions.map(m.direction);
 const body={kind:'box',p:[0,0,.08],s:[.15,.115,.31]};
 const trim={kind:'box',p:[.032,-.075,-.016],s:[.006,.007,.064]};
 const gap={body:Infinity,guard:Infinity,trim:Infinity};
 for(const {p,j,w} of thumb.values()){
  const v=D.DualQuaternion.transform(dq,p,j,w);v[1]+=q.rootY;
  const offset=v.map((x,k)=>x-m.origin[k]),local=axes.map(axis=>D.dot(offset,axis));
  gap.body=Math.min(gap.body,shapeSDF(local,body));
  gap.guard=Math.min(gap.guard,shapeSDF(local,guard));
  gap.trim=Math.min(gap.trim,shapeSDF(local,trim));
 }
 assert.ok(gap.body>0&&gap.guard>0&&gap.trim>0&&gap.trim<.0015,JSON.stringify(gap));
});

test('a single simulation tick of input completes one press even after release at 30, 60 and 120 Hz',()=>{
 for(const hz of [30,60,120]){
  const s=scene('rifle'),e=s.equipment;
  D.WeaponHandling.beginEquip(s).ready=1;
  const loaded=e.ammo.rifle.loaded;
  let nearest=Infinity;
  for(let i=0;i<hz/2;i++){
   s.time+=1/hz;
   s.equipmentStep(1/hz,{aim:true,fire:i===0,firePressed:i===0});
   if(i/hz<.11)nearest=Math.min(nearest,clear(s,hz+' Hz '+i).pressed);
  }
  assert.equal(e.shots,1);
  assert.equal(e.ammo.rifle.loaded,loaded-1);
  assert.equal(e.trigger,false);
  assert.ok(nearest<.0015,`${hz} Hz gap after tap ${nearest*1000} mm`);
  assert.ok(clear(s,'rest').rest<.0015);
 }
});

// The visible drum is a capped 16-sided prism. The gap at the edge
// of a flat face differs from the distance to its circumscribed circle.
function drumGap([x,y,z]){
 const half=Math.PI/16,r=Math.hypot(x,y),a=Math.abs(Math.atan2(y,x))%(2*half)-half;
 const side=r*Math.cos(a)-.057*Math.cos(half),end=Math.abs(r*Math.sin(a))-.057*Math.sin(half);
 const wall=end>0?Math.hypot(side,end):side,cap=Math.abs(z-.08)-.045;
 return Math.hypot(Math.max(0,wall),Math.max(0,cap))+Math.min(0,Math.max(wall,cap));
}

test('the left index and thumb follow the raised revolver drum through the supported reload',()=>{
 const s=scene('revolver');
 D.WeaponHandling.beginEquip(s).ready=1;
 s.equipment.ammo.revolver.loaded--;
 assert.ok(s.reloadWeapon());
 const duration=s.equipment.reloading;
 for(const phase of [.52,.32,.72,.8]){
  s.equipment.reloading=duration*(1-phase);
  s.player.crouch=phase>.6?1:0;s.equipment.pitch=phase-.5;
  const m=D.WeaponHandling.present(s),axes=directions.map(m.direction);
  const q=R.pose(D.WeaponHandling.actor(s.player,m,s.equipment),s.time);
  const dq=D.DualQuaternion.pack(q.matrices);
  let all=Infinity,tip=Infinity,thumbGap=Infinity;
  for(const {p,j,w,bone} of support.values()){
   const v=D.DualQuaternion.transform(dq,p,j,w);v[1]+=q.rootY;
   const offset=v.map((x,k)=>x-m.origin[k]),local=axes.map(axis=>D.dot(offset,axis));
   const d=drumGap(local);
   all=Math.min(all,d,shapeSDF(local,guard),shapeSDF(local,trigger));
   if(bone==='index2L')tip=Math.min(tip,d);
   if(bone.startsWith('thumb'))thumbGap=Math.min(thumbGap,d);
  }
  assert.ok(all>0&&tip<.0015&&thumbGap<.0015,JSON.stringify({phase,all,tip,thumbGap}));
 }
 const before=D.WeaponHandling.present(s).grips.L;
 assert.ok(s.equipWeapon('rifle'));
 const after=D.WeaponHandling.present(s).grips.L;
 assert.deepEqual(after.fingers.index,before.fingers.index);
 assert.equal(after.indexLift,before.indexLift);
});

test('revolver reload keeps the palms forward of the chest in low guard and partial aim',()=>{
 const s=scene('revolver'),e=s.equipment;
 D.WeaponHandling.beginEquip(s).ready=1;
 e.ammo.revolver.loaded--;
 assert.ok(s.reloadWeapon());
 const duration=e.reloading;
 for(const aimWeight of [0,.5])for(const crouch of [0,1])for(const phase of [.13,.32,.52,.8]){
  s.player.crouch=crouch;
  Object.assign(e,{aimWeight,pitch:-.75,reloading:duration*(1-phase)});
  const m=D.WeaponHandling.present(s),actor=D.WeaponHandling.actor(s.player,m,e);
  const pose=R.pose(actor,s.time);
  for(const hand of ['L','R']){
   const {z}=R.palmPoint(pose,actor,hand);
   assert.ok(z>.23,JSON.stringify({aimWeight,crouch,phase,hand,z}));
  }
 }
});
