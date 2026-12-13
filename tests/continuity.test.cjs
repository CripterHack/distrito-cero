'use strict';
const test=require('node:test'),assert=require('node:assert/strict'),fs=require('fs'),vm=require('vm');
for(const name of ['core','world','frontier-world','police','simulation','dynamics','interactions','frontier-simulation','occupancy','appearance','save-store','character-motion','skin-rig'])vm.runInThisContext(fs.readFileSync('src/'+name+'.js','utf8'));
if(fs.existsSync('src/dual-quaternion.js'))vm.runInThisContext(fs.readFileSync('src/dual-quaternion.js','utf8'));
const close=(a,b,t=2e-5)=>{assert.equal(a.length,b.length);a.forEach((x,i)=>assert.ok(Math.abs(x-b[i])<t,`${i}: ${x} != ${b[i]}`));};
const mulpoint=(m,p)=>[0,1,2].map(i=>m[i]*p[0]+m[4+i]*p[1]+m[8+i]*p[2]+m[12+i]);
test('dual palette is present and bind-pose identity retains arbitrary points',()=>{assert.ok(DC.DualQuaternion);const p=DC.DualQuaternion.pack(DC.SkinRig.rest());assert.equal(p.length,49*8);for(let i=0;i<49;i++)close(DC.DualQuaternion.transform(p,[.21,1.33,.08],[i],[1]),[.21,1.33,.08]);});
test('single influence DQ equals rigid matrix for rotations, including near 180 degrees',()=>{for(const r of [0,.1,1.1,Math.PI-.00001,-Math.PI,Math.PI*1.8]){const m=DC.SkinRig.matrix([1,2,3],r,r*.2,-r*.5),p=[.3,1.4,-.09];close(DC.DualQuaternion.transform(DC.DualQuaternion.pack(m),p,[0],[1]),mulpoint(m,p));}});
test('dual quaternion twist retains radius where matrix blending collapses',()=>{const a=DC.SkinRig.matrix([0,0,0],0,-Math.PI/2,0),b=DC.SkinRig.matrix([0,0,0],0,Math.PI/2,0),all=new Float32Array([...a,...b]);const p=DC.DualQuaternion.transform(DC.DualQuaternion.pack(all),[1,0,0],[0,1],[.5,.5]);assert.ok(Math.abs(Math.hypot(p[0],p[2])-1)<1e-5);});
test('antipodal quaternion signs do not cancel blended skin',()=>{const p=DC.DualQuaternion.pack(new Float32Array([...DC.SkinRig.matrix([2,3,4],.7,.3,.8),...DC.SkinRig.matrix([2,3,4],.7,.3,.8)]));for(let i=8;i<16;i++)p[i]*=-1;close(DC.DualQuaternion.transform(p,[1,2,3],[0,1],[.5,.5]),DC.DualQuaternion.transform(p,[1,2,3],[0],[1]));});
test('packing writes only the requested actor row',()=>{const out=new Float32Array(49*8*3).fill(99);DC.DualQuaternion.pack(DC.SkinRig.rest(),out,49*8);assert.equal(out[0],99);assert.equal(out[49*8*2],99);assert.equal(out[49*8+3],1);});
test('invalid palette input is rejected',()=>{assert.throws(()=>DC.DualQuaternion.pack(new Float32Array(3)));const a=DC.SkinRig.rest();a[0]=NaN;assert.throws(()=>DC.DualQuaternion.pack(a));});
test('neck parameter is bounded, optional for old saves, and copied',()=>{const x=DC.Appearance.default();assert.equal(x.neck,0);x.neck=.65;assert.equal(DC.Appearance.copy(x).neck,.65);x.neck=2;assert.equal(DC.Appearance.valid(x),false);delete x.neck;assert.equal(DC.Appearance.copy(x).neck,0);});
test('neck volume does not move the head crown, skin hands or soles',()=>{
 const f=DC.Appearance.shapePoint;
 // The neutral jaw now tapers into the upper neck before the cervical drop.
 const upper=neck=>f([.04,1.55,.03],40,0,0,neck);
 close(upper(0),[.03874216,1.54999797,.03]);
 assert.ok(upper(-1)[0]<upper(0)[0]&&upper(1)[0]>.04);
 for(const neck of [-1,0,1]){
  // Below the jaw, a zero setting still preserves the original bind position.
  close(f([.04,1.50,.03],40,0,0,neck),[.04*(1+.09*neck),1.50,.03+.0036*neck]);
  for(const [p,m]of[[[.02,1.78,.03],40],[[.26,.8,.02],30],[[.1,.015,.13],4]])close(f(p,m,0,0,neck),p);
 }
});
test('neck appearance roundtrips with full save and rejects invalid import atomically',()=>{const sim=new DC.Simulation(new DC.World());sim.setIdentity('Alex',{...DC.Appearance.default(),neck:.4});const storeData=new Map(),store=new DC.SaveStore({getItem:k=>storeData.get(k)||null,setItem:(k,v)=>storeData.set(k,v)});const s=store.create('Antes',sim.serialize());assert.equal(store.get(s.id).data.identity.look.neck,.4);const before=store.raw(),bad=sim.serialize();bad.identity.look.neck=9;assert.throws(()=>store.create('Corrupta',bad));assert.equal(store.raw(),before);});
test('save library search/sort never mutates slots or writes storage',()=>{const mem=new Map(),store=new DC.SaveStore({getItem:k=>mem.get(k)||null,setItem:(k,v)=>mem.set(k,v)}),sim=new DC.Simulation(new DC.World());sim.setIdentity('Nácar',DC.Appearance.default());store.create('Ruta rural',sim.serialize());sim.setIdentity('Alex',DC.Appearance.default());store.create('Ciudad',sim.serialize());const before=store.raw();assert.equal(store.list({query:'nacar'}).length,1);assert.equal(store.list({sort:'name'})[0].name,'Ciudad');assert.equal(store.list({query:'zzz'}).length,0);assert.equal(store.raw(),before);});
