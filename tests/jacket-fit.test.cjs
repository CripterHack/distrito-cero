'use strict';
const assert = require('node:assert/strict');
const fs = require('node:fs');
const test = require('node:test');
const vm = require('node:vm');
const {poses,time} = require('./benchmarks/characters.json');

const ctx = vm.createContext({atob,Math,DC:{Simulation:class {}}});
for (const name of ['core','character-fit','character-motion','skin-rig','dual-quaternion',
                    'occupancy','appearance','player-outfit-data','jacket-fit']) {
  vm.runInContext(fs.readFileSync('src/'+name+'.js','utf8'),ctx);
}
const {PlayerOutfitData,SkinRig,DualQuaternion,Appearance,CharacterFit,dot,cross} = ctx.DC;
const decode = name=>PlayerOutfitData.decode(PlayerOutfitData.parts.find(p=>p.name===name));
const original = decode('jacket'), fitted = original.slice();
ctx.DC.JacketFit.apply(fitted);
const key = (data,i)=>data.subarray(i,i+3).join(',');

test('urban jacket keeps cuffs, shoulder line, shared seams, UVs and skinning',()=>{
  const shared = new Set();
  for (const part of ['shirt','jeans']) {
    const data = decode(part);
    for (let i=0;i<data.length;i+=16) shared.add(key(data,i));
  }
  // Hands reach y=.9087 in bind space. Protect the whole triangle at the cuff,
  // including its higher corners that lie outside the skin's vertical range.
  for (let i=0;i<original.length;i+=48) {
    if (Math.min(original[i+1],original[i+17],original[i+33])<.91) {
      assert.deepEqual(fitted.subarray(i,i+48),original.subarray(i,i+48));
    }
  }
  let moved = 0, flexed = 0;
  for (let i=0;i<fitted.length;i+=16) {
    const y = original[i+1];
    if (y<=.945 || y>=1.395 || shared.has(key(original,i))) {
      assert.deepEqual(fitted.subarray(i,i+16),original.subarray(i,i+16));
    }
    assert.ok(Math.abs(Math.hypot(...fitted.subarray(i+3,i+6))-1)<.0001);
    assert.deepEqual(fitted.subarray(i+6,i+16),original.subarray(i+6,i+16));
    const dx = Math.abs(fitted[i]-original[i]);
    assert.ok(dx<.03);
    if (dx>0) moved++;
    for (const build of [-1,0,1]) {
      const p = Appearance.shapePoint(fitted.subarray(i,i+3),54,build);
      const q = ctx.DC.JacketFit.flex(p,fitted.subarray(i+8,i+12),fitted.subarray(i+12,i+16),build,1);
      if (q[0]!==p[0]) {
        assert.ok(y>1.06 && y<1.395 && !shared.has(key(original,i)));
        assert.ok(Math.abs(q[0]-p[0])<=.015001);
        flexed++;
      }
      assert.equal(q[1],p[1]);
      assert.equal(q[2],p[2]);
    }
  }
  assert.ok(moved>0 && flexed>0);
});

const sub = (a,b)=>[a[0]-b[0],a[1]-b[1],a[2]-b[2]];
// Proper segment/triangle intersections only. Touching an edge is not penetration.
function pierces(p,q,[a,b,c]) {
  const ab = sub(b,a), ac = sub(c,a), dir = sub(q,p), h = cross(dir,ac);
  const det = dot(ab,h);
  if (Math.abs(det)<1e-13) return false;
  const s = sub(p,a), u = dot(s,h)/det;
  if (u<=0 || u>=1) return false;
  const k = cross(s,ab), v = dot(dir,k)/det, t = dot(ac,k)/det;
  return v>0 && u+v<1 && t>0 && t<1;
}
const crosses = (a,b)=>a.some((p,i)=>pierces(p,a[(i+1)%3],b));
function intersections(data,build,palette,seat) {
  const sleeves = [], body = [], points = new Map();
  for (let i=0;i<data.length;i+=48) {
    const corners = [i,i+16,i+32];
    // Dominant joints split the sleeve panels from the torso. Omit mixed shoulder faces.
    const arm = corners.filter(j=>/^(upperArm|forearm|hand)[LR]$/.test(SkinRig.bones[data[j+8]][0]));
    if (arm.length>0 && arm.length<3) continue;
    const face = corners.map(j=>{
      const id = key(data,j);
      if (!points.has(id)) {
        const rest = Appearance.shapePoint(data.subarray(j,j+3),54,build);
        const p = ctx.DC.JacketFit.flex(rest,data.subarray(j+8,j+12),data.subarray(j+12,j+16),build,seat);
        points.set(id,palette ? DualQuaternion.transform(palette,p,data.subarray(j+8,j+12),data.subarray(j+12,j+16)) : p);
      }
      return points.get(id);
    });
    const x = face.map(p=>p[0]), y = face.map(p=>p[1]), z = face.map(p=>p[2]);
    (arm.length ? sleeves : body).push({face,low:Math.min(...y),high:Math.max(...y),
      left:Math.min(...x),right:Math.max(...x),front:Math.max(...z),back:Math.min(...z)});
  }
  let count = 0;
  body.sort((a,b)=>a.low-b.low);
  for (const a of sleeves) for (const b of body) {
    if (b.low>a.high) break;
    if (b.high<a.low || b.left>a.right || b.right<a.left || b.front<a.back || b.back>a.front) continue;
    if (a.face.some(p=>b.face.includes(p))) continue;
    if (crosses(a.face,b.face) || crosses(b.face,a.face)) count++;
  }
  return count;
}

test('urban sleeves clear the flanks across builds and poses including full seat',()=>{
  const actors = {bind:null,idle:poses.idle.actor,walk:poses.walk.actor,run:poses.run.actor,
                  crouch:poses.crouch.actor,seat:{seated:true,seatBlend:1}};
  for (const step of [4,6,7,8,9]) actors['sit'+step]={seated:true,seatBlend:step/10};
  for (const steerAngle of [-.5,0,.5]) {
    const car={x:0,z:0,yaw:0,steerAngle};
    actors['wheel'+steerAngle]={...ctx.DC.carPoint(car,-.38,-.20),yaw:0,y:-.29,seated:true,
      seatBlend:1,handTargets:ctx.DC.VehicleCabin.hands(car)};
  }
  for (const [pose,actor] of Object.entries(actors)) {
    const palette = actor && DualQuaternion.pack(SkinRig.pose({...actor,neckDrop:CharacterFit.drop()},time).matrices);
    for (const build of [0,-1,1]) {
      const count = intersections(fitted,build,palette,actor?.handTargets ? 0 : actor?.seatBlend||0);
      assert.equal(count,0,pose+' build '+build+' has '+count+' sleeve/flank crossings');
    }
  }
});
