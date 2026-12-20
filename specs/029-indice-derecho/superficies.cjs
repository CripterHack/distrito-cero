/* Actual LOD0 surfaces from the checkout under test. Reuse SPEC-026's cloth and skin. */
'use strict';
const assert = require('node:assert/strict');
const fs = require('node:fs');
const {Readable} = require('node:stream');
const {D,R,scene} = require(process.cwd()+'/tests/helpers/sidearm_sight.cjs');
const {garment, folds, mesh, shape, positions, sha256} = require('../026-contacto-manos/brazos.cjs');
const {profiles, cases} = JSON.parse(process.argv[2]);
const sim = scene('rifle'), tracker = new D.MotionTracker(4);

// Geometry.build groups by colour. Locate real boxes in the triangle stream
// by their bind centres, independently of material order and triangle offsets.
function locate(body) {
  const slots = {receiver:[0,0,80],trigger:[0,-55,52],guard:[0,-86,66],
    high:[32,-75,-16],mid:[32,-108,-16],low:[32,-141,-16],well:[0,-135,120]};
  const boxes = {};
  for (let start=0;start+36<=body.length;start+=3) {
    const slice = body.slice(start,start+36);
    const axes = [0,1,2].map(i=>new Set(slice.map(p=>p[i])));
    if (axes.some(a=>a.size!==2)) continue;
    const center = axes.map(a=>500*(Math.min(...a)+Math.max(...a)));
    for (const [name,p] of Object.entries(slots)) {
      if (center.every((x,i)=>Math.abs(x-p[i])<4)) {
        assert.equal(boxes[name],undefined);
        assert.equal(new Set(slice.map(p=>p.join())).size,8);
        boxes[name] = start/3;
      }
    }
    start+=33;
  }
  return boxes;
}

const props = {}, equipment = {};
for (const id of new Set(cases.flatMap(s=>s.items))) {
  const parts = props[id] = {body:[],grip:[],magazine:[]};
  for (const {role,data} of D.EquipmentGeometry.build(id)) {
    for (let i=0;i<data.length;i+=8) parts[role].push(data.slice(i,i+3));
  }
  const boxes = locate(parts.body);
  for (const key of ['receiver','trigger','guard','high','mid','low']) assert.ok(key in boxes,key);
  assert.equal(parts.magazine.length,'well' in boxes || id==='revolver' ? 0 : 36);
  let drum;
  if (id==='revolver') {
    // The two cap centres share X and Y. Both stay at their own end of the drum.
    const start = parts.body.findIndex((p,i)=> i%3===0 && p[0]===0 && Math.abs(p[2]-.125)<1e-6);
    assert.ok(start>=6);
    drum=(start-6)/3;
  }
  const sizes = Object.fromEntries(Object.entries(parts).map(([k,v])=>[k,v.length/3]));
  equipment[id] = {sizes,boxes,drum};
}

function pose(look,id,{crouch,aim,pitch,pressure},value) {
  sim.time = 1.25;
  Object.assign(sim.player,{x:4,z:36,yaw:0,y:0,vy:0,vx:0,vz:0,car:null,
    moveSpeed:0,walk:0,crouch,sprintBlend:0,seatBlend:0,seated:false,health:100});
  sim.appearance = {...look};
  sim.equipment = D.Equipment.initial();
  assert.ok(sim.equipWeapon(id));
  const e = sim.equipment;
  if (!pressure) {
    e.ammo[id].loaded--;
    assert.ok(sim.reloadWeapon());
    e.reloading *= 1-value/100;
    if (value===100) e.reloadId=null;
  }
  Object.assign(e,{aimWeight:aim,aiming:false,pitch});
  Object.assign(e.handling,{ready:1,kick:0,rifleAim:aim,longarmAim:aim,triggerWeight:pressure?value:0});
  tracker.clear();
  const track = n=>tracker.update('player',n,sim.time,false);
  const player = track(sim.player), mount = D.WeaponHandling.present(sim,player);
  assert.equal(mount.aim,aim);
  const actor = track(D.WeaponHandling.actor(player,mount,e));
  const {matrices,rootY,scale} = R.pose({...actor,neckDrop:D.CharacterFit.drop(look.neckLength)},sim.time);
  assert.equal(scale,1);
  const points = [];
  for (const [role,vertices] of Object.entries(props[id])) for (const p of vertices) {
    const [x,y,z] = mount.partPoint(role,p);
    points.push(x-actor.x,y-rootY,z-actor.z);
  }
  // Compare all 43 transforms outside the two target digits, including both arms.
  const other = matrices.slice();
  for (const name of ['index0R','index1R','index2R','thumb0R','thumb1R','thumb2R']) {
    const i = R.ids[name];
    assert.ok(Number.isInteger(i));
    other.fill(0,16*i,16*i+16);
  }
  return {hash:sha256(matrices),other:sha256(other),points:Buffer.from(Float32Array.from(points).buffer),
    dq:D.DualQuaternion.pack(matrices),controls:D.JacketFit.pose(matrices,look.build)};
}

function* stream() {
  const parts = [], topology = {};
  for (const [part,mat] of [['skin',0],['nails',0],['face',40],['jacket',54],
                           ['shirt',55],['jeans',56],['jacket',31],['pants',32]]) {
    const data = mat===0 ? D.Realism.decode(D.PlayerHands[part]) :
      mat===40 ? D.Realism.decode(D.HeroAsset.parts.find(p=>p.name==='face')) : garment(part,mat>50);
    if (mat===40) D.Realism.fitFace(data);
    if (mat===31) folds(data);
    const m = mesh(data);
    parts.push({...m,mat});
    const h = topology[mat+part] = {f:m.faces,v:m.vertices.map(v=>[v.p[0],v.p[1],v.arm,+v.lining])};
    if (mat===0) h.labels = m.vertices.map(({bones,weights}) =>
      R.bones[bones[weights.indexOf(Math.max(...weights))]][0]);
  }
  yield Buffer.from(JSON.stringify({
    version:JSON.parse(fs.readFileSync('version.json','utf8')).version,
    handlingSha256:sha256(fs.readFileSync('src/weapon-handling.js')),
    geometrySha256:sha256(fs.readFileSync('src/equipment-geometry.js')),topology,equipment
  })+'\n');
  for (const [preset,build,outfit] of profiles) {
    const look = {...D.Appearance.presets.find(p=>p.id===preset).look,build,outfit};
    assert.ok(D.Appearance.valid(look));
    const prepared = parts.filter(({mat})=>mat===0 || mat===40 || (mat<50)===!!outfit)
      .map(m=>m.mat===0 ? m.vertices : shape(m,look,m.mat));
    for (const stance of cases) for (const id of stance.items) {
      const cache = new Map();
      for (const value of stance.phases) {
        const q = pose(look,id,stance,value);
        yield Buffer.from(q.other,'hex');
        yield q.points;
        if (!cache.has(q.hash)) cache.set(q.hash,prepared.map(v=>positions(v,q)));
        yield* cache.get(q.hash);
      }
    }
  }
}
Readable.from(stream()).pipe(process.stdout);
