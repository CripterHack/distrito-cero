/* Stream LOD0 reload poses. Load the rig and game from the tree under test. */
'use strict';
const assert = require('node:assert/strict');
const fs = require('node:fs');
const {Readable} = require('node:stream');
const {D, R, scene} = require(process.cwd() + '/tests/helpers/sidearm_sight.cjs');
const {garment, folds, mesh, shape, positions, sha256} = require('../026-contacto-manos/brazos.cjs');
const sim = scene('rifle'), tracker = new D.MotionTracker(4);
const {profiles, items, cases} = JSON.parse(process.argv[2]);

const equipment = {}, meshes = {};
for (const id of items) {
  const parts = D.EquipmentGeometry.build(id), counts = {};
  meshes[id] = ['magazine','grip','body'].flatMap(role => parts.filter(p => p.role===role));
  assert.equal(meshes[id].length, parts.length);
  for (const p of parts) counts[p.role] = (counts[p.role]||0) + p.data.length/24;
  assert.equal(counts.magazine, 12);
  equipment[id] = counts;
}

function pose(look, id, {crouch, aim, pitch}, phase) {
  sim.time = 1.25;
  Object.assign(sim.player, {x:4, z:36, yaw:0, y:0, vy:0, vx:0, vz:0, car:null,
    moveSpeed:0, walk:0, crouch, sprintBlend:0, seatBlend:0, seated:false, health:100});
  sim.appearance = {...look};
  sim.equipment = D.Equipment.initial();
  assert.ok(sim.equipWeapon(id));
  const e = sim.equipment;
  e.ammo[id].loaded--;
  assert.ok(sim.reloadWeapon());
  Object.assign(e, {aimWeight:aim, aiming:false, pitch, reloading:e.reloading*(1-phase/100)});
  if (phase===100) e.reloadId = null;
  // Set both smoothed channels so docked and undocked props use the same aim weight.
  Object.assign(e.handling, {ready:1, kick:0, rifleAim:aim, longarmAim:aim});
  tracker.clear();
  const track = n => tracker.update('player', n, sim.time, false);
  const player = track(sim.player);
  const mount = D.WeaponHandling.present(sim, player);
  assert.equal(mount.aim, aim);
  const actor = track(D.WeaponHandling.actor(player, mount, e));
  const neckDrop = D.CharacterFit.drop(look.neckLength);
  const {matrices, rootY, scale} = R.pose({...actor, neckDrop}, sim.time);
  assert.equal(scale, 1);
  // Shoulder, elbow, wrist and centre of palm in the same frame on each side.
  const points = [];
  for (const side of ['L','R']) {
    function point(name, bind) {
      const i = R.ids[name+side];
      return R.transform(matrices.subarray(16*i,16*i+16), bind || R.bones[i][2]);
    }
    points.push(...point('upperArm'), ...point('forearm'), ...point('hand'),
      ...point('hand',[side==='L'?-.2637:.2637,.827,.006]));
  }
  // Use the actual moving triangles, including the magazine rotation.
  for (const part of meshes[id]) for (let i=0;i<part.data.length;i+=8) {
    const [x,y,z] = mount.partPoint(part.role, part.data.slice(i,i+3));
    points.push(x-actor.x, y-rootY, z-actor.z);
  }
  return {hash:sha256(matrices), points:Buffer.from(Float32Array.from(points).buffer),
    dq:D.DualQuaternion.pack(matrices), controls:D.JacketFit.pose(matrices,look.build)};
}

function* stream() {
  const parts = {}, topology = {};
  for (const [part,mat] of [['skin',0],['nails',0],['face',40],['jacket',54],
                           ['shirt',55],['jeans',56],['jacket',31],['pants',32]]) {
    const data = mat===0 ? D.Realism.decode(D.PlayerHands[part]) :
      mat===40 ? D.Realism.decode(D.HeroAsset.parts.find(p=>p.name==='face')) : garment(part,mat>50);
    if (mat===40) D.Realism.fitFace(data);
    if (mat===31) folds(data);
    const m = mesh(data);
    parts[mat+part] = {...m,mat};
    const h = topology[mat+part] = {f:m.faces, v:m.vertices.map(v=>[v.p[0],v.p[1],v.arm,+v.lining])};
    if (mat===0) h.labels = m.vertices.map(({bones,weights}) =>
      R.bones[bones[weights.indexOf(Math.max(...weights))]][0]);
  }
  yield Buffer.from(JSON.stringify({
    version:JSON.parse(fs.readFileSync('version.json','utf8')).version,
    handlingSha256:sha256(fs.readFileSync('src/weapon-handling.js')),
    geometrySha256:sha256(fs.readFileSync('src/equipment-geometry.js')), topology, equipment
  })+'\n');
  for (const [preset,build,outfit] of profiles) {
    const look = {...D.Appearance.presets.find(p=>p.id===preset).look,build,outfit};
    assert.ok(D.Appearance.valid(look));
    const prepared = [];
    for (const m of Object.values(parts)) {
      if (m.mat!==0 && m.mat!==40 && (m.mat<50)!==!!outfit) continue;
      prepared.push(m.mat===0 ? m.vertices : shape(m,look,m.mat));
    }
    // Identical armatures within this profile also have identical DQ and cloth controls.
    const surfaces = new Map();
    for (const id of items) for (const stance of cases) for (const phase of stance.phases) {
      const sample = pose(look, id, stance, phase);
      yield Buffer.from(sample.hash,'hex');
      yield sample.points;
      if (!surfaces.has(sample.hash)) surfaces.set(sample.hash, prepared.map(v=>positions(v,sample)));
      yield* surfaces.get(sample.hash);
    }
  }
}
Readable.from(stream()).pipe(process.stdout);
