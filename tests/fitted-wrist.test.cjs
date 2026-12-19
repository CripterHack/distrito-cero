'use strict';
const test=require('node:test'), assert=require('node:assert/strict');
const fs=require('node:fs'),vm=require('node:vm');
const {D,R,scene}=require('./helpers/sidearm_sight.cjs');
D.Renderer=class {};
for(const file of ['garment-fit','realism-renderer']){
  vm.runInThisContext(fs.readFileSync('src/'+file+'.js','utf8'));
}
const look=D.Appearance.presets.find(p=>p.id==='aurora').look;
const original=D.Realism.decode(D.HeroAsset.parts.find(p=>p.name==='jacket'));
const coat=original.slice();
D.GarmentFit.hem(coat,'jacket');
const hands=D.Realism.decode(D.PlayerHands.skin);

function palette(phase){
  const sim=scene('rifle');
  sim.appearance={...look};
  sim.equipment=D.Equipment.initial();
  sim.equipWeapon('rifle');
  const e=sim.equipment;
  e.aimWeight=phase?.2:1;
  e.aiming=!phase;
  e.handling.ready=1;
  e.handling.rifleAim=e.aimWeight;
  if(phase){
    e.reloadId='rifle';
    e.reloading=(1-phase)*D.Equipment.get('rifle').reload;
  }
  const tracker=new D.MotionTracker(144);
  const track=n=>tracker.update('player',n,sim.time,false);
  const player=track(sim.player), mount=D.WeaponHandling.present(sim,player);
  const actor=track(D.WeaponHandling.actor(player,mount,e));
  const neckDrop=D.CharacterFit.drop(look.neckLength);
  return D.DualQuaternion.pack(R.pose({...actor,neckDrop},sim.time).matrices);
}

const sub=(u,v)=>[u[0]-v[0],u[1]-v[1],u[2]-v[2]];
// Segment versus triangle in either direction. Ignore coplanar edges, since
// this regression targets skin actually emerging from the outside of the coat.
function crosses(start,end,[a,b,c]){
  const d=sub(end,start), u=sub(b,a), v=sub(c,a);
  const p=D.cross(d,v), det=D.dot(u,p);
  if(Math.abs(det)<1e-14)return false;
  const delta=sub(start,a), s=D.dot(delta,p)/det;
  if(s<0||s>1)return false;
  const q=D.cross(delta,u), t=D.dot(d,q)/det;
  if(t<0||s+t>1)return false;
  const k=D.dot(v,q)/det;
  return k>0&&k<1;
}
function triangles(data,side,dq){
  const out=[];
  for(let i=0;i<data.length;i+=48){
    if(data[i]*side<0)continue;
    const corners=[i,i+16,i+32];
    // The tapered return below 884 mm intentionally intersects the wrist.
    if(data===coat && (corners.some(j=>data[j+1]<.884)||corners.every(j=>data[j+1]>.96)))continue;
    if(data===hands && corners.every(j=>data[j+1]<.83))continue;
    const points=corners.map(j=>{
      const p=Array.from(data.subarray(j,j+3));
      const bind=data===coat?D.Appearance.shapePoint(p,31,look.build):p;
      return D.DualQuaternion.transform(dq,bind,data.subarray(j+8,j+12),data.subarray(j+12,j+16));
    });
    const bounds=[0,1,2].map(k=>{
      const values=points.map(p=>p[k]);
      return [Math.min(...values),Math.max(...values)];
    });
    out.push({points,bounds});
  }
  return out;
}
function intersect(a,b){
  for(let i=0;i<3;i++){
    if(a.bounds[i][1]<b.bounds[i][0]||b.bounds[i][1]<a.bounds[i][0])return false;
  }
  for(let i=0;i<3;i++){
    const j=(i+1)%3;
    if(crosses(a.points[i],a.points[j],b.points)||crosses(b.points[i],b.points[j],a.points))return true;
  }
  return false;
}

for(const [side,phase] of [[-1,.32],[1,.52],[1,0]]){
  test('Aurora wrist stays under the fitted sleeve at '+(phase||'aim'),()=>{
    const dq=palette(phase);
    const sleeve=triangles(coat,side,dq),wrist=triangles(hands,side,dq);
    assert.ok(sleeve.length>100&&wrist.length>500);
    let pairs=0;
    for(const a of sleeve)for(const b of wrist)if(intersect(a,b))pairs++;
    assert.equal(pairs,0,'skin pierces fitted cuff');
  });
}

test('the fitted trim follows the same wrist curve as the sleeve without moving the hips',()=>{
  const source=D.Realism.decode(D.HeroAsset.parts.find(p=>p.name==='pants'));
  const trim=source.slice();
  D.GarmentFit.hem(trim,'pants');
  R.validate(trim);
  for(const [data,raw,count] of [[trim,source,1416],[coat,original,2027]]){
    let corners=0;
    for(let i=0;i<raw.length;i+=16){
      const hand=raw[i]<0?7:13;
      const bones=[raw[i+8],raw[i+9]],y=raw[i+1];
      if(y>=.96||!bones.includes(hand)||!bones.includes(hand-1)){
        for(let k=8;k<16;k++)assert.equal(data[i+k],raw[i+k]);
        continue;
      }
      corners++;
      for(let k=0;k<8;k++)assert.equal(data[i+k],raw[i+k]);
      const t=(y-.83)/.14;
      const share=data[i+8]===hand?data[i+12]:data[i+13];
      assert.ok(Math.abs(share-(1-t*t*(3-2*t)))<1e-6,'detached wrist layer at '+y);
    }
    assert.equal(corners,count);
  }
});
