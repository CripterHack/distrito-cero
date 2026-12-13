'use strict';
const {test}=require('node:test'),assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm');
vm.runInThisContext(fs.readFileSync('src/core.js','utf8'));
DC.Simulation=class {};
vm.runInThisContext(fs.readFileSync('src/appearance.js','utf8'));
const fit=(p,face,build=0,neck=0)=>DC.Appearance.shapePoint(p,40,build,face,neck);
const distance=(a,b)=>Math.hypot(...a.map((v,i)=>v-b[i]));
test('face width leaves the moving lid margin, hairline, ear and nape anchored',()=>{
 for(const p of [[.03365,1.6669,.102],[.021,1.663,.096],[.06,1.71,.066],[.083,1.644,.011],[.045,1.585,-.036]]){
  for(const build of [-1,1])for(const neck of [-1,1]){
   const a=fit(p,-1,build,neck),b=fit(p,1,build,neck);
   assert.ok(distance(a,b)<1e-8,JSON.stringify({p,a,b}));
  }
 }
});
test('a sweep changes jaw, cheek, chin and nose independently of tint, without jumps or reversal',()=>{
 const landmarks=[
  [[.053,1.598,.050],0,.010],[[.045,1.631,.092],0,.004],
  [[0,1.564,.112],2,.005],[[0,1.629,.135],2,.006],
  [[.014,1.626,.116],0,.002]
 ];
 for(const [p,axis,travel] of landmarks){
  for(const build of [-1,0,1])for(const neck of [-1,0,1]){
   const a=fit(p,-1,build,neck),b=fit(p,1,build,neck);
   assert.ok(b[axis]-a[axis]>=travel,JSON.stringify({p,a,b}));
   let previous=a;
   for(let i=-99;i<=100;i++){
    const q=fit(p,i/100,build,neck),mirror=fit([-p[0],p[1],p[2]],i/100,build,neck);
    assert.ok(q[axis]>previous[axis]&&distance(q,previous)<.00025);
    assert.ok(distance(q,[-mirror[0],mirror[1],mirror[2]])<1e-9);
    previous=q;
   }
  }
 }
});
test('jaw and upper neck maintain a transition even on a broad build with a narrow face',()=>{
 const neckX=y=>fit([.064,y,-.013],-1,1,1)[0];
 assert.ok(neckX(1.568)<neckX(1.52)-.004);
});
test('fine head corrects every UV copy of the five contact points without changing its rig',()=>{
 for(const name of ['character-motion','skin-rig','hero-asset'])vm.runInThisContext(fs.readFileSync('src/'+name+'.js','utf8'));
 DC.Renderer=class {};
 vm.runInThisContext(fs.readFileSync('src/realism-renderer.js','utf8'));
 const data=DC.Realism.decode(DC.HeroAsset.parts.find(p=>p.name==='face'));
 const before=data.slice();
 DC.Realism.fitFace(data);
 const counts=[0,0,0,0,0];
 for(let i=0;i<data.length;i+=16){
  const [x,y,z]=Array.from(before.subarray(i,i+3),v=>Math.round(v*10000));
  if(x===505&&y===15017&&z===-569){before[i]=.0504;counts[4]++;}
  if(x===-405&&y===15806&&z===253){before[i]=-.0399;counts[0]++;}
  if(x===240&&y===15949&&z===1024){before[i+2]=.1025;counts[1]++;}
  if(Math.abs(x)===335&&y===15764&&z===333){
   before[i]=Math.sign(x)*.0331;before[i+2]=.0329;counts[x<0?2:3]++;
  }
 }
 assert.deepEqual(counts,[6,6,7,5,6]);
 assert.deepEqual(data,before);
});
