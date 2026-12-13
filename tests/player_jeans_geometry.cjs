'use strict';
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const path = require('node:path');

const ctx = vm.createContext({atob, DC:{Renderer:class {}, Simulation:class {}}});
for (const name of ['core','character-fit','character-motion','skin-rig','dual-quaternion',
                    'hero-asset','garment-fit','player-outfit-data','realism-renderer','appearance','fitted-cloth-relief']) {
  vm.runInContext(fs.readFileSync(path.join(__dirname,'../src',name+'.js'),'utf8'),ctx);
}
const {HeroAsset,PlayerOutfitData,Realism,Appearance,FittedClothRelief,SkinRig,DualQuaternion} = ctx.DC;
const fitted = HeroAsset.parts.find(p=>p.name==='pants');
const urban = PlayerOutfitData.parts.find(p=>p.name==='jeans');

function seam(cut,material,data) {
  ctx.DC.GarmentFit.jeans(data,cut==='urban');
  const vertices = [], triangles = [], ids = new Map();
  const minY = FittedClothRelief.parts.pants.high;
  // Above the transferred relief and knee folds, the build slider alone moves the fabric.
  for (let offset=0; offset<data.length; offset+=48) {
    const face = [0,16,32].map(i=>data.subarray(offset+i,offset+i+16));
    if (!face.every(([x,y])=>Math.abs(x)<.12 && y>minY && y<.94)) continue;
    const corners = face.map(vertex=>{
      const key = vertex.subarray(0,3).join(',');
      if (!ids.has(key)) {
        ids.set(key,vertices.length);
        vertices.push(vertex);
      } else {
        // A UV split can share this point only if its skinning matches too.
        const original = vertices[ids.get(key)];
        assert.ok(vertex.subarray(8).every((v,i)=>v===original[8+i]));
      }
      return ids.get(key);
    });
    // The fitted asset packs four triangles with repeated corners in this band.
    if (new Set(corners).size===3) triangles.push(corners);
  }
  const positions = vertices.map(v=>Array.from(v.subarray(0,3)));
  function shape(build,palette) {
    return positions.map((p,i)=>{
      const q = Appearance.shapePoint(p,material,build);
      const v = vertices[i];
      return palette ? DualQuaternion.transform(palette,q,v.subarray(8,12),v.subarray(12,16)) : q;
    });
  }
  return {cut,positions,triangles,shape};
}

const cuts = [
  seam('fitted',fitted.material,Realism.decode(fitted)),
  seam('urban',56,PlayerOutfitData.decode(urban)),
];
module.exports = cuts;

if (require.main===module) {
  const {poses,time} = require('./benchmarks/characters.json');
  // Sample individual poses using the production rig, without advancing gameplay.
  const actors = {
    idle:poses.idle.actor, walk:poses.walk.actor, run:poses.run.actor, crouch:poses.crouch.actor,
    seat:{seated:true,seatBlend:1},
  };
  for(let i=0;i<16;i++) actors['stride'+i]={...poses.run.actor,walk:Math.PI*i/8};
  for(let i=0;i<10;i++) actors['sit'+i]={seated:true,seatBlend:i/10};
  const palettes = Object.entries(actors).map(([name,actor])=>{
    const pose = SkinRig.pose({...actor,neckDrop:ctx.DC.CharacterFit.drop()},time);
    return [name,DualQuaternion.pack(pose.matrices)];
  });
  const settings = [-1,-.65,0,.3,.7,1];
  process.stdout.write(JSON.stringify(cuts.map(({cut,triangles,shape})=>({
    cut,triangles,samples:settings.map(build=>{
      const sample = {build,bind:shape(build)};
      for (const [name,palette] of palettes) sample[name] = shape(build,palette);
      return sample;
    }),
  }))));
}
