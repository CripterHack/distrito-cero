/* Stream the decoded hand surfaces and the game's CPU dual-quaternion poses to
 * verificar.py. Resolve the QA helpers in the version being measured. */
'use strict';
const fs = require('node:fs');
const vm = require('node:vm');
const {createHash} = require('node:crypto');
const {D, R, scene} = require(process.cwd()+'/tests/helpers/sidearm_sight.cjs');
D.Renderer = class {};
vm.runInThisContext(fs.readFileSync('src/realism-renderer.js','utf8'));

const look = D.Appearance.presets.find(p=>p.id==='nomada').look;
function reload(sim, item, percent) {
  sim.appearance = {...look};
  sim.equipment = D.Equipment.initial();
  sim.equipWeapon(item);
  const e = sim.equipment;
  e.aimWeight = .2;
  e.handling.ready = 1;
  e.handling.rifleAim = e.aimWeight;
  e.reloadId = item;
  e.reloading = (1-percent/100)*D.Equipment.get(item).reload;
  const tracker = new D.MotionTracker(144);
  const track = n=>tracker.update('player',n,sim.time,false);
  const player = track(sim.player);
  const mount = D.WeaponHandling.present(sim,player);
  const actor = track(D.WeaponHandling.actor(player,mount,e));
  const neckDrop = D.CharacterFit.drop(look.neckLength);
  return D.DualQuaternion.pack(R.pose({...actor,neckDrop},sim.time).matrices);
}

// In .46 the nail plates were independent shells. In .47 both materials
// form a single surface. The .46 decoder includes the old wrist correction.
const parts = D.PlayerHands ? [D.PlayerHands.skin,D.PlayerHands.nails] :
  [D.HeroAsset.parts.find(p=>p.name==='skin')];
const decoded = parts.map(part=>D.Realism.decode(part));
function hand(side) {
  const vertices=[], ids=new Map(), faces=[];
  function corner(data,i) {
    // Keep variations in skin weights and normals across UV seams.
    const key=data.subarray(i,i+6).join()+','+data.subarray(i+8,i+16).join();
    if (!ids.has(key)) {
      ids.set(key,vertices.length);
      const p=data.slice(i,i+3), n=data.slice(i+3,i+6);
      vertices.push({p,n,j:data.slice(i+8,i+12),w:data.slice(i+12,i+16)});
    }
    return ids.get(key);
  }
  for (const data of decoded) for (let i=0;i<data.length;i+=48) {
    if (Math.sign(data[i])===side) faces.push([i,i+16,i+32].map(j=>corner(data,j)));
  }
  return {vertices,faces};
}

const hands=[hand(-1),hand(1)];
const {items, phases}=JSON.parse(process.argv[2]);
const samples=[];
for (const item of items) {
  const sim=scene(item);
  for (const pct of phases) samples.push(reload(sim,item,pct));
}
function digest(arrays) {
  const hash=createHash('sha256');
  for (const array of arrays) hash.update(array);
  return hash.digest('hex');
}
const header={
  version: JSON.parse(fs.readFileSync('version.json','utf8')).version,
  materials: parts.map(p=>p.name),
  meshSHA256: digest(decoded), paletteSHA256: digest(samples),
  hands: hands.map(h=>({count:h.vertices.length,faces:h.faces}))
};
process.stdout.write(JSON.stringify(header)+'\n');
// Vertex records contain XYZ and the rotated unit normal. Apply the same
// rigid transform to both ends of a vector to cancel its translation.
for (const dq of [null,...samples]) for (const {vertices} of hands) {
  const frame=new Float32Array(6*vertices.length);
  vertices.forEach(({p,n,j,w},i)=>{
    const point=dq ? D.DualQuaternion.transform(dq,p,j,w) : p;
    frame.set(point,6*i);
    if (dq) {
      const end=D.DualQuaternion.transform(dq,[p[0]+n[0],p[1]+n[1],p[2]+n[2]],j,w);
      for (let k=0;k<3;k++) frame[6*i+3+k]=end[k]-point[k];
    } else frame.set(n,6*i+3);
  });
  process.stdout.write(Buffer.from(frame.buffer));
}
