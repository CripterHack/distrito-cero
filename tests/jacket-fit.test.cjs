'use strict';
const assert = require('node:assert/strict');
const fs = require('node:fs');
const test = require('node:test');
const vm = require('node:vm');
const {poses,time} = require('./benchmarks/characters.json');

const ctx = vm.createContext({atob,Math,DC:{Simulation:class {}}});
for (const name of ['core','character-fit','character-motion','skin-rig','dual-quaternion',
                    'occupancy','appearance','player-outfit-data','jacket-fit']) {
  vm.runInContext(fs.readFileSync('src/'+name+'.js','utf8'),ctx);
}
const {PlayerOutfitData,SkinRig,DualQuaternion,Appearance,CharacterFit,dot,cross} = ctx.DC;
const decode = name=>PlayerOutfitData.decode(PlayerOutfitData.parts.find(p=>p.name===name));
const original = decode('jacket'), fitted = original.slice();
ctx.DC.JacketFit.apply(fitted);
const key = (data,i)=>data.subarray(i,i+3).join(',');

test('urban jacket panel adjustment keeps cuffs, shoulder line, shared seams, UVs and skinning',()=>{
  const shared = new Set();
  for (const part of ['shirt','jeans']) {
    const data = decode(part);
    for (let i=0;i<data.length;i+=16) shared.add(key(data,i));
  }
  // Keep the panel adjustment out of the cuff. The separate fitting step
  // recovers its three loops from the original geometry and skinning.
  for (let i=0;i<original.length;i+=48) {
    if (Math.min(original[i+1],original[i+17],original[i+33])<.91) {
      assert.deepEqual(fitted.subarray(i,i+48),original.subarray(i,i+48));
    }
  }
  let moved = 0, flexed = 0;
  for (let i=0;i<fitted.length;i+=16) {
    const y = original[i+1];
    if (y<=.945 || y>=1.395 || shared.has(key(original,i))) {
      assert.deepEqual(fitted.subarray(i,i+16),original.subarray(i,i+16));
    }
    assert.ok(Math.abs(Math.hypot(...fitted.subarray(i+3,i+6))-1)<.0001);
    assert.deepEqual(fitted.subarray(i+6,i+16),original.subarray(i+6,i+16));
    const dx = Math.abs(fitted[i]-original[i]);
    assert.ok(dx<.03);
    if (dx>0) moved++;
    for (const build of [-1,0,1]) {
      const p = Appearance.shapePoint(fitted.subarray(i,i+3),54,build);
      const q = ctx.DC.JacketFit.flex(p,fitted.subarray(i+8,i+12),fitted.subarray(i+12,i+16),build,1);
      if (q[0]!==p[0]) {
        assert.ok(y>1.06 && y<1.395 && !shared.has(key(original,i)));
        assert.ok(Math.abs(q[0]-p[0])<=.015001);
        flexed++;
      }
      assert.equal(q[1],p[1]);
      assert.equal(q[2],p[2]);
    }
  }
  assert.ok(moved>0 && flexed>0);
});

const sub = (a,b)=>[a[0]-b[0],a[1]-b[1],a[2]-b[2]];
// Proper segment/triangle intersections only. Touching an edge is not penetration.
function pierces(p,q,[a,b,c]) {
  const ab = sub(b,a), ac = sub(c,a), dir = sub(q,p), h = cross(dir,ac);
  const det = dot(ab,h);
  if (Math.abs(det)<1e-13) return false;
  const s = sub(p,a), u = dot(s,h)/det;
  if (u<=0 || u>=1) return false;
  const k = cross(s,ab), v = dot(dir,k)/det, t = dot(ac,k)/det;
  return v>0 && u+v<1 && t>0 && t<1;
}
const crosses = (a,b)=>a.some((p,i)=>pierces(p,a[(i+1)%3],b));
function intersections(data,build,palette,seat,neck=0,drop=CharacterFit.drop()) {
  const faces = [], points = new Map();
  for (let i=0;i<data.length;i+=48) {
    const corners = [i,i+16,i+32];
    const face = corners.map(j=>{
      const id = key(data,j);
      if (!points.has(id)) {
        const rest = CharacterFit.point(Appearance.shapePoint(data.subarray(j,j+3),54,build,0,neck),drop);
        const p = ctx.DC.JacketFit.flex(rest,data.subarray(j+8,j+12),data.subarray(j+12,j+16),build,seat);
        points.set(id,palette ? DualQuaternion.transform(palette,p,data.subarray(j+8,j+12),data.subarray(j+12,j+16)) : p);
      }
      return points.get(id);
    });
    const x = face.map(p=>p[0]), y = face.map(p=>p[1]), z = face.map(p=>p[2]);
    if (new Set(face).size<3) continue;
    faces.push({face,low:Math.min(...y),high:Math.max(...y),
      left:Math.min(...x),right:Math.max(...x),front:Math.max(...z),back:Math.min(...z)});
  }
  let count = 0;
  // Include folds within a sleeve and the faces spanning the armhole.
  faces.sort((a,b)=>a.low-b.low);
  for (let i=0;i<faces.length;i++) for (let j=i+1;j<faces.length;j++) {
    const a=faces[i], b=faces[j];
    if (b.low>a.high) break;
    if (b.left>a.right || b.right<a.left || b.front<a.back || b.back>a.front) continue;
    if (a.face.some(p=>b.face.includes(p))) continue;
    if (crosses(a.face,b.face) || crosses(b.face,a.face)) count++;
  }
  return count;
}

test('urban jacket keeps its panels and folds clear at the wheel and across builds and poses',()=>{
  const jacket=ctx.DC.JacketFit.fit(original.slice());
  const actors = {bind:null,idle:poses.idle.actor,walk:poses.walk.actor,run:poses.run.actor,
                  crouch:poses.crouch.actor,seat:{seated:true,seatBlend:1}};
  for (const step of [4,6,7,8,9]) actors['sit'+step]={seated:true,seatBlend:step/10};
  for (const steerAngle of [-.5,-.42,-.3,-.24,0,.24,.3,.42,.5]) {
    const car={x:0,z:0,yaw:0,steerAngle};
    actors['wheel'+steerAngle]={...ctx.DC.carPoint(car,-.38,-.20),yaw:0,y:-.29,seated:true,
      seatBlend:1,handTargets:ctx.DC.VehicleCabin.hands(car)};
  }
  for (const [pose,actor] of Object.entries(actors)) {
    const palette = actor && DualQuaternion.pack(SkinRig.pose({...actor,neckDrop:CharacterFit.drop()},time).matrices);
    for (const build of [0,-1,1]) {
      const count = intersections(jacket,build,palette,actor?.handTargets ? 0 : actor?.seatBlend||0);
      assert.equal(count,0,pose+' build '+build+' has '+count+' non-adjacent crossings');
    }
  }
});

test('sleeve smoothing preserves the collar, cuffs, UVs and shared stitches',()=>{
  const jacket=fitted.slice(), shared=new Set();
  ctx.DC.JacketFit.sleeves(jacket);
  SkinRig.validate(jacket);
  for(const name of ['jeans','shirt']){
    const part=decode(name);
    for(let i=0;i<part.length;i+=16)shared.add(key(part,i));
  }
  let moved=0,reweighted=0;
  for(let i=0;i<jacket.length;i+=16){
    const x=fitted[i],y=fitted[i+1],r=Math.abs(x);
    if(y<=1.015||y>=1.498||r<=.134||shared.has(key(original,i))){
      assert.deepEqual(jacket.subarray(i,i+16),fitted.subarray(i,i+16));
    }
    assert.deepEqual(jacket.subarray(i+3,i+8),fitted.subarray(i+3,i+8));
    const shift=Math.hypot(...sub(jacket.subarray(i,i+3),fitted.subarray(i,i+3)));
    assert.ok(shift<=.007501 && Math.abs(jacket[i]-original[i])<.03);
    if(shift>0)moved++;
    if(jacket.subarray(i+8,i+16).some((v,k)=>v!==fitted[i+8+k])){
      const upper=x<0?5:11;
      assert.ok(y>1.015&&y<1.25);
      assert.deepEqual([jacket[i+8],jacket[i+9]].sort((a,b)=>a-b),[upper,upper+1]);
      assert.ok(jacket[i+12]>=jacket[i+13] && jacket[i+14]===0 && jacket[i+15]===0);
      reweighted++;
    }
  }
  assert.ok(moved && reweighted);
});

const coat=fitted.slice();
ctx.DC.JacketFit.sleeves(coat);
// Reuse the original topology so the evaluated region cannot move out of the test.
const zone=new Map(),links=new Map();
for(let i=0;i<coat.length;i+=48){
  const triangle=[i,i+16,i+32].map(j=>{
    const id=key(coat,j);
    if(!zone.has(id))zone.set(id,j);
    return zone.get(id);
  });
  if(new Set(triangle).size<3)continue;
  for(let j=0;j<3;j++){
    const a=triangle[j],b=triangle[(j+1)%3];
    if(Math.abs(coat[a])+Math.abs(coat[b])<=.304 || coat[a+1]+coat[b+1]<=2.80)continue;
    const id=Math.min(a,b)+','+Math.max(a,b);
    if(!links.has(id))links.set(id,[]);
    links.get(id).push(triangle);
  }
}
const shoulderEdges=Array.from(links.values()).filter(pair=>pair.length===2);
const rounded=coat.slice();
ctx.DC.JacketFit.shoulders(rounded);

test('the urban sleeve tapers into the shoulder at both extremes of build',t=>{
  for(const build of [-1,1]){
    let outer=0;
    for(const i of zone.values()){
      const p=Array.from(rounded.subarray(i,i+3));
      if(Math.abs(p[0])<=.24||p[1]<1.385||p[1]>1.49)continue;
      const [x]=Appearance.shapePoint(p,54,build);
      outer=Math.max(outer,Math.abs(x-p[0]));
    }
    t.diagnostic(`Build ${build}, maximum lateral displacement ${(outer*1000).toFixed(3)} mm`);
    // Keep the outer cap within the 13 mm radial allowance of the upper sleeve.
    assert.ok(outer>0 && outer<.013,'outer sleeve moves '+outer*1000+' mm');
  }
});

test('the shoulder keeps a rounded profile at rest and at both steering locks',t=>{
  assert.equal(shoulderEdges.length,416);
  const actors=[{},...[-.5,0,.5].map(steerAngle=>{
    const car={x:0,z:0,yaw:0,steerAngle};
    return {...ctx.DC.carPoint(car,-.38,-.20),yaw:0,y:-.29,seated:true,seatBlend:1,handTargets:ctx.DC.VehicleCabin.hands(car)};
  })];
  for(const [i,actor] of actors.entries()){
    const palette=DualQuaternion.pack(SkinRig.pose({...actor,neckDrop:CharacterFit.drop()},time).matrices);
    for(const build of [-1,0,1]){
      const point=i=>{
        const p=Appearance.shapePoint(rounded.subarray(i,i+3),54,build);
        return DualQuaternion.transform(palette,CharacterFit.point(p,CharacterFit.drop()),rounded.subarray(i+8,i+12),rounded.subarray(i+12,i+16));
      };
      const normal=triangle=>{
        const [a,b,c]=triangle.map(point);
        return cross(sub(b,a),sub(c,a));
      };
      const sharp=shoulderEdges.filter(pair=>{
        const [a,b]=pair.map(normal);
        return dot(a,b)<.5*Math.hypot(...a)*Math.hypot(...b);
      });
      t.diagnostic(`${['rest','left','centre','right'][i]}, build ${build}, ${sharp.length}/${shoulderEdges.length} edges above 60 degrees`);
      // At least 96% of the upper shoulder edges should turn by at most 60°.
      assert.ok(sharp.length<=.04*shoulderEdges.length,sharp.length+' sharp edges, build '+build);
    }
  }
});

test('the jacket collar stays open when turning the head in either direction',()=>{
  const {lookYaw,lookPitch,lookRoll}=poses.neck.actor;
  // The lining catches at a wider turn with the long neck, on the
  // opposite side from the narrow front seam in the standard pose.
  for(const [yaw,neck,length] of [[lookYaw,0,0],[.8,1,1],[.8,-1,1]]){
    const neckDrop=CharacterFit.drop(length);
    for(const direction of [1,-1]){
      const actor={lookYaw:direction*yaw,lookPitch,lookRoll:direction*lookRoll,neckDrop};
      const palette=DualQuaternion.pack(SkinRig.pose(actor,time).matrices);
      for(const build of [0,-1,1]){
        const count=intersections(rounded,build,palette,0,neck,neckDrop);
        assert.equal(count,0,'crossings at build '+build+', neck '+neck+' and yaw '+actor.lookYaw);
      }
    }
  }
});

test('shoulder shaping preserves the fastenings, sleeve ends and UV splits',()=>{
  SkinRig.validate(rounded);
  const shared=new Map(),seen=new Map();
  const shirt=decode('shirt');
  ctx.DC.JacketFit.frontSeam(shirt);
  for(let i=0;i<shirt.length;i+=16)shared.set(key(shirt,i),i);
  let top=0;
  for(let i=0;i<rounded.length;i+=16){
    top=Math.max(top,rounded[i+1]);
    if(shared.has(key(original,i))){
      const j=shared.get(key(original,i));
      assert.deepEqual(rounded.subarray(i,i+8),coat.subarray(i,i+8));
      assert.deepEqual(rounded.subarray(i+8,i+16),shirt.subarray(j+8,j+16));
    }else if(coat[i+1]<=1.35){
      assert.deepEqual(rounded.subarray(i,i+16),coat.subarray(i,i+16));
    }
    assert.deepEqual(rounded.subarray(i+6,i+8),coat.subarray(i+6,i+8));
    assert.ok(Math.abs(Math.hypot(...rounded.subarray(i+3,i+6))-1)<.0001);
    assert.ok(Math.hypot(...sub(rounded.subarray(i,i+3),coat.subarray(i,i+3)))<.016);
    const id=key(coat,i),j=seen.get(id);
    if(j===undefined)seen.set(id,i);
    else{
      assert.equal(key(rounded,i),key(rounded,j));
      assert.deepEqual(rounded.subarray(i+8,i+16),rounded.subarray(j+8,j+16));
    }
  }
  assert.ok(top>1.55 && top<1.56);
});

test('a turning torso gives the low sleeve room without moving the cuffs or shared seams',()=>{
  const J=ctx.DC.JacketFit;
  const turn=SkinRig.pose({lookYaw:.8,lookPitch:.14,lookRoll:.03,neckDrop:CharacterFit.drop(-1)},time);
  const palette=DualQuaternion.pack(turn.matrices);
  const controls=J.pose(turn.matrices,1),rest=J.pose(SkinRig.rest(),1);
  const shirt=decode('shirt'),shared=new Set();
  for(let i=0;i<shirt.length;i+=16)shared.add(key(shirt,i));
  let moved=0;
  for(const i of zone.values()){
    const bind=rounded.subarray(i,i+3),joints=rounded.subarray(i+8,i+12),weights=rounded.subarray(i+12,i+16);
    const p=CharacterFit.point(Appearance.shapePoint(bind,54,1),CharacterFit.drop(-1));
    assert.deepEqual(Array.from(J.motion(rest,p,bind,joints,weights)),Array.from(p));
    const skin=DualQuaternion.transform(palette,p,joints,weights);
    const q=J.motion(controls,skin,bind,joints,weights);
    const d=Math.hypot(...sub(q,skin));
    assert.ok(d<=.012001);
    if(bind[1]<=.91||shared.has(key(original,i)))assert.equal(d,0);
    if(d>.005)moved++;
  }
  assert.ok(moved>30,'the inside of the forearm must clear the rotating side panel');
});

test('urban cuffs keep both seams welded and form an open, rounded hem',t=>{
  const jacket=ctx.DC.JacketFit.fit(original.slice()), seen=new Map();
  SkinRig.validate(jacket);
  const edges=new Map();
  let faces=0,joins=0,minArea=Infinity,maxBend=0;
  for(let i=0;i<original.length;i+=48){
    const corners=[i,i+16,i+32];
    // Select from the donor so a distorted triangle cannot escape the test.
    if(corners.every(j=>original[j+1]>.91))continue;
    const [a,b,c]=corners.map(j=>{
      const id=key(original,j);
      assert.deepEqual(jacket.subarray(j+6,j+8),original.subarray(j+6,j+8));
      assert.ok(Math.abs(Math.hypot(...jacket.subarray(j+3,j+6))-1)<1e-4);
      if(seen.has(id)){
        const k=seen.get(id);
        assert.equal(key(jacket,j),key(jacket,k));
        assert.deepEqual(jacket.subarray(j+8,j+16),jacket.subarray(k+8,k+16));
      }else seen.set(id,j);
      return jacket.subarray(j,j+3);
    });
    const n=cross(sub(b,a),sub(c,a));
    const radial=[(a[0]+b[0]+c[0])/3-Math.sign(a[0])*.2637,0,(a[2]+b[2]+c[2])/3];
    // At least 10 mm² and outward winding even on the underside of the hem.
    const size=Math.hypot(...n), area=.5*size*1e6;
    assert.ok(area>10 && dot(radial,n)>0,'folded cuff at '+i/48);
    const normal=n.map(x=>x/size);
    minArea=Math.min(minArea,area);
    for(let j=0;j<3;j++){
      const u=seen.get(key(original,corners[j])),v=seen.get(key(original,corners[(j+1)%3]));
      const id=Math.min(u,v)+','+Math.max(u,v);
      if(edges.has(id)){
        const cosine=Math.min(1,Math.max(-1,dot(normal,edges.get(id))));
        maxBend=Math.max(maxBend,Math.acos(cosine)*180/Math.PI);
        joins++;
      }else edges.set(id,normal);
    }
    faces++;
  }
  t.diagnostic('Minimum area '+minArea.toFixed(3)+' mm², maximum bend '+maxBend.toFixed(1)+'°');
  assert.equal(faces,259);
  assert.equal(joins,357);
  assert.ok(maxBend<65,'sharp edge at the wrist');
});
