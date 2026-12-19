'use strict';
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const {time} = require('./benchmarks/characters.json');

const ctx = vm.createContext({atob, Math, DC:{Simulation:class {}}});
for (const name of ['core','character-fit','character-motion','skin-rig','dual-quaternion',
                    'occupancy','appearance','player-outfit-data','jacket-fit']) {
  vm.runInContext(fs.readFileSync(path.join(__dirname,'../src',name+'.js'),'utf8'),ctx);
}
const {PlayerOutfitData,SkinRig,DualQuaternion,Appearance,CharacterFit,JacketFit} = ctx.DC;
const data = PlayerOutfitData.decode(PlayerOutfitData.parts.find(p=>p.name==='jacket'));
JacketFit.fit(data);

// Weld UV splits only when the four influences agree. Keep mixed armhole
// triangles as well as the two pure panels in jacket-fit.test.cjs.
const vertices = [], ids = new Map(), sleeves = [], torso = [], mixed = [];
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
  else if (arms===0) torso.push(face);
  else mixed.push(face);
}

const seats = Array.from({length:11},(_,i)=>i/10);
const steering = Array.from({length:11},(_,i)=>(i-5)/10);
const steps = process.argv.includes('--sweep') ? Array.from({length:201},(_,i)=>i-100) : [-100,-65,0,30,70,100];
const actors = seats.map(seatBlend=>({seated:true,seatBlend}));
for (const steerAngle of steering) {
  const car = {x:0,z:0,yaw:0,steerAngle};
  actors.push({...ctx.DC.carPoint(car,-.38,-.20),yaw:0,y:-.29,seated:true,seatBlend:1,
               handTargets:ctx.DC.VehicleCabin.hands(car)});
}
const neckDrop = CharacterFit.drop();
const poses = actors.map(actor=>{
  const matrices=SkinRig.pose({...actor,neckDrop},time).matrices;
  // The wheel solver opens the elbows, so the free-arm fold stays off.
  return {matrices,palette:DualQuaternion.pack(matrices),flex:actor.handTargets ? 0 : actor.seatBlend};
});
// One JSON header followed by XYZ float32 frames in build, pose, vertex order.
// Evaluate every sample with the real CPU functions. The corrective is nonlinear
// in both controls, so interpolating endpoints would miss intermediate folds.
fs.writeFileSync(1,JSON.stringify({count:vertices.length,sleeves,torso,mixed,steps,seats,steering})+'\n');
for (const step of steps) {
  const build = step/100;
  // Cervical fitting acts above Y=1.447, outside the jacket fold.
  const shaped = vertices.map(v=>CharacterFit.point(Appearance.shapePoint(v.point,54,build),neckDrop));
  for (const {matrices,palette,flex} of poses) {
    const controls=JacketFit.pose(matrices,build);
    const frame = new Float32Array(vertices.length*3);
    for (const [j,{point,joints,weights}] of vertices.entries()) {
      const p = flex ? JacketFit.flex(shaped[j],joints,weights,build,flex) : shaped[j];
      const posed=DualQuaternion.transform(palette,p,joints,weights);
      frame.set(JacketFit.motion(controls,posed,point,joints,weights),j*3);
    }
    fs.writeFileSync(1,frame);
  }
}
