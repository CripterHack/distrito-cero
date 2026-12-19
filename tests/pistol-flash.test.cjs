'use strict';
const test=require('node:test'),assert=require('node:assert/strict');
const {D,scene}=require('./helpers/sidearm_sight.cjs');
require('node:vm').runInThisContext(require('node:fs').readFileSync('src/renderer.js','utf8'));
D.Renderer.prototype.renderReactive=()=>{};
require('node:vm').runInThisContext(require('node:fs').readFileSync('src/equipment-renderer.js','utf8'));

// Exercise both production draw paths in their actual order. Record their inputs
// before instancing so no DOM or graphics driver is required.
function renderer(){
 const r=Object.create(D.EquipmentRenderer.prototype);
 r.equipmentMeshes=new Map();
 r.segment=(from,to)=>r.lines.push({from,to});
 return (sim,lift=0)=>{
  const before=JSON.stringify([sim.equipment,sim.weaponEffects,sim.weaponMarks]);
  r.dynamic={sphere:[],body:[],box:[]};r.lines=[];
  const mount=D.WeaponHandling.present(sim);
  r.playerSurfaceFrame={lift};
  r.drawEquipment(sim,mount);
  r.playerSurfaceFrame=null;
  r.renderReactive(sim);
  assert.equal(JSON.stringify([sim.equipment,sim.weaponEffects,sim.weaponMarks]),before);
  return {mount,lines:r.lines,flash:r.dynamic.sphere.length?r.dynamic.sphere.slice(0,3):null};
 };
}
function shot(wall=Infinity,id='pistol',aimWeight=0){
 const s=scene(id);
 s.equipment.aimWeight=aimWeight;
 D.WeaponHandling.beginEquip(s).ready=1;
 s.world.nearby=()=>Number.isFinite(wall)?[{x:0,z:wall+.025,w:4,d:.05,h:4}]:[];
 const ammo=s.equipment.ammo[id].loaded;
 assert.ok(s.fireWeapon(D.Equipment.get(id)));
 assert.equal(s.equipment.ammo[id].loaded,ammo-1);
 return s;
}

test('pistol flash and trace meet at the visible muzzle without moving the simulated hit',()=>{
 for(const aim of [0,.2,1]){
  const s=shot(6,'pistol',aim),trace=s.weaponEffects.find(f=>f.kind==='trace');
  const {mount,flash,lines}=renderer()(s);
  if(aim===0)assert.ok(Math.abs(trace.from[2]-.5174006981089101)<1e-7);
  assert.deepEqual(flash,mount.muzzle);
  assert.deepEqual(lines,[{from:flash,to:trace.to}]);
  assert.ok(Math.abs(trace.to[2]-6)<1e-7);
 }
});
test('pistol effects stay behind walls before or beyond the simulation origin',()=>{
 for(const z of [.35,.58]){
  const s=shot(z),{flash,lines}=renderer()(s);
  assert.ok(Math.abs(s.weaponMarks[0].point[2]-z)<1e-7);
  assert.equal(flash,null);
  assert.deepEqual(lines,[]);
 }
});
test('a fading pistol trace stays at the shot after movement and a swap',()=>{
 const draw=renderer(),s=shot(),atShot=draw(s);
 assert.equal(atShot.lines.length,1);
 assert.deepEqual(atShot.lines[0].from,atShot.flash);
 s.time+=.06;s.player.x+=.4;s.player.yaw=.4;s.equipmentStep(.06);
 const next=draw(s);
 assert.equal(next.flash,null);
 assert.deepEqual(next.lines,atShot.lines);
 s.equipWeapon('rifle');
 assert.deepEqual(draw(s).lines,atShot.lines);
 const other=shot(.58);
 assert.deepEqual(draw(other).lines,[],'another simulation reuses the same shot counter');
});
test('other weapon effects retain their original endpoints',()=>{
 const s=shot(8,'revolver'),trace=s.weaponEffects.find(f=>f.kind==='trace');
 const {flash,lines,mount}=renderer()(s);
 assert.deepEqual(flash,mount.muzzle);
 assert.deepEqual(lines,[{from:trace.from,to:trace.to}]);
});

test('a moving muzzle stays aligned during the flash on raised street surfaces',()=>{
 const s=shot(),draw=renderer();
 for(const lift of [.05,.11]){
  const {mount,flash,lines}=draw(s,lift);
  const [x,y,z]=mount.muzzle;
  assert.deepEqual(flash,[x,y+lift,z]);
  assert.deepEqual(lines[0].from,flash);
  s.time+=1/60;s.player.x+=.015;s.equipmentStep(1/60);
 }
});
