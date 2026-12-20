/* Output bind topology and posed triangles for the optical equipment BVH check.
 * Run from the checkout being compared, via brazos.py. */
'use strict';
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const {createHash} = require('node:crypto');
const {Readable} = require('node:stream');
const {D, R, scene} = require(process.cwd() + '/tests/helpers/sidearm_sight.cjs');
D.Renderer = class {};
for (const name of ['fitted-cloth-relief','garment-fit', 'realism-renderer', 'player-outfit-data', 'jacket-fit']) {
  let code=fs.readFileSync('src/'+name+'.js','utf8');
  // Expose the existing private relief sampler only in the isolated QA process.
  if(name==='realism-renderer'){
    const api='D.Realism={decode,fitFace};';
    assert.ok(code.includes(api),'Check the Realism module exports');
    code=code.replace(api,'D.Realism={decode,fitFace,clothRelief};');
  }
  vm.runInThisContext(code);
}
const cli = require.main === module;
const sim = cli ? scene('binoculars') : null, tracker = new D.MotionTracker(4);
const sha256=bytes=>createHash('sha256').update(bytes).digest('hex');
const stages=!cli||process.argv[2]==='--motion'?null:JSON.parse(process.argv[2]);
const prop=D.EquipmentGeometry.build('binoculars');
function pose(look, crouch, aimWeight, pitch, ticks=0) {
  sim.time = 1.25;
  Object.assign(sim.player, {x:4, z:36, yaw:0, y:0, vy:0, vx:0, vz:0, car:null,
    moveSpeed:0, walk:0, crouch, sprintBlend:0, seatBlend:0, seated:false, health:100});
  sim.appearance = {...look};
  sim.equipment = D.Equipment.initial();
  assert.ok(sim.equipWeapon('binoculars'));
  const e = sim.equipment;
  Object.assign(e, {aimWeight, aiming:false, pitch});
  if(ticks)D.WeaponHandling.beginEquip(sim); // Seed lastPitch before advancing.
  e.handling.ready = 1;
  e.handling.kick = 0;
  // SPEC-027 can replay a sample of the native raise/release cycle.
  // Five-field poses remain at their supplied weight and original time.
  for(let tick=1;tick<=ticks;tick++){
    sim.time+=1/60;
    sim.equipmentStep(1/60,{aim:tick<=75});
  }
  tracker.clear();
  const track = n => tracker.update('player', n, sim.time, false);
  const player = track(sim.player);
  const mount = D.WeaponHandling.present(sim, player);
  const actor = track(D.WeaponHandling.actor(player, mount, e));
  const neckDrop = D.CharacterFit.drop(look.neckLength);
  const {matrices, rootY, scale} = R.pose({...actor, neckDrop}, sim.time);
  // Put the prop in the same actor-space coordinates as the DQ surfaces.
  const optics=[];
  for(const part of prop)for(let i=0;i<part.data.length;i+=8){
    const [x,y,z]=mount.partPoint(part.role,part.data.slice(i,i+3));
    optics.push((x-actor.x)/scale,(y-rootY)/scale,(z-actor.z)/scale);
  }
  return {hash:sha256(matrices), optics:Buffer.from(Float32Array.from(optics).buffer),
    dq:D.DualQuaternion.pack(matrices), controls:D.JacketFit.pose(matrices,look.build)};
}
function garment(name, urban) {
  if (urban) {
    const part = D.PlayerOutfitData.parts.find(p => p.name === name);
    const data = D.PlayerOutfitData.decode(part);
    if (name === 'jacket') D.JacketFit.fit(data);
    if (name === 'shirt') D.JacketFit.frontSeam(data);
    if (name === 'jeans') D.GarmentFit.jeans(data, true);
    return data;
  }
  const data = D.Realism.decode(D.HeroAsset.parts.find(p => p.name === name));
  if (name === 'pants') {
    D.GarmentFit.jeans(data, false);
    D.GarmentFit.knees(data);
    D.GarmentFit.lining(data);
  }
  D.GarmentFit.hem(data, name);
  return data;
}

// Match renderer.js relief and fullness in the fitted sleeve, including the transferred cloth texture.
function folds(data) {
  const field=D.Realism.clothRelief(data,'jacket');
  for(let i=0;i<data.length;i+=16){
    const y=data[i+1], side=Math.sign(data[i]), k=field[i/4]*(.23/127);
    data[i]+=(data[i]-side*(.2538-(y-1.135)*.125))*k;
    data[i+2]*=1+k;
    if(Math.abs(data[i])>.19&&y>.965&&y<1.235){
      const t=(y-.965)/.270, f=.205*(4*t*(1-t))**2*(.69+.13*Math.cos((y-.965)*93+data[i+2]*30+side*.53));
      data[i]+=(data[i]-side*(.256-(y-1.10)*.072))*f;
      data[i+2]*=1+f;
    }
  }
}
function mesh(data) {
  const vertices=[],faces=[],ids=new Map();
  for(let i=0;i<data.length;i+=48){
    const face=[i,i+16,i+32].map(j=>{
      const p=data.subarray(j,j+3),bones=data.subarray(j+8,j+12),weights=data.subarray(j+12,j+16);
      const key=[...p,...bones,...weights].join();
      if(!ids.has(key)){
        ids.set(key,vertices.length);
        const arm=bones.reduce((u,b,h)=>u+([5,6,7,11,12,13].includes(b)?weights[h]:0),0);
        const lining=weights[0]===1 && bones[0]===(p[0]<0?7:13);
        vertices.push({p,bones,weights,arm,lining});
      }
      return ids.get(key);
    });
    if(new Set(face).size===3)faces.push(face);
  }
  return {vertices,faces};
}
function shape(mesh, look, material) {
  const neckDrop = D.CharacterFit.drop(look.neckLength);
  return mesh.vertices.map(({p, bones, weights}) => {
    let bind = D.Appearance.shapePoint(Array.from(p), material, look.build, look.face, look.neck);
    if (material === 54) bind = D.JacketFit.flex(bind, bones, weights, look.build, 0);
    return {p, bones, weights, bind:D.CharacterFit.point(bind, neckDrop), flex:material === 54};
  });
}

function positions(vertices, q) {
  const frame = new Float32Array(3 * vertices.length);
  vertices.forEach(({p, bind, bones, weights, flex}, i) => {
    let v = D.DualQuaternion.transform(q.dq, bind || p, bones, weights);
    if (flex) v = D.JacketFit.motion(q.controls, v, p, bones, weights);
    frame.set(v, 3*i);
  });
  return Buffer.from(frame.buffer);
}

function* stream(){
 const parts={};
 for(const [part,mat] of [['skin',0],['nails',0],['face',40],['jacket',54],['shirt',55],['jacket',31],['pants',32]]){
   const data=mat===0?D.Realism.decode(D.PlayerHands[part]):mat===40?D.Realism.decode(D.HeroAsset.parts.find(p=>p.name==='face')):garment(part,mat>50);
   if(mat===40)D.Realism.fitFace(data);
   if(mat===31)folds(data);
   const m=mesh(data);
   parts[mat+part]={...m,mat};
 }
 const header={};
 for(const [k,m] of Object.entries(parts))header[k]={v:m.vertices.map(v=>[v.p[0],v.p[1],v.arm,+v.lining]),f:m.faces};
 header.optics={f:Array.from({length:prop.reduce((n,p)=>n+p.data.length/24,0)},(_,i)=>[3*i,3*i+1,3*i+2])};
 yield Buffer.from(JSON.stringify({
   handlingSha256:sha256(fs.readFileSync('src/weapon-handling.js')),
   topology:header
 })+'\n');
 let prepared={},last;
 for(const [preset,build,crouch,pitch,aim,ticks] of stages){
  const look={...D.Appearance.presets.find(p=>p.id===preset).look,build,outfit:preset==='nomada'?0:1};
  assert.ok(D.Appearance.valid(look));
  const q=pose(look,crouch,aim,pitch,ticks);
  if(last!==preset+build){
   prepared={};
   for(const [name,m] of Object.entries(parts)){
    if(m.mat!==0&&m.mat!==40&&(m.mat<50)!==!!look.outfit)continue;
    prepared[name]=m.mat===0?m.vertices:shape(m,look,m.mat);
   }
   last=preset+build;
  }
  yield Buffer.from(q.hash,'hex');
  yield q.optics;
  for(const vertices of Object.values(prepared))yield positions(vertices,q);
 }
}
// Six controlled raise/release cycles. Evaluate the actual mount per tick,
// separately from the fixed WebGL comparison poses in the binary stream.
function motion(){
  const sub=(a,b)=>a.map((v,i)=>v-b[i]);
  const angle=(a,b)=>Math.acos(D.clamp(D.dot(D.normalize(a),D.normalize(b)),-1,1))*180/Math.PI;
  const distance=(p,r)=>1000*Math.hypot(...sub(p,r));
  const cycles=[];
  const s=scene('binoculars'),initialPlayer={...s.player};
  for(const crouch of [0,1])for(const pitch of [-.75,0,.75]){
    Object.assign(s.player,initialPlayer,{x:4,z:36,y:0,yaw:0,crouch});
    Object.assign(s.equipment,{pitch,aimWeight:0});
    D.WeaponHandling.beginEquip(s).ready=1;
    s.time=1.25;
    const prior={},max={},cycle={crouch,pitch,max,initialElbowStepsMm:[],releaseElbowStepsMm:[]};
    cycles.push(cycle);
    for(let tick=0;tick<=150;tick++){
      if(tick){s.time+=1/60;s.equipmentStep(1/60,{aim:tick<=75});}
      const mount=D.WeaponHandling.present(s),actor=D.WeaponHandling.actor(s.player,mount,s.equipment);
      const q=R.pose(actor,s.time);
      const steps=[];
      for(const side of ['L','R']){
        const point=(name,p)=>{
          const i=R.ids[name+side];
          return R.transform(q.matrices.subarray(16*i,16*i+16),p||R.bones[i][2]);
        };
        const shoulder=point('upperArm'),elbow=point('forearm'),wrist=point('hand');
        const centre=point('hand',[side==='L'?-.2637:.2637,.827,.006]);
        const upper=sub(elbow,shoulder),lower=sub(wrist,elbow),palm=sub(centre,wrist);
        const prev=prior[side];
        if(prev){
          const values={
            armElevationDeg:angle(upper,[0,-1,0]),shoulderStepDeg:angle(prev.upper,upper),
            elbowBendDeg:angle(upper,lower),elbowStepMm:distance(prev.elbow,elbow),
            wristBendDeg:angle(lower,palm),wristStepMm:distance(prev.wrist,wrist),
            handStepDeg:angle(prev.palm,palm)
          };
          for(const [name,value] of Object.entries(values)){
            assert.ok(Number.isFinite(value));
            if(!max[name]||value>max[name].value)max[name]={value,tick,side};
          }
          steps.push(values.elbowStepMm);
        }
        prior[side]={upper,elbow,wrist,palm};
      }
      if(tick>0&&tick<=5)cycle.initialElbowStepsMm.push(steps);
      if(tick>75&&tick<=81)cycle.releaseElbowStepsMm.push(steps);
    }
  }
  return cycles;
}

if(!cli)module.exports={garment,folds,mesh,shape,positions,sha256};
else if(stages)Readable.from(stream()).pipe(process.stdout);
else console.log(JSON.stringify(motion(),(_,v)=>typeof v==='number'?Number(v.toFixed(5)):v));
