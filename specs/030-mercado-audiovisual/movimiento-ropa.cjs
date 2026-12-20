/* Write posed hand and garment vertices for the fixed free-gait BVH sample.
 * Use the bind, weld and clothing rules from the preceding contact checks. */
'use strict';
const fs=require('node:fs'),vm=require('node:vm'),{Readable}=require('node:stream');
const {D}=require(process.cwd()+'/tests/helpers/sidearm_sight.cjs');
const {garment,folds,mesh,shape,positions,sha256}=require(process.cwd()+'/specs/026-contacto-manos/brazos.cjs');
const file=process.argv[2],config=JSON.parse(process.argv[3]);
vm.runInThisContext(fs.readFileSync(file,'utf8'));
const R=D.SkinRig;
function* stream(){
 const parts=[],topology={};
 for(const [part,mat] of [['skin',0],['nails',0],['face',40],['jacket',54],['shirt',55],['jeans',56],['jacket',31],['pants',32]]){
  const data=mat===0?D.Realism.decode(D.PlayerHands[part]):mat===40?D.Realism.decode(D.HeroAsset.parts.find(p=>p.name==='face')):garment(part,mat>50);
  if(mat===40)D.Realism.fitFace(data);
  if(mat===31)folds(data);
  const m=mesh(data);
  parts.push({...m,mat});
  topology[mat+part]={f:m.faces,v:m.vertices.map(v=>[v.p[0],v.p[1],v.arm,+v.lining])};
 }
 yield Buffer.from(JSON.stringify({topology,rig:sha256(fs.readFileSync(file))})+'\n');
 for(const [preset,build,outfit] of config.profiles){
  const look={...D.Appearance.presets.find(p=>p.id===preset).look,build,outfit};
  const prepared=parts.filter(({mat})=>mat===0||mat===40||(mat<50)===!!outfit)
    .map(m=>m.mat===0?m.vertices:shape(m,look,m.mat));
  for(const [name,moveSpeed,crouch] of config.conditions){
   const sprintBlend=moveSpeed>5?1:0,hz=D.NaturalMotion.gait(moveSpeed,sprintBlend,crouch).hz;
   for(let i=0;i<config.frames;i++){
    const walk=2*Math.PI*i/config.frames,time=hz?i/config.frames/hz:i/config.frames*10;
    const {matrices}=R.pose({neckDrop:D.CharacterFit.drop(look.neckLength),moveSpeed,sprintBlend,crouch,walk},time);
    const q={dq:D.DualQuaternion.pack(matrices),controls:D.JacketFit.pose(matrices,build)};
    for(const v of prepared)yield positions(v,q);
   }
  }
 }
}
Readable.from(stream()).pipe(process.stdout);
