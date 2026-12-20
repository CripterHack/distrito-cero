// Desde la raíz del repositorio. Ambas series usan el mismo recorrido del índice.
// Para la referencia, sólo se reemplaza en memoria el perfil del pulgar derecho.
'use strict';
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const {D,R} = require(process.cwd() + '/tests/helpers/finger_surfaces.cjs');
D.Renderer = class {};
vm.runInThisContext(fs.readFileSync('src/realism-renderer.js', 'utf8'));

const faces = [], vertices = [], ids = new Map();
for (const part of [D.PlayerHands.skin, D.PlayerHands.nails]) {
  const data = D.Realism.decode(part);
  for (let base=0; base<data.length; base+=48) {
    if (data[base]<0) continue;
    faces.push([0,16,32].map(offset => {
      const i = base + offset;
      const p = data.slice(i,i+3), j = data.slice(i+8,i+12), w = data.slice(i+12,i+16);
      const key = [...p,...j,...w].join();
      if (!ids.has(key)) {
        ids.set(key,vertices.length);
        const dominant = R.bones[j[w.indexOf(Math.max(...w))]][0];
        const active = j.some((b,k) => R.bones[b][0].startsWith('thumb') && w[k]>0);
        vertices.push({p,j,w,dominant,active});
      }
      return ids.get(key);
    }));
  }
}

const mm = p => Array.from(p, v => v*1000);
const pieces = {};
// Un prisma dibujado por el motor ocupa doce triángulos consecutivos.
// Se identifica por su centro y dimensiones, con independencia del material.
const props = new Map();
function prop(id) {
  if (!props.has(id)) props.set(id,D.EquipmentGeometry.build(id));
  return props.get(id);
}
function readProp(id, label, centre, size) {
  const found = [];
  for (const {data,role} of prop(id)) {
    if (role!=='body') continue;
    for (let i=0; i+288<=data.length; i+=24) {
      const points = Array.from({length:36},(_,k)=>mm(data.subarray(i+k*8,i+k*8+3)));
      if (new Set(points.map(x=>x.join())).size!==8) continue;
      if (points.every(p=>p.every((v,k)=>Math.abs(Math.abs(v-centre[k])-size[k]/2)<.0001))) {
        found.push(points);
      }
    }
  }
  assert.equal(found.length,1,label);
  return found[0];
}
for (const [id,width,height,depth] of [['rifle',100,115,310],['gauss',150,115,310],['pistol',61,70,230]]) {
  const label = 'box-'+id;
  pieces[label] = readProp(id,label,[0,0,80],[width,height,depth]);
}
pieces.guard = readProp('rifle','guard',[0,-86,66],[59,19,110]);
pieces.ribs = [];
for (const side of [-1,1]) for (const y of [-75,-108,-141]) {
  pieces.ribs.push(...readProp('rifle','rib',[side*32,y,-16],[6,7,64]));
}
const {data} = prop('rifle').find(p=>p.role==='grip');
pieces.grip = Array.from({length:data.length/8},(_,i)=>mm(data.subarray(i*8,i*8+3)));

const s = new D.Simulation(new D.World());
Object.assign(s.player,{x:0,z:0,yaw:0,car:null});
s.time = 1.25;
Object.assign(s.equipment,{selected:'rifle',aimWeight:1});
const state = D.WeaponHandling.beginEquip(s);
state.ready = state.rifleAim = 1;
// THUMB_POSES.primary de v0.20.52, primero la oposición y después la flexión.
const reference = [-.7,.265461,.347585,.810589,.8,.764];
const frames = [];
for (const version of ['before','after']) {
  for (let i=0; i<=10; i++) {
    state.triggerWeight = i/10;
    const m = D.Equipment.mount(s), g = m.grips.R;
    assert.equal(g.indexPress,state.triggerWeight);
    if (version==='before') {
      g.thumbOpposition = reference.slice(0,3);
      g.fingers.thumb = reference.slice(3);
    }
    const actor = D.WeaponHandling.actor(s.player,m,s.equipment);
    const pose = R.pose(actor,s.time), dq = D.DualQuaternion.pack(pose.matrices);
    const axes = [[1,0,0],[0,1,0],[0,0,1]].map(axis=>m.direction(axis));
    const points = vertices.map(({p,j,w}) => {
      const v = D.DualQuaternion.transform(dq,p,j,w);
      v[1]+=pose.rootY;
      const delta = v.map((x,k)=>x-m.origin[k]);
      return mm(axes.map(axis=>D.dot(delta,axis)));
    });
    const thumb = [...g.thumbOpposition,...g.fingers.thumb];
    frames.push({version,press:state.triggerWeight,index:[...g.fingers.index,g.indexLift],thumb,points});
  }
}
fs.writeFileSync(process.argv[2],JSON.stringify({
  faces, pieces, frames, rest:vertices.map(v=>mm(v.p)),
  dominant:vertices.map(v=>v.dominant), active:vertices.map(v=>v.active)
}));
