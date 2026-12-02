'use strict';
// node qa/urban-garment-v02033/medir_vaquero.cjs <player-outfit-data.js>
const fs = require('node:fs');
const vm = require('node:vm');
const path = require('node:path');
const {createHash} = require('node:crypto');
const src = path.resolve(__dirname, '../../src');
const ctx = vm.createContext({atob});
const wardrobe = fs.readFileSync(process.argv[2]);
for (const name of ['core', 'character-motion', 'skin-rig', 'dual-quaternion'])
  vm.runInContext(fs.readFileSync(path.join(src, name+'.js'), 'utf8'), ctx);
vm.runInContext(wardrobe.toString(), ctx);
const {PlayerOutfitData: outfit, DualQuaternion: dq, SkinRig: rig} = ctx.DC;
const denim = outfit.decode(outfit.parts.find(p => p.name==='jeans'));
const vertices = new Map(), edges = new Map();
const distance = (a,b) => Math.hypot(a[0]-b[0], a[1]-b[1], a[2]-b[2]);

for (let triangle=0; triangle<denim.length; triangle+=48) {
  const ids = [];
  for (let i=triangle; i<triangle+48; i+=16) {
    const p = [...denim.slice(i,i+3)];
    const key = p.map(x=>Math.round(x*10000)).join(',');
    if (!vertices.has(key)) vertices.set(key, {p, joints:denim.slice(i+8,i+12), weights:denim.slice(i+12,i+16)});
    ids.push(key);
  }
  for (let j=0; j<3; j++) {
    const [a,b] = [ids[j],ids[(j+1)%3]].sort();
    const rest = distance(vertices.get(a).p, vertices.get(b).p);
    if (rest>=.002) edges.set(a+'|'+b, {a,b,rest});
  }
}

const sample = ['-1248,8200,-795', '-880,9408,-1293'].sort();
const tracked = edges.get(sample.join('|'));
if (!tracked) throw Error('Falta la arista de cadera conservada');
const mm = value => Number((value*1000).toFixed(3));

function measure(actor, time) {
  const palette = dq.pack(rig.pose(actor,time).matrices);
  const posed = new Map([...vertices].map(([id,{p,joints,weights}]) => [id,dq.transform(palette,p,joints,weights)]));
  const factors = [];
  let maxGain = 0;
  for (const {a,b,rest} of edges.values()) {
    const length = distance(posed.get(a),posed.get(b));
    factors.push(length/rest);
    maxGain = Math.max(maxGain,length-rest);
  }
  factors.sort((a,b)=>a-b);
  return {
    longitudAristaMm: mm(distance(...sample.map(id=>posed.get(id)))),
    mayorAlargamientoVaqueroMm: mm(maxGain),
    percentil99Factor: Number(factors[Math.floor(.99*factors.length)].toFixed(3)),
  };
}

const result = {
  fuenteSha256: createHash('sha256').update(wardrobe).digest('hex'),
  triangulos: Object.fromEntries(outfit.parts.map(p=>[p.name,p.triangles])),
  aristasVaqueroDesde2mm: edges.size,
  reposoDeMallaMm: mm(tracked.rest),
  sentado: measure({seatBlend:1,seated:true},.5),
  agachado: measure({walk:1,moveSpeed:.8,crouch:1},1),
  carrera: measure({walk:3,moveSpeed:5,sprintBlend:1},1),
  picoMarcha12FasesMm: Math.max(...Array.from({length:12},(_,i)=>
    measure({walk:i*Math.PI/6,moveSpeed:1.35},i/15).longitudAristaMm)),
};
console.log(JSON.stringify(result,null,2));
