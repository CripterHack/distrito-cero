'use strict';
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const {time} = require('./benchmarks/characters.json');

const ctx = vm.createContext({atob, Math, DC:{Simulation:class {}}});
for (const name of ['core','character-fit','character-motion','skin-rig','dual-quaternion',
                    'appearance','player-outfit-data','jacket-fit']) {
  vm.runInContext(fs.readFileSync(path.join(__dirname,'../src',name+'.js'),'utf8'),ctx);
}
const {PlayerOutfitData,SkinRig,DualQuaternion,Appearance,CharacterFit,JacketFit} = ctx.DC;
const data = PlayerOutfitData.decode(PlayerOutfitData.parts.find(p=>p.name==='jacket'));
JacketFit.apply(data);

// Weld UV splits only when the four influences agree. Match the two panels in
// jacket-fit.test.cjs, excluding mixed shoulder faces and repeated corners.
const vertices = [], ids = new Map(), sleeves = [], torso = [];
for (let i=0;i<data.length;i+=48) {
  const face = [i,i+16,i+32].map(j=>{
    const point = data.subarray(j,j+3), key = point.join(',');
    const joints = data.subarray(j+8,j+12), weights = data.subarray(j+12,j+16);
    if (!ids.has(key)) {
      ids.set(key,vertices.length);
      const arm = /^(upperArm|forearm|hand)[LR]$/.test(SkinRig.bones[joints[0]][0]);
      vertices.push({point,joints,weights,arm});
    } else {
      const v = vertices[ids.get(key)];
      assert.deepEqual(joints,v.joints);
      assert.deepEqual(weights,v.weights);
    }
    return ids.get(key);
  });
  if (new Set(face).size!==3) continue;
  const arms = face.filter(j=>vertices[j].arm).length;
  if (arms===3) sleeves.push(face);
  if (arms===0) torso.push(face);
}

const seats = Array.from({length:11},(_,i)=>i/10);
const steps = process.argv.includes('--sweep') ? Array.from({length:201},(_,i)=>i-100) : [-100,-65,0,30,70,100];
const palettes = seats.map(seatBlend=>{
  const actor = {seated:true,seatBlend,neckDrop:CharacterFit.drop()};
  return DualQuaternion.pack(SkinRig.pose(actor,time).matrices);
});
// One JSON header followed by XYZ float32 frames in build, seat, vertex order.
// Evaluate every sample with the real CPU functions. The corrective is nonlinear
// in both controls, so interpolating endpoints would miss intermediate folds.
fs.writeFileSync(1,JSON.stringify({count:vertices.length,sleeves,torso,steps,seats})+'\n');
for (const step of steps) {
  const build = step/100;
  const shaped = vertices.map(v=>Appearance.shapePoint(v.point,54,build));
  for (const [i,seat] of seats.entries()) {
    const frame = new Float32Array(vertices.length*3);
    for (const [j,{joints,weights}] of vertices.entries()) {
      const p = JacketFit.flex(shaped[j],joints,weights,build,seat);
      frame.set(DualQuaternion.transform(palettes[i],p,joints,weights),j*3);
    }
    fs.writeFileSync(1,frame);
  }
}
