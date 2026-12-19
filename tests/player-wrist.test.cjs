'use strict';
const assert=require('node:assert/strict'), test=require('node:test');
const fs=require('node:fs'), vm=require('node:vm');
const {D,R,samples,localPoint}=require('./helpers/thenar_surfaces.cjs');
const {shapeSDF,shapes}=require('./helpers/finger_surfaces.cjs');
D.Renderer=class {};
vm.runInThisContext(fs.readFileSync('src/realism-renderer.js','utf8'));
const part=D.HeroAsset.parts.find(p=>p.name==='skin');
const raw=D.Realism.decode(part,false), fitted=D.Realism.decode(part);
const xyz=(a,i)=>Array.from(a.subarray(i,i+3));
const key=p=>p.map(x=>Math.round(x*10000)).join();


// Intersect the actual triangles rather than measuring a convenient ring of vertices.
function thickness(side,y) {
  let lo=Infinity, hi=-Infinity;
  for(let i=0;i<fitted.length;i+=48){
    if(side*fitted[i]<0)continue;
    for(let j=0;j<3;j++){
      const a=i+16*j,b=i+16*((j+1)%3);
      if((fitted[a+1]<=y)===(fitted[b+1]<=y))continue;
      const t=(y-fitted[a+1])/(fitted[b+1]-fitted[a+1]);
      const x=fitted[a]+t*(fitted[b]-fitted[a]);
      lo=Math.min(lo,x);hi=Math.max(hi,x);
    }
  }
  return hi-lo;
}

test('wrist flows from the palm to the cuff without a thin waist',()=>{
  for(const side of [-1,1]){
    const palm=thickness(side,.836);
    for(const y of [.856,.862,.868,.874,.880,.884]){
      const width=thickness(side,y);
      assert.ok(width>.90*palm && width<1.15*palm,side+' at '+y+' m, thickness '+width);
    }
  }
});

test('fitting the wrists preserves finger and contact vertices, UVs, weights and shared normals',()=>{
  const points=new Map();
  for(let i=0;i<raw.length;i+=16){
    const p=xyz(raw,i),q=xyz(fitted,i),n=xyz(fitted,i+3),id=key(p);
    const finger=[0,1,2,3].some(j=>raw[i+8+j]>=19&&raw[i+12+j]>0);
    if(finger||p[1]<=.845)assert.deepEqual(q,p);
    assert.ok(Math.hypot(...q.map((x,k)=>x-p[k]))<.009);
    assert.ok(Math.abs(Math.hypot(...n)-1)<1e-5);
    for(let j=i+6;j<i+16;j++)assert.equal(fitted[j],raw[j]);
    if(points.has(id))assert.deepEqual(points.get(id),{q,n});
    points.set(id,{q,n});
  }
});

test('both wrist surfaces keep their triangle orientation in bind space',()=>{
  function normal(data,i){
    const a=xyz(data,i),edge=j=>xyz(data,i+j).map((v,k)=>v-a[k]);
    return D.cross(edge(16),edge(32));
  }
  for(let i=0;i<raw.length;i+=48){
    const before=normal(raw,i),after=normal(fitted,i);
    if(D.dot(before,before)>1e-22)assert.ok(D.dot(before,after)>0,'turned triangle '+i/48);
  }
});

// Existing thumb tests use the recorded source cohort. Follow those same samples
// to their decoded locations before checking the moving contact envelopes.
test('the fitted wrist clears the support grip and held magazine',()=>{
  const points=new Map();
  for(let i=0;i<raw.length;i+=16)points.set(key(xyz(raw,i)),xyz(fitted,i));
  const s=new D.Simulation(new D.World(1337));
  Object.assign(s.player,{x:0,z:0,yaw:0,car:null,crouch:1});s.time=1.25;
  for(const id of ['smg','rifle','sniper'])for(const phase of [0,.32,.52,.72]){
    s.equipment=D.Equipment.initial();s.equipWeapon(id);
    const e=s.equipment;
    Object.assign(e,{aimWeight:1,aiming:true,pitch:.3});
    if(phase)Object.assign(e,{reloadId:id,reloading:(1-phase)*D.Equipment.get(id).reload});
    const mount=D.Equipment.mount(s),actor=D.WeaponHandling.actor(s.player,mount,s.equipment);
    const pose=R.pose(actor,s.time),palette=D.DualQuaternion.pack(pose.matrices);
    const item=phase?'magazine':'fore';
    let clearance=Infinity;
    for(const v of samples.L){
      const p=points.get(key(v.p));
      const q=localPoint(s,mount,pose,palette,{...v,p},item);
      clearance=Math.min(clearance,shapeSDF(q,shapes[item]));
    }
    assert.ok(Number.isFinite(clearance)&&clearance>-.001,id+' at '+phase+', clearance '+clearance);
  }
});
