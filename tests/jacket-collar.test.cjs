'use strict';
const assert = require('node:assert/strict');
const test = require('node:test');
const fs = require('node:fs');
const vm = require('node:vm');
const {D, R, scene} = require('./helpers/sidearm_sight.cjs');
for (const module of ['dual-quaternion', 'player-outfit-data', 'jacket-fit']) {
  vm.runInThisContext(fs.readFileSync('src/'+module+'.js', 'utf8'));
}
const jacket = D.PlayerOutfitData.parts.find(p=>p.name==='jacket');
const raw = D.PlayerOutfitData.decode(jacket);
const fitted = D.JacketFit.fit(raw.slice());
const nomada = D.Appearance.presets.find(p=>p.id==='nomada').look;

// Locate the source triangle across UV splits, before any fitting. Its narrow
// end used to turn inside out as the left shoulder rose during the reload.
const seam = [[-1805,15340,-271],[-1266,15446,-265],[-1311,15420,-282]];
function findFace() {
  for (let i=0; i<raw.length; i+=48) {
    const corners=[i,i+16,i+32];
    const match=seam.map(xyz=>corners.find(j=>xyz.every((x,k)=>Math.round(raw[j+k]*1e4)===x)));
    if (match.every(j=>j!==undefined)) return match;
  }
  assert.fail('missing shoulder/collar triangle');
}
const triangle = findFace();

function reloadPalette(sim, look, fraction) {
  sim.appearance=look;
  sim.equipment=D.Equipment.initial();
  sim.equipWeapon('rifle');
  const e=sim.equipment;
  e.aimWeight=.2;
  e.handling.ready=1;
  e.handling.rifleAim=e.aimWeight;
  e.reloading=(1-fraction)*D.Equipment.get('rifle').reload;
  e.reloadId='rifle';
  const tracker=new D.MotionTracker(144);
  const track=actor=>tracker.update('player',actor,sim.time,false);
  const player=track(sim.player);
  const mount=D.WeaponHandling.present(sim,player);
  const actor=track(D.WeaponHandling.actor(player,mount,e));
  const drop=D.CharacterFit.drop(look.neckLength);
  const {matrices}=R.pose({...actor,neckDrop:drop},sim.time);
  return {drop,matrices,palette:D.DualQuaternion.pack(matrices)};
}

function checkFace(sim, look, fraction) {
  const {drop,matrices,palette}=reloadPalette(sim,look,fraction);
  const controls=D.JacketFit.pose(matrices,look.build);
  const [a,b,c]=triangle.map(i=>{
    const bind=fitted.subarray(i,i+3), joints=fitted.subarray(i+8,i+12), weights=fitted.subarray(i+12,i+16);
    const shape=D.Appearance.shapePoint(bind,54,look.build,look.face,look.neck);
    const p=D.DualQuaternion.transform(palette,D.CharacterFit.point(shape,drop),joints,weights);
    return D.JacketFit.motion(controls,p,bind,joints,weights);
  });
  // Signed altitude projected onto the chest's horizontal plane. A positive
  // margin catches a collapsed fold even before two unrelated faces cross.
  const edge=b.map((x,i)=>x-a[i]);
  const normal=D.cross(edge,c.map((x,i)=>x-a[i]));
  const up=matrices.subarray(2*16+4,2*16+7);
  const height=1000*D.dot(normal,up)/Math.hypot(...edge);
  assert.ok(height>1, 'collar margin '+height+' mm at '+fraction+' with '+JSON.stringify(look));
  return height;
}

test('the back collar stays open at the start of the factory Nómada reload',()=>{
  const sim=scene('rifle');
  for (const t of [.02,.001,.012,.016,.021,.045,.07,.52,.995]) checkFace(sim,nomada,t);
});

test('raising the shoulder preserves the collar triangle across body and neck sizes',t=>{
  const sim=scene('rifle');
  const sweep=process.env.DC_COLLAR_SWEEP==='1';
  const builds=sweep?Array.from({length:201},(_,i)=>(i-100)/100):[-1,-.25,0,.5,1];
  const lengths=sweep?[-1,-.5,0,.5,1]:[-1,0,1];
  let minimum=Infinity, count=0;
  for (const build of builds) for (const neckLength of lengths) {
    for (const neck of [-1,0,1]) {
      minimum=Math.min(minimum,checkFace(sim,{...nomada,build,neckLength,neck},.02));
      count++;
    }
  }
  t.diagnostic(count+' combinations, minimum collar margin '+minimum.toFixed(4)+' mm');
});
