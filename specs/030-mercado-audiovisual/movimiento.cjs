/* Compare free gait joints in metres and radians. Pass the reference skin-rig.js
   to use the same measurement on an earlier solver with the same bind layout. */
'use strict';
const fs=require('node:fs'),vm=require('node:vm'),{createHash}=require('node:crypto');
const source=fs.readFileSync(process.argv[2]||'src/skin-rig.js','utf8');
for(const part of ['core','character-motion'])vm.runInThisContext(fs.readFileSync('src/'+part+'.js','utf8'));
vm.runInThisContext(source);
const {SkinRig:R,NaturalMotion:M}=DC;
const diff=(a,b)=>a.map((v,i)=>v-b[i]);
const round=v=>Number(v.toFixed(5));
const range=values=>[Math.min(...values),Math.max(...values)].map(round);
function evaluate(moveSpeed,crouch=0){
 const sprintBlend=moveSpeed>5?1:0,hz=M.gait(moveSpeed,sprintBlend,crouch).hz;
 const rows=[];
 for(let tick=0;tick<120;tick++){
  const walk=tick*Math.PI/60,time=tick/120*(hz?1/hz:10);
  const {matrices,feet}=R.pose({moveSpeed,crouch,sprintBlend,walk},time);
  const matrix=key=>matrices.subarray(R.ids[key]*16,R.ids[key]*16+16);
  const point=key=>R.transform(matrix(key),R.bones[R.ids[key]][2]);
  const yaw=key=>Math.atan2(matrix(key)[8],matrix(key)[10]);
  const shoulder=point('upperArmL'),elbow=point('forearmL'),wrist=point('handL');
  const upper=DC.normalize(diff(elbow,shoulder)),lower=DC.normalize(diff(wrist,elbow));
  rows.push({
   pelvisX:point('pelvis')[0],shoulderZ:shoulder[2],wristZ:wrist[2],
   elbowBend:Math.acos(DC.clamp(DC.dot(upper,lower),-1,1)),
   pelvisYaw:yaw('pelvis'),chestYaw:yaw('chest'),headYaw:yaw('head'),
   reachError:Math.max(feet.L.reachError,feet.R.reachError)
  });
 }
 return Object.fromEntries(Object.keys(rows[0]).map(k=>[k,range(rows.map(row=>row[k]))]));
}
console.log(JSON.stringify({
 rig:createHash('sha256').update(source).digest('hex'),samples:120,
 idle:evaluate(0),walk:evaluate(1.4),jog:evaluate(3.3),run:evaluate(6.2),crouch:evaluate(1.4,1)
},null,2));
