'use strict';
const assert=require('node:assert/strict'), test=require('node:test');
const fs=require('node:fs'), vm=require('node:vm');
const {D,R,samples,localPoint}=require('./helpers/thenar_surfaces.cjs');
const {shapeSDF,shapes}=require('./helpers/finger_surfaces.cjs');
D.Renderer=class {};
vm.runInThisContext(fs.readFileSync('src/realism-renderer.js','utf8'));
const fitted=D.Realism.decode(D.PlayerHands.skin);
const xyz=(a,i)=>Array.from(a.subarray(i,i+3));

// Intersect the actual triangles. The thumb now projects past the central
// palm, so use the z=0 section for that reference, full breadth at the cuff.
function thickness(side,y,central=false) {
  let lo=Infinity, hi=-Infinity;
  for(let i=0;i<fitted.length;i+=48){
    if(side*fitted[i]<0)continue;
    const section=[];
    for(let j=0;j<3;j++){
      const a=i+16*j,b=i+16*((j+1)%3);
      if((fitted[a+1]<=y)===(fitted[b+1]<=y))continue;
      const t=(y-fitted[a+1])/(fitted[b+1]-fitted[a+1]);
      const at=k=>fitted[a+k]+t*(fitted[b+k]-fitted[a+k]);
      section.push([at(0),at(2)]);
    }
    if(section.length===0)continue;
    const [[x,z],[u,w]]=section;
    if(central){
      if((z<0)===(w<0))continue;
      const p=x-z*(u-x)/(w-z);
      lo=Math.min(lo,p);hi=Math.max(hi,p);
    }else{
      lo=Math.min(lo,x,u);hi=Math.max(hi,x,u);
    }
  }
  return hi-lo;
}

test('wrist flows from the palm to the cuff without a thin waist',()=>{
  for(const side of [-1,1]){
    const palm=thickness(side,.836,true);
    assert.ok(palm>.028&&palm<.034);
    let prev;
    for(const y of [.856,.862,.868,.874,.880,.884,.891]){
      const width=thickness(side,y);
      assert.ok(width>.90*palm && width<1.15*palm,side+' at '+y+' m, thickness '+width);
      if(prev)assert.ok(Math.abs(width-prev)<.002);
      prev=width;
    }
  }
});

test('skin and nail normals agree across UV seams and mirror with the weights',()=>{
  const normals=new Map();
  for(const data of [fitted,D.Realism.decode(D.PlayerHands.nails)]){
    for(let i=0;i<data.length;i+=16){
      const key=xyz(data,i).join(),n=xyz(data,i+3);
      assert.ok(Math.abs(Math.hypot(...n)-1)<1e-5);
      if(normals.has(key))assert.deepEqual(normals.get(key),n);
      normals.set(key,n);
      if(i>=data.length/2)continue;
      const other=data.length/2+i+32-2*(i%48);
      for(let k=0;k<16;k++){
        let v=data[i+k];
        if(k===0||k===3)v=-v;
        if(k>=8&&k<12&&v)v-=v>=34?15:6;
        assert.ok(data[other+k]===v,'reflection differs at '+i+' channel '+k);
      }
    }
  }
});

test('both wrist surfaces keep outward triangle orientation in bind space',()=>{
  for(let i=0;i<fitted.length;i+=48){
    if(fitted[i+1]<.845)continue;
    const a=xyz(fitted,i),edge=j=>xyz(fitted,i+j).map((v,k)=>v-a[k]);
    const face=D.cross(edge(16),edge(32));
    for(const j of [3,19,35])assert.ok(D.dot(face,xyz(fitted,i+j))>0,'turned triangle '+i/48);
  }
});

test('the fitted wrist clears the support grip and held magazine',()=>{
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
      const q=localPoint(s,mount,pose,palette,v,item);
      clearance=Math.min(clearance,shapeSDF(q,shapes[item]));
    }
    assert.ok(Number.isFinite(clearance)&&clearance>-.001,id+' at '+phase+', clearance '+clearance);
  }
});
