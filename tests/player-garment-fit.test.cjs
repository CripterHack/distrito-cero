'use strict';
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const test = require('node:test');
const ctx = vm.createContext({atob,DC:{Renderer:class {}}});
for (const name of ['core','character-motion','skin-rig','hero-asset','garment-fit','player-outfit-data','realism-renderer']) {
  vm.runInContext(fs.readFileSync('src/'+name+'.js','utf8'),ctx);
}
const {HeroAsset,Realism,PlayerOutfitData,SkinRig}=ctx.DC;
const decode = name=>Realism.decode(HeroAsset.parts.find(p=>p.name===name));
const jacket=decode('jacket'), pants=decode('pants'), metal=decode('metal');
const {GarmentFit}=ctx.DC;
GarmentFit.jeans(pants,false);
for(const [name,data] of Object.entries({jacket,pants,metal})) GarmentFit.hem(data,name);

// Intersect the front and back of the waist with a horizontal line along Z.
function section(data,x,y) {
  let near=-Infinity, far=Infinity;
  for(let i=0;i<data.length;i+=48) {
    const a=i,b=i+16,c=i+32;
    if (Math.abs(data[a+1]-y)>.05) continue;
    const ux=data[b]-data[a],uy=data[b+1]-data[a+1],vx=data[c]-data[a],vy=data[c+1]-data[a+1];
    const area=ux*vy-uy*vx;
    if (!area) continue;
    const dx=x-data[a],dy=y-data[a+1],u=(dx*vy-dy*vx)/area,v=(dy*ux-dx*uy)/area;
    if (u<0 || v<0 || u+v>1) continue;
    const z=(1-u-v)*data[a+2]+u*data[b+2]+v*data[c+2];
    near=Math.max(near,z); far=Math.min(far,z);
  }
  return [near,far];
}

test('both sides of the fitted waist follow the same layering on either side of the zip',()=>{
  for(const y of [1.021,1.022]) for(const x of [-.11,-.08,-.04,-.012,.012,.04,.08,.11]) {
    const [front,back]=section(jacket,x,y);
    const [fly,seat]=section(pants,x,y);
    assert.ok([front,back,fly,seat].every(Number.isFinite));
    assert.ok(front>fly && back<seat,'waist at '+[x,y,fly-front,back-seat]);
  }
});

test('the teeth and tape follow the fitted hem and the pocket piping stays put',()=>{
  for(const [name,data] of Object.entries({jacket,pants,metal})) {
    const original=decode(name);
    let count=0;
    for(let i=0;i<data.length;i+=16) {
      const y=original[i+1], r=Math.abs(original[i]);
      const moved=data[i+1]!==y;
      if(name==='pants' && moved) assert.ok(r<.007 && y>.979 && original[i+2]>.09);
      if(moved) {
        count++;
        assert.ok(y>.96 && y<1.084 && r<.18);
        const rise=data[i+1]-y;
        assert.ok(rise>0 && rise<.046001);
        if (y<.995) assert.ok(rise>.037);
      } else {
        assert.ok(data[i]===original[i] && data[i+2]===original[i+2]);
      }
      assert.ok(data[i+6]===original[i+6] && data[i+7]===original[i+7]);
    }
    assert.ok(count>100,name);
    SkinRig.validate(data);
  }
});

test('jeans transfer weight only between the pelvis and thighs, away from rigid attachments',()=>{
  const urban=PlayerOutfitData.parts.find(p=>p.name==='jeans');
  for(const [isUrban,original] of [[true,PlayerOutfitData.decode(urban)],[false,decode('pants')]]) {
    const data=GarmentFit.jeans(original.slice(),isUrban);
    SkinRig.validate(data);
    let changed=0;
    for(let i=0;i<data.length;i+=16){
      for(let k=0;k<8;k++) assert.equal(data[i+k],original[i+k]);
      const weight=(src,bone)=>{
        let value=0;
        for(let j=i+8;j<i+12;j++) if(src[j]===bone)value+=src[j+4];
        return value;
      };
      let moved=false;
      for(let j=i+8;j<i+12;j++){
        for(const bone of [data[j],original[j]]){
          const before=weight(original,bone),after=weight(data,bone);
          if(Math.abs(after-before)<1e-6)continue;
          assert.ok([0,8,14].includes(bone));
          moved=true;
        }
      }
      if(moved){
        const y=data[i+1];
        assert.ok(y>.68 && y<1.013);
        assert.ok(weight(original,8)+weight(original,14)>0);
        assert.ok(data[i+12]>0);
        changed++;
      }
    }
    assert.ok(changed>100);
  }
});
