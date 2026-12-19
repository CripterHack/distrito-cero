'use strict';
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const {test} = require('node:test');
const {poses,time} = require('./benchmarks/characters.json');

const ctx = vm.createContext({atob,DC:{Simulation:class {}}});
for (const name of ['core','character-fit','character-motion','skin-rig','dual-quaternion',
                    'garment-fit','player-outfit-data','appearance']) {
  vm.runInContext(fs.readFileSync('src/'+name+'.js','utf8'),ctx);
}
const {Appearance,CharacterFit,DualQuaternion,GarmentFit,PlayerOutfitData,SkinRig} = ctx.DC;
const jeans = PlayerOutfitData.parts.find(p=>p.name==='jeans');
const data = GarmentFit.jeans(PlayerOutfitData.decode(jeans),true);

// Include every face touching each narrow hip panel, even across UV splits.
// The right panel spans the pocket edge and the upper thigh.
const panels = {left:[],right:[]};
for (let i=0;i<data.length;i+=48) {
  const face = [0,16,32].map(j=>data.subarray(i+j,i+j+16));
  if (face.some(([x,y,z])=>x<-.18 && y>.89 && y<.93 && Math.abs(z)<.01)) panels.left.push(face);
  if (face.some(([x,y,z])=>x>.175 && (
    (y>.92 && y<.96 && z>.02 && z<.03) ||
    (y>.83 && y<.88 && Math.abs(z)<.015)
  ))) panels.right.push(face);
}

// Signed double area seen from the side. A sign change folds the panel back on itself.
function area([a,b,c]) {
  return (b[1]-a[1])*(c[2]-a[2])-(b[2]-a[2])*(c[1]-a[1]);
}

function linear(matrices,p,v) {
  const q = [0,0,0];
  for (let i=0;i<4;i++) {
    if (!v[12+i]) continue;
    const j = 16*v[8+i], r = SkinRig.transform(matrices.subarray(j,j+16),p);
    for (let k=0;k<3;k++) q[k]+=v[12+i]*r[k];
  }
  return q;
}

for (const [side,faces] of Object.entries(panels)) {
  test('urban jeans keep the '+side+' hip facing out through sitting and running with both skinning methods',()=>{
    assert.equal(faces.length,side==='left' ? 7 : 20);
    SkinRig.validate(data);
    const actors = [
      ...Array.from({length:11},(_,i)=>({seated:true,seatBlend:i/10})),
      ...Array.from({length:16},(_,i)=>({...poses.run.actor,walk:Math.PI*i/8})),
      poses.crouch.actor,
    ];
    for (const actor of actors) {
      const {matrices} = SkinRig.pose({...actor,neckDrop:CharacterFit.drop()},time);
      const palette = DualQuaternion.pack(matrices);
      for (const build of [-1,-.65,0,.3,.7,1]) for (const face of faces) {
        const bind = face.map(v=>Appearance.shapePoint(Array.from(v.subarray(0,3)),56,build));
        const dq = bind.map((p,i)=>DualQuaternion.transform(palette,p,face[i].subarray(8,12),face[i].subarray(12,16)));
        const lbs = bind.map((p,i)=>linear(matrices,p,face[i]));
        const sample = ' at build '+build+' in '+JSON.stringify(actor);
        assert.ok(area(dq)*area(bind)>0,'DQ folded the '+side+' hip'+sample);
        assert.ok(area(lbs)*area(bind)>0,'LBS folded the '+side+' hip'+sample);
      }
    }
  });
}
