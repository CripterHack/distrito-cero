'use strict';
const assert = require('node:assert/strict');
const fs = require('node:fs');
const {test} = require('node:test');
const vm = require('node:vm');
const {poses,time} = require('./benchmarks/characters.json');

const ctx = vm.createContext({atob,DC:{Renderer:class {},Simulation:class {}}});
for (const name of ['core','character-fit','character-motion','skin-rig','dual-quaternion',
                    'hero-asset','garment-fit','realism-renderer','appearance']) {
  vm.runInContext(fs.readFileSync('src/'+name+'.js','utf8'),ctx);
}
const {HeroAsset,Realism,GarmentFit,SkinRig,DualQuaternion,Appearance,CharacterFit,cross,dot} = ctx.DC;
const original = Realism.decode(HeroAsset.parts.find(p=>p.name==='pants'));
GarmentFit.jeans(original,false);
const pants = original.slice();
GarmentFit.knees(pants);

test('the fitted knee keeps both attachments local and leaves the hip and cuffs untouched',()=>{
  let changed=0;
  SkinRig.validate(pants);
  for (let i=0;i<pants.length;i+=16) {
    if (pants[i+1]<=.335 || pants[i+1]>=.655) {
      assert.deepEqual(pants.subarray(i,i+16),original.subarray(i,i+16));
      continue;
    }
    assert.deepEqual(pants.subarray(i,i+8),original.subarray(i,i+8));
    const thigh=pants[i]<0?8:14;
    assert.deepEqual([pants[i+8],pants[i+9]].sort((a,b)=>a-b),[thigh,thigh+1]);
    assert.ok(pants[i+12]>=pants[i+13] && pants[i+14]===0 && pants[i+15]===0);
    if (pants[i+12]!==original[i+12]) changed++;
  }
  assert.ok(changed>0);
});

const sub=(a,b)=>a.map((x,i)=>x-b[i]);
const normal=([a,b,c])=>cross(sub(b,a),sub(c,a));
test('both fitted knee panels keep their winding under flexion',()=>{
  // Isolate the skin weights before adding the relief measured on the actual VAO.
  const posesToCheck=[poses.run.actor,{...poses.run.actor,walk:11*Math.PI/8},
                      poses.crouch.actor,{seated:true}];
  for (const actor of posesToCheck) {
    const rig=SkinRig.pose({...actor,neckDrop:CharacterFit.drop()},time);
    const palette=DualQuaternion.pack(rig.matrices);
    for (const build of [-1,1]) {
      let flips=0,faces=0;
      for (let i=0;i<pants.length;i+=48) {
        const vs=[i,i+16,i+32].map(j=>pants.subarray(j,j+16));
        if (!vs.every(v=>v[1]>.29 && v[1]<.70)) continue;
        const p=vs.map(v=>Appearance.shapePoint(v.subarray(0,3),32,build));
        const n=normal(p);
        if (dot(n,n)===0) continue;
        const bent=p.map((q,k)=>DualQuaternion.transform(palette,q,vs[k].subarray(8,12),vs[k].subarray(12)));
        // Transport the bind normal through the same rotation at each corner.
        // A rigid rotation of the leg alone cannot cause a winding failure.
        const reference=[0,0,0];
        for (const v of vs) {
          const rotate=q=>DualQuaternion.transform(palette,q,v.subarray(8,12),v.subarray(12));
          const dir=sub(rotate(n),rotate([0,0,0]));
          for (let k=0;k<3;k++) reference[k]+=dir[k];
        }
        if (dot(normal(bent),reference)<=0) flips++;
        faces++;
      }
      assert.equal(faces,5780);
      assert.equal(flips,0,'reversed knee faces at build '+build+' in '+JSON.stringify(actor));
    }
  }
});

test('the lining follows the outer ankle without moving the shoe attachment',()=>{
  const adjusted=GarmentFit.lining(original.slice());
  // The rigid lining used to push through the back of the leg in a stride.
  for(const foot of [10,16]){
    const outer=[],lining=[];
    for(let i=0;i<original.length;i+=16){
      const x=original[i],y=original[i+1];
      if((x<0?10:16)!==foot||y>.2)continue;
      const inner=original[i+8]===foot && original[i+12]===1 && y>.095;
      if(!inner)assert.deepEqual(adjusted.subarray(i,i+16),original.subarray(i,i+16));
      else assert.deepEqual(adjusted.subarray(i,i+8),original.subarray(i,i+8));
      const shin=adjusted[i+8]===foot-1?adjusted[i+12]:adjusted[i+9]===foot-1?adjusted[i+13]:0;
      if(inner)lining.push({y,shin});
      else if(shin>0)outer.push({y,shin});
    }
    assert.equal(lining.length,378);
    outer.sort((a,b)=>a.y-b.y);
    for(const {y,shin} of lining){
      const i=outer.findIndex(v=>v.y>=y),a=outer[i-1],b=outer[i];
      const surface=a.shin+(b.shin-a.shin)*(y-a.y)/(b.y-a.y);
      assert.ok(Math.abs(shin-surface)<.035,'lining departs from the trouser leg at '+y);
    }
  }
  SkinRig.validate(adjusted);
});
