'use strict';
// Emit bind topology once, then tightly packed XYZ samples to verificar.py.
// Resolve the rig, clothing and test fixtures in the tree under test.
const fs = require('node:fs');
const vm = require('node:vm');
const {createHash} = require('node:crypto');
const {Readable} = require('node:stream');
const {D, R, scene} = require(process.cwd() + '/tests/helpers/sidearm_sight.cjs');
D.Renderer = class {};
for (const name of ['garment-fit', 'realism-renderer', 'player-outfit-data', 'jacket-fit']) {
  vm.runInThisContext(fs.readFileSync('src/' + name + '.js', 'utf8'));
}
const sim = scene('pistol'), tracker = new D.MotionTracker(144);
const sha256 = bytes => createHash('sha256').update(bytes).digest('hex');
const request = JSON.parse(process.argv[2]);
const prop = D.EquipmentGeometry.build('pistol').find(p => p.role === 'magazine');
const propFaces = [], propPoints = [];
for (let j = 0; j < prop.data.length; j += 24) {
  propFaces.push([j/8, j/8+1, j/8+2]);
  for (let i = j; i < j+24; i += 8) propPoints.push(prop.data.slice(i, i+3));
}

function pose(look, crouch, aimWeight, phase) {
  sim.time = 1.25;
  Object.assign(sim.player, {x:4, z:36, yaw:0, y:0, vy:0, vx:0, vz:0, car:null,
    moveSpeed:0, walk:0, crouch, sprintBlend:0, seatBlend:0, seated:false, health:100});
  sim.appearance = {...look};
  sim.equipment = D.Equipment.initial();
  sim.equipWeapon('pistol');
  const e = sim.equipment;
  Object.assign(e, {aimWeight, aiming:false, pitch:request.pitch,
    reloading:(1 - phase / 100) * D.Equipment.get('pistol').reload,
    reloadId:phase === 100 ? null : 'pistol'});
  e.handling.ready = 1;
  e.handling.kick = 0;
  tracker.clear();
  const track = n => tracker.update('player', n, sim.time, false);
  const player = track(sim.player);
  const mount = D.WeaponHandling.present(sim, player);
  const actor = track(D.WeaponHandling.actor(player, mount, e));
  const neckDrop = D.CharacterFit.drop(look.neckLength);
  const {matrices, rootY, scale} = R.pose({...actor, neckDrop}, sim.time);
  // The staged player faces +Z. Put the actual drawn part in the local frame.
  const magazine = new Float32Array(propPoints.length * 3);
  propPoints.forEach((p, i) => {
    const [x, y, z] = mount.partPoint('magazine', p);
    magazine.set([(x-actor.x)/scale, (y-rootY)/scale, (z-actor.z)/scale], 3*i);
  });
  return {hash:sha256(matrices), magazine:Buffer.from(magazine.buffer), dq:D.DualQuaternion.pack(matrices),
    controls:D.JacketFit.pose(matrices, look.build)};
}

function garment(name, urban) {
  if (urban) {
    const part = D.PlayerOutfitData.parts.find(p => p.name === name);
    const data = D.PlayerOutfitData.decode(part);
    if (name === 'jacket') D.JacketFit.fit(data);
    if (name === 'shirt') D.JacketFit.frontSeam(data);
    if (name === 'jeans') D.GarmentFit.jeans(data, true);
    return data;
  }
  const data = D.Realism.decode(D.HeroAsset.parts.find(p => p.name === name));
  if (name === 'pants') {
    D.GarmentFit.jeans(data, false);
    D.GarmentFit.knees(data);
    D.GarmentFit.lining(data);
  }
  D.GarmentFit.hem(data, name);
  return data;
}

function panel(data, side) {
  const vertices = [], ids = new Map(), faces = [];
  for (let i = 0; i < data.length; i += 48) {
    const corners = [i, i+16, i+32];
    if (side) {
      if (Math.sign(data[i]) !== side) continue;
    } else {
      // Exclude sleeves (including the fitted trim stored in pants) and
      // lower legs. The shader's relief and knee folds are zero here.
      if (corners.some(j => Math.abs(data[j]) >= .166 || data[j+1] <= .67)) continue;
    }
    const face = corners.map(j => {
      const p = data.subarray(j, j+3);
      const bones = data.subarray(j+8, j+12), weights = data.subarray(j+12, j+16);
      const key = [...p, ...bones, ...weights].join();
      if (!ids.has(key)) {
        ids.set(key, vertices.length);
        vertices.push({p, bones, weights});
      }
      return ids.get(key);
    });
    if (new Set(face).size === 3) faces.push(face);
  }
  return {faces, vertices, count:vertices.length};
}

function shape(mesh, look, material) {
  const neckDrop = D.CharacterFit.drop(look.neckLength);
  return mesh.vertices.map(({p, bones, weights}) => {
    let bind = D.Appearance.shapePoint(Array.from(p), material, look.build, look.face, look.neck);
    if (material === 54) bind = D.JacketFit.flex(bind, bones, weights, look.build, 0);
    return {p, bones, weights, bind:D.CharacterFit.point(bind, neckDrop), flex:material === 54};
  });
}

function positions(vertices, q) {
  const frame = new Float32Array(3 * vertices.length);
  vertices.forEach(({p, bind, bones, weights, flex}, i) => {
    let v = D.DualQuaternion.transform(q.dq, bind || p, bones, weights);
    if (flex) v = D.JacketFit.motion(q.controls, v, p, bones, weights);
    frame.set(v, 3*i);
  });
  return Buffer.from(frame.buffer);
}

function* frames() {
  const parts = {};
  for (const material of ['skin', 'nails']) {
    const data = D.Realism.decode(D.PlayerHands[material]);
    parts['L'+material] = panel(data, -1);
    parts['R'+material] = panel(data, 1);
  }
  const sets = [{jeans:56, jacket:54, shirt:55}, {pants:32, jacket:31}];
  sets.forEach((set, outfit) => {
    for (const name of Object.keys(set)) parts[outfit+name] = panel(garment(name, !outfit));
  });
  const topology = Object.fromEntries(Object.entries(parts).map(([k, m]) => [k, {count:m.count, faces:m.faces}]));
  topology.magazine = {count:propPoints.length, faces:propFaces};
  const header = {htmlSha256:sha256(fs.readFileSync('index.html')),
    handlingSha256:sha256(fs.readFileSync('src/weapon-handling.js')), topology};
  yield Buffer.from(JSON.stringify(header)+'\n');
  for (const {preset, outfit, build} of request.profiles) {
    const look = {...D.Appearance.presets.find(p => p.id === preset).look, outfit, build};
    if (!D.Appearance.valid(look)) throw new Error('Invalid profile');
    const hand = ['Lskin', 'Lnails', 'Rskin', 'Rnails'].map(k => parts[k].vertices);
    const clothes = Object.entries(sets[outfit]).map(([k, m]) => shape(parts[outfit+k], look, m));
    const seen = new Set();
    for (const crouch of request.stances) for (const aim of request.aims) for (const phase of request.phases) {
      const q = pose(look, crouch, aim, phase);
      yield Buffer.from(q.hash, 'hex');
      yield q.magazine;
      const key = q.hash + sha256(q.magazine);
      if (seen.has(key)) continue;
      seen.add(key);
      for (const vertices of [...hand, ...clothes]) yield positions(vertices, q);
    }
  }
}
Readable.from(frames()).pipe(process.stdout);
