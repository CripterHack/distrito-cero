/* Emit posed positions and normals in the binary format of SPEC-023.
 * The game modules and QA helpers belong to the checkout being measured. */
'use strict';
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const {createHash}=require('node:crypto');
const {D,R,scene}=require(process.cwd()+'/tests/helpers/sidearm_sight.cjs');
D.Renderer=class {};
vm.runInThisContext(fs.readFileSync('src/realism-renderer.js','utf8'));
const sim=scene('pistol');
const look=D.Appearance.presets.find(p=>p.id==='nomada').look;
const tracker=new D.MotionTracker(144);
const samples=[];

function prepare(item,crouch,pitch,aimWeight){
  sim.time=1.25;
  sim.appearance={...look};
  Object.assign(sim.player,{x:4,z:36,yaw:0,y:0,vy:0,vx:0,vz:0,car:null,moveSpeed:0,walk:0,crouch,
    sprintBlend:0,seatBlend:0,seated:false,health:100});
  sim.equipment=D.Equipment.initial();
  assert.ok(sim.equipWeapon(item));
  Object.assign(sim.equipment,{pitch,aimWeight});
  sim.equipment.handling.ready=1;
  tracker.clear();
}

function capture(record=true){
  const track=n=>tracker.update('player',n,sim.time,false);
  const player=track(sim.player);
  const mount=D.WeaponHandling.present(sim,player);
  const actor=track(D.WeaponHandling.actor(player,mount,sim.equipment));
  const neckDrop=D.CharacterFit.drop(look.neckLength);
  if(record)samples.push(D.DualQuaternion.pack(R.pose({...actor,neckDrop},sim.time).matrices));
  return mount;
}

function reload(percent,crouch,pitch){
  prepare('pistol',crouch,pitch,.2);
  sim.equipment.ammo.pistol.loaded-=3;
  assert.ok(sim.reloadWeapon());
  sim.equipment.reloading*=1-percent/100;
  if(percent===100)sim.equipment.reloadId=null;
}

const series=[];
const aim=[0,10,20,25,30,40,50,60,70,75,80,90.4,95,100];
for(const crouch of [0,1])for(const pitch of [-.75,0,.75]){
  series.push({action:'binoculars',crouch,pitch,aim});
  for(const percent of aim){
    prepare('binoculars',crouch,pitch,percent/100);
    capture();
  }
}
// Retain the historical forty values and resolve both grip changes more
// closely. The last few percent occur between two old samples.
const phases=[...new Set([0,...Array.from({length:40},(_,i)=>2+2.5*i),
  ...Array.from({length:21},(_,i)=>19+0.5*i),
  ...Array.from({length:13},(_,i)=>94+0.5*i)])].sort((a,b)=>a-b);
const stances=[[0,0],[1,-.75]];
for(const [crouch,pitch] of stances){
  series.push({action:'pistol',crouch,pitch,phases});
  for(const percent of phases){
    reload(percent,crouch,pitch);
    capture();
  }
  switchFromPistol('rifle',crouch,pitch,0,54);
}
// Inspect the second sidearm through the same release and hand clearance
// interval as the point-to-finger test, preserving motion from tick zero.
for(const [crouch,pitch] of stances)switchFromPistol('revolver',crouch,pitch,19,39);

function switchFromPistol(target,crouch,pitch,start,end){
  const ticks=Array.from({length:end-start+1},(_,i)=>i+start);
  series.push({action:'pistol-'+target,crouch,pitch,ticks});
  reload(52,crouch,pitch);
  assert.ok(sim.equipWeapon(target));
  for(let tick=0;tick<=end;tick++){
    if(tick){
      sim.time+=1/60;
      sim.equipmentStep(1/60,{});
    }
    const mount=capture(tick>=start);
    if(!tick)assert.equal(mount.displayItem,'pistol');
    if(tick===end)assert.equal(mount.displayItem,target);
  }
}

const parts=[D.PlayerHands.skin,D.PlayerHands.nails];
const decoded=parts.map(p=>D.Realism.decode(p));
function hand(sign){
  const vertices=[],ids=new Map(),faces=[];
  function vertex(data,i){
    // Preserve coincident positions with different normals or skinning.
    const key=[...data.subarray(i,i+6),...data.subarray(i+8,i+16)].join(',');
    if(!ids.has(key)){
      ids.set(key,vertices.length);
      vertices.push({p:data.slice(i,i+3),n:data.slice(i+3,i+6),
        j:data.slice(i+8,i+12),w:data.slice(i+12,i+16)});
    }
    return ids.get(key);
  }
  for(const data of decoded)for(let i=0;i<data.length;i+=48){
    if(Math.sign(data[i])===sign)faces.push([i,i+16,i+32].map(j=>vertex(data,j)));
  }
  return {vertices,faces};
}
function digest(arrays){
  const hash=createHash('sha256');
  for(const a of arrays)hash.update(a);
  return hash.digest('hex');
}
const hands=[hand(-1),hand(1)];
process.stdout.write(JSON.stringify({
  version:JSON.parse(fs.readFileSync('version.json')).version,series,
  meshSHA256:digest(decoded),paletteSHA256:digest(samples),
  hands:hands.map(h=>({
    count:h.vertices.length,faces:h.faces,
    labels:h.vertices.map(({j,w})=>R.bones[j[w.indexOf(Math.max(...w))]][0])
  }))
})+'\n');
for(const dq of [null,...samples])for(const {vertices} of hands){
  const frame=new Float32Array(6*vertices.length);
  vertices.forEach(({p,n,j,w},i)=>{
    const point=dq?D.DualQuaternion.transform(dq,p,j,w):p;
    frame.set(point,6*i);
    if(dq){
      const end=D.DualQuaternion.transform(dq,[p[0]+n[0],p[1]+n[1],p[2]+n[2]],j,w);
      for(let k=0;k<3;k++)frame[6*i+3+k]=end[k]-point[k];
    }else frame.set(n,6*i+3);
  });
  process.stdout.write(Buffer.from(frame.buffer));
}
