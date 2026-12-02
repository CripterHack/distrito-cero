'use strict';
const assert = require('node:assert/strict');
const { createHash } = require('node:crypto');
const fs = require('node:fs');
const test = require('node:test');
const vm = require('node:vm');

const ctx = vm.createContext({atob});
for (const name of ['core','character-motion','skin-rig','dual-quaternion','player-outfit-data']) {
  vm.runInContext(fs.readFileSync('src/' + name + '.js','utf8'),ctx);
}
const {PlayerOutfitData:outfit, SkinRig:rig, DualQuaternion:dq} = ctx.DC;
const rowBytes = 24;
const packed = Buffer.from(outfit.vertices, 'base64');
const names = rig.bones.map(b => b[0]);
const rows = Array.from({length:packed.length / rowBytes}, (_,i) => {
  const offset = i * rowBytes;
  return {
    p:[0,1,2].map(axis => packed.readInt16LE(offset+2*axis) / 10000),
    uv:[12,14].map(k => packed.readUInt16LE(offset+k) / 65535),
    joints:Array.from(packed.subarray(offset+16,offset+20)),
    weights:Array.from(packed.subarray(offset+20,offset+24), value => value / 255),
  };
});
const parts = Array.from(outfit.parts, part => {
  const bytes = Buffer.from(part.indices,'base64');
  return {part, indices:Array.from({length:bytes.length/2}, (_,i) => bytes.readUInt16LE(2*i))};
});
const sideSets = () => [new Set(),new Set()];
const distance = (a,b) => Math.hypot(a[0]-b[0],a[1]-b[1],a[2]-b[2]);

test('reviewed donor cloth keeps metric soles, a fabric neck ring, and both cuffs on the native hands', () => {
  assert.equal(createHash('sha256').update(fs.readFileSync(outfit.source)).digest('hex'),outfit.sourceSha256);
  assert.deepEqual(parts.map(({part}) => part.name),['jacket','shirt','jeans','shoes']);
  assert.equal(packed.length % rowBytes,0);
  const cuffs = sideSets(), collar = new Set(), soles = [Infinity,Infinity];
  const skinAtPosition = new Map();
  for (const {part,indices} of parts) {
    assert.equal(indices.length,part.triangles*3);
    const decoded = outfit.decode(part);
    rig.validate(decoded);
    let collapsed = 0;
    for (let i=0;i<indices.length;i++) {
      const index = indices[i];
      assert.ok(index < rows.length);
      const {p,joints,weights} = rows[index];
      const [x,y,z] = p, side = x < 0 ? 0 : 1, position = p.join(',');
      assert.ok(y >= .014 && y < 1.58 && Math.abs(x) < .34, 'Unexpected geometry outside the garments');
      const signature = joints.map((j,k) => [j,weights[k]]).filter(([,w]) => w>0).sort(([a],[b])=>a-b);
      const binding = JSON.stringify(signature);
      if (skinAtPosition.has(position)) assert.equal(skinAtPosition.get(position),binding,'UV seam has divergent skin weights');
      skinAtPosition.set(position,binding);
      if (part.name==='shoes') soles[side] = Math.min(soles[side],y);
      if (part.name==='jacket' && y===.883 && Math.abs(x)>.22 && weights[0]===1) {
        assert.equal(names[joints[0]],x<0?'handL':'handR');
        cuffs[side].add(position);
      }
      if (part.name==='shirt' && y>1.468 && y<1.49 && names[joints[0]]==='chest'
          && names[joints[1]]==='neck' && Math.abs(weights[0]-.65)<.003) collar.add(position);
      const k=i*16;
      assert.ok(Math.abs(Math.hypot(...decoded.subarray(k+3,k+6))-1) < .0001);
      assert.ok(decoded[k+6]>=0 && decoded[k+6]<=1 && decoded[k+7]>=0 && decoded[k+7]<=1);
      if (i%3===0) {
        const corners = indices.slice(i,i+3).map(id => rows[id].p.join(','));
        if (new Set(corners).size<3) collapsed++;
      }
    }
    // Clipping and packing at 0.1 mm currently leave eight zero-area slivers.
    // Their coincident corners have identical bindings and remain coincident in motion.
    assert.ok(collapsed <= ({jacket:1,shirt:7,jeans:0,shoes:0})[part.name],part.name+' gained collapsed faces');
  }
  assert.ok(collar.size>=80 && cuffs.every(s=>s.size>=18),'Missing a sewn edge at a skin junction');
  assert.ok(soles.every(y => Math.abs(y-.015) <= .001),'sole is offset from the native 15 mm bind height');
});

test('garment edges deform continuously with native walk, run, crouch, reach and the driving seat', () => {
  const unique = new Map();
  for (const {indices} of parts) {
    for (let i=0;i<indices.length;i+=3) {
      for (let j=0;j<3;j++) {
        const a=indices[i+j], b=indices[i+(j+1)%3], length=distance(rows[a].p,rows[b].p);
        if (length<.002) continue;
        const key=[rows[a].p.join(','),rows[b].p.join(',')].sort().join('|');
        unique.set(key,{a,b,length});
      }
    }
  }
  const edges=[...unique.values()];
  const poses=[
    ['idle',{},.8],['walk',{walk:1.2,moveSpeed:1.35},.28],['run',{walk:3,moveSpeed:5,sprintBlend:1},1],
    ['crouch',{walk:1,moveSpeed:.8,crouch:1},1],['seat',{seatBlend:1,seated:true},.5],['reach',{reach:1},1],
  ];
  for (const [name,actor,time] of poses) {
    const palette=dq.pack(rig.pose(actor,time).matrices);
    const deformed=rows.map(({p,joints,weights}) => dq.transform(palette,p,joints,weights));
    const factors=edges.map(({a,b,length}) => distance(deformed[a],deformed[b])/length).sort((a,b)=>a-b);
    assert.ok(factors.every(Number.isFinite),name+' invalid deformed vertex');
    assert.ok(factors[Math.floor(.01*factors.length)]>.60,name+' widespread collapse');
    assert.ok(factors[Math.floor(.99*factors.length)]<1.5,name+' widespread stretching');
    if(name==='run'||name==='seat') {
      const shoe=parts.find(({part})=>part.name==='shoes');
      assert.ok(shoe.indices.some(i=>distance(rows[i].p,deformed[i])>.11),name+' shoes stayed in bind pose');
    }
  }
});


test('the gray shirt lining opens upward without overlapping backwards-facing radial folds', () => {
  const shirt = parts.find(p => p.part.name === 'shirt');
  // Centre of the reviewed gray jersey patch in the original glTF atlas.
  const patch = [0.43203, 0.93013];
  const triangles = [];
  for (let i=0; i<shirt.indices.length; i+=3) {
    const tri = shirt.indices.slice(i,i+3).map(id => rows[id]);
    if (tri.every(({p,uv}) => p[1] > 1.44 && Math.abs(uv[0]-patch[0]) < .014 && Math.abs(uv[1]-patch[1]) < .005))
      triangles.push(tri);
  }
  assert.ok(triangles.length > 220, 'must inspect the lined neckline, including its inner binding');
  let reversed = 0;
  for (const [{p:a},{p:b},{p:c}] of triangles) {
    const up = (b[2]-a[2])*(c[0]-a[0]) - (b[0]-a[0])*(c[2]-a[2]);
    if (up < -1e-7) reversed++;
  }
  assert.equal(reversed,0,'a folded sector overlaps the upper shirt lining');
});

test('the reviewed rear jeans edge follows the seated pelvis and thigh', () => {
  const jeans = parts.find(p => p.part.name === 'jeans');
  const endpoints = [[-.1248,.82,-.0795],[-.088,.9408,-.1293]].map(
    p => jeans.indices.find(i => distance(p,rows[i].p)<.00001));
  assert.ok(endpoints.every(Number.isInteger),'original rear hip seam must be present');
  assert.ok(Math.abs(distance(...endpoints.map(i => rows[i].p))-.13575)<.0001);
  for (const [actor,limit] of [[{seatBlend:1,seated:true},.202],[{walk:1,moveSpeed:.8,crouch:1},.183]]) {
    const palette=dq.pack(rig.pose(actor,.5).matrices);
    const points=endpoints.map(i => {const {p,joints,weights}=rows[i];return dq.transform(palette,p,joints,weights);});
    assert.ok(distance(...points) <= limit, 'rear seam elongation '+distance(...points));
  }
});
