'use strict';
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const test = require('node:test');
const ctx = vm.createContext({atob,DC:{Renderer:class {}}});
for (const name of ['core','character-fit','character-motion','skin-rig','dual-quaternion','hero-asset','garment-fit','player-outfit-data','realism-renderer']) {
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

test('opposing strides keep the front of the fitted inseam from folding through itself',()=>{
  const {poses,time}=require('./benchmarks/characters.json');
  const {CharacterFit,DualQuaternion,dot,cross}=ctx.DC;
  const {positions,triangles,shape}=require('./player_jeans_geometry.cjs').find(c=>c.cut==='fitted');
  // Both flaps just below the fly, above the knee relief and below the waistband.
  const faces=triangles.filter(t=>t.every(i=>{
    const [x,y,z]=positions[i];
    return Math.abs(x)<.04 && y>.79 && y<.85 && z>.005 && z<.06;
  }));
  const sub=(a,b)=>a.map((x,i)=>x-b[i]);
  function pierces(p,q,[a,b,c]){
    const ab=sub(b,a),ac=sub(c,a),dir=sub(q,p),h=cross(dir,ac),det=dot(ab,h);
    if(Math.abs(det)<1e-13)return false;
    const s=sub(p,a),u=dot(s,h)/det;
    if(u<=0||u>=1)return false;
    const k=cross(s,ab),v=dot(dir,k)/det,t=dot(ac,k)/det;
    return v>0 && u+v<1 && t>0 && t<1;
  }
  const crosses=(a,b)=>a.some((p,i)=>pierces(p,a[(i+1)%3],b));
  assert.ok(faces.length>20);
  for(const phase of [14,38]){
    const actor={...poses.run.actor,walk:phase*Math.PI/24,neckDrop:CharacterFit.drop()};
    const palette=DualQuaternion.pack(SkinRig.pose(actor,time).matrices);
    for(const build of [-1,-.86,0,1]){
      const points=shape(build,palette), posed=faces.map(t=>t.map(i=>points[i]));
      const range=posed.map(face=>{
        const x=face.map(p=>p[0]),y=face.map(p=>p[1]),z=face.map(p=>p[2]);
        return [Math.min(...x),Math.max(...x),Math.min(...y),Math.max(...y),Math.min(...z),Math.max(...z)];
      });
      for(let i=0;i<faces.length;i++)for(let j=i+1;j<faces.length;j++){
        const a=range[i],b=range[j];
        if(a[1]<b[0]||b[1]<a[0]||a[3]<b[2]||b[3]<a[2]||a[5]<b[4]||b[5]<a[4])continue;
        if(faces[i].some(v=>faces[j].includes(v)))continue;
        if(crosses(posed[i],posed[j]) || crosses(posed[j],posed[i]))
          assert.fail('Inseam crossing at phase '+phase+'/48, build '+build);
      }
    }
  }
});
