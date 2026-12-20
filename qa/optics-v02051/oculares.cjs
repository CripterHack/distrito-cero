// Run at the checkout corresponding to the recorded WebGL matrices.
'use strict';
const {D,R,eyes}=require('../../tests/helpers/optics-motion.cjs');
const fs=require('node:fs');
const round=n=>+n.toFixed(3);
function inspect(f,k){
 const head=R.ids.head;
 const {origin,axes:basis}=f.prop;
 const root=[f.skin[0],f.rootY,f.skin[2]];
 // Centre of the fitted pupil surface in realism-renderer.js, before applying the rig.
 const bind=D.CharacterFit.point(eyes[k].pupil,D.CharacterFit.drop(f.case.look.neckLength));
 const eye=R.transform(f.bones.slice(16*head,16*head+16),bind);
 const offset=eye.map((v,i)=>v+root[i]-origin[i]);
 const xyz=eyes[k].ocular.map((v,i)=>1000*(v-D.dot(basis[i],offset)));
 return {xyzMm:xyz.map(round),radialMm:round(Math.hypot(xyz[0],xyz[1])),depthMm:round(xyz[2])};
}
const data=JSON.parse(fs.readFileSync(process.argv[2],'utf8'));
const result={centresMm:{},frames:{}};
for(const k of ['L','R'])result.centresMm[k]=eyes[k].ocular.map(v=>round(1000*v));
for(const [key,f] of Object.entries(data.frames)){
 if(f.aim===1&&f.case.sample.pitch===0)result.frames[key]={L:inspect(f,'L'),R:inspect(f,'R')};
}
console.log(JSON.stringify(result));
