'use strict';
const {test}=require('node:test');
const assert=require('node:assert/strict');
const fs=require('node:fs'),vm=require('node:vm');
const context=vm.createContext({});
for(const name of ['core','world','frontier-world','skin-rig','renderer','reactive-renderer','frontier-renderer']){
 vm.runInContext(fs.readFileSync('src/'+name+'.js','utf8'),context);
}
const D=context.DC;

function fixture(world,chunk){
 const r=Object.create(D.FrontierRenderer.prototype);
 let buffer;
 r.gl={createBuffer:()=>({}),bindBuffer:(_,b)=>buffer=b,bufferData:(_,data)=>buffer.data=data};
 r.meshes={box:{},body:{},smoke:{},gable:{}};
 r.world={home:world.home,region:world.region.bind(world),activeChunks:[chunk]};
 r.dynamic={box:[]};
 const batch=r.buildSector(chunk);
 r.sectorGPU=new Map([[chunk.key,batch]]);
 const unpack=data=>Array.from({length:data.length/16},(_,i)=>Array.from(data.slice(i*16,i*16+16)));
 const boxes=unpack(batch.box.buffer.data);
 for(const row of boxes){row[0]+=chunk.x;row[2]+=chunk.z;}
 function draw(eye,quality='balanced'){
  r.camera={eye};r.quality=quality;r.dynamic.box.length=0;
  r.renderStreetDetails();
  return unpack(r.dynamic.box);
 }
 return {r,boxes,draw,batch};
}
const panels=boxes=>boxes.filter(v=>v[7]===1&&v[15]===4);
const close=(x,y)=>Math.abs(x-y)<.001;

test('two retail elevations face the actual streets in each orientation and clear the corner shop',()=>{
 const w=new D.World(1337),seen=new Set();
 for(const [ix,iz] of [[0,0],[1,1],[-1,-1],[2,1]]){
  const cell=w.cell(ix,iz),original=JSON.stringify(cell);
  const {boxes,batch}=fixture(w,{key:'test',x:ix*84,z:iz*84,cells:[cell]});
  const fronts=panels(boxes);
  assert.equal(fronts.length,2*cell.buildings.filter(b=>!b.landmark).length,'street elevations per ordinary building');
  assert.equal(batch.box.basicMaterials,true);
  for(const b of cell.buildings.filter(b=>!b.landmark)){
   for(const side of [0,2]){
    const sign=Math.sign((side?b.z-cell.z:b.x-cell.x));
    const edge=(side?b.z:b.x)+sign*(side?b.d:b.w)/2;
    const facade=fronts.filter(v=>Math.abs(v[2-side]-(side?b.x:b.z))<10&&Math.abs(v[side]-edge)<.18);
    assert.equal(facade.length,1);
    const v=facade[0],direction=side?Math.cos(v[3]):Math.sin(v[3]);
    assert.ok(close(direction,sign));
    seen.add(side+','+sign);
    const projection=sign*(v[side]-edge)+v[6]/2;
    assert.ok(projection>0&&projection<.2);
    const overhang=boxes.find(t=>t[7]===1&&t[15]===5&&close(v[2-side],t[2-side])&&close(v[3],t[3])&&Math.abs(t[side]-edge)<1);
    assert.ok(overhang&&overhang[6]>=1);
    const bottom=overhang[1]-(overhang[5]*Math.cos(overhang[12])+overhang[6]*Math.abs(Math.sin(overhang[12])))/2;
    assert.ok(bottom>=2.50);
    const offset=v[2-side]-(side?b.x:b.z),span=side?b.w:b.d;
    assert.ok(Math.abs(offset)+overhang[4]/2<span/2,'adjacent awnings must not meet at the corner');
    if(batch.smoke&&b.seed===Math.min(...cell.buildings.map(x=>x.seed))){
     const cornerSign=Math.sign(side?b.x-cell.x:b.z-cell.z);
     assert.ok(span/2-offset*cornerSign-overhang[4]/2>(side?9.6:5.2),'preserve the existing corner shop');
    }
   }
  }
  assert.equal(JSON.stringify(cell),original);
 }
 assert.equal(seen.size,4);
});

test('near details, doors and balconies share one box batch, obey LOD and are evicted with the sector',()=>{
 const w=new D.World(1337),cell=w.cell(0,0),b=cell.buildings[0];
 const {r,draw}=fixture(w,{key:'corner',x:0,z:0,cells:[cell]});
 const near=draw([b.x,1.65,10]);
 assert.ok(near.some(v=>v[1]>3.5&&v[5]<.25&&v[6]>.9&&v[4]>3),'solid balcony slab');
 assert.ok(near.some(v=>v[1]>2.5&&v[11]>.2),'under-canopy lamp');
 assert.ok(near.some(v=>v[1]<1.8&&v[5]>.28&&v[5]<.52&&v[7]===3),'door pull');
 const face=b.z-b.d/2;
 for(const v of near.filter(v=>Math.abs(v[0]-b.x)<b.w/2&&v[2]<b.z&&v[1]-v[5]/2<2.5)){
  assert.ok(face-v[2]+v[6]/2<.20,'keep pedestrian clearance');
 }
 assert.deepEqual(draw([b.x,1.65,10]),near);
 assert.ok(near.length>draw([b.x,1.65,-19]).length);
 assert.equal(draw([b.x,1.65,-19],'eco').length,0);
 assert.equal(draw([b.x,180,10],'high').length,0);
 r.sectorGPU.clear();
 assert.equal(draw([b.x,1.65,10]).length,0);
});

test('the initial stream remains within 8% of its original 22,992 static instances without adding batches',()=>{
 const w=new D.World(1337);w.focus(5,8);
 let count=0,batches=0,fronts=0;
 for(const chunk of w.activeChunks){
  const {batch,boxes}=fixture(w,chunk);
  fronts+=panels(boxes).length;
  for(const p of Object.values(batch)){count+=p.count;batches++;}
 }
 assert.equal(fronts,886);
 assert.ok(count<=22992*1.08);
 assert.equal(batches,67);
});

test('the two halves of each urban road advertise the same crosswalk axis, including the district edge',()=>{
 const w=new D.World(1337);
 function road(ix,iz,axis,near){
  const cell=w.cell(ix,iz);
  const {boxes}=fixture(w,{key:'street',x:ix*84,z:iz*84,cells:[cell]});
  const center=axis?cell.z:cell.x;
  return boxes.find(v=>v[7]===2&&close(v[axis],center+(near?-37:37)));
 }
 for(const [ix,iz] of [[0,0],[-5,-5],[4,4]]){
  for(const axis of [0,2])for(const d of [-1,1]){
   const strip=road(ix,iz,axis,d<0),other=road(ix+(axis?0:d),iz+(axis?d:0),axis,d>0);
   assert.equal(strip[15],axis?70:71,'the half inside the block must be marked');
   assert.equal(other[15],strip[15],'the facing half shares its marking');
   assert.ok(close(strip[4+axis],10)&&close(strip[6-axis],84));
  }
 }
});

test('under-canopy lights and handle brackets are mounted to the facade rather than floating',()=>{
 const w=new D.World(1337),cell=w.cell(0,0),b=cell.buildings[0];
 const {draw,boxes}=fixture(w,{key:'corner',x:0,z:0,cells:[cell]});
 const rows=draw([b.x,1.65,10]).filter(v=>Math.abs(v[0]-b.x)<b.w/2&&v[2]<b.z&&close(Math.abs(v[3]),Math.PI));
 const shade=boxes.find(v=>v[7]===1&&v[15]===5&&close(v[0],b.x)&&v[2]<b.z);
 const lamps=rows.filter(v=>v[11]>0);
 assert.equal(lamps.length,2);
 for(const lamp of lamps){
  const [dy,dz]=[lamp[1]-shade[1],shade[2]-lamp[2]];
  const offset=dy*Math.cos(shade[12])+dz*Math.sin(shade[12]);
  assert.ok(offset<0&&offset+lamp[5]/2>=-shade[5]/2,'lamp touches underside of the sloped canvas');
 }
 const pane=panels(boxes).find(v=>close(v[0],b.x)&&v[2]<b.z);
 const pulls=rows.filter(v=>v[1]<1.8&&v[5]>.28&&v[5]<.52&&v[7]===3);
 assert.equal(pulls.length,2);
 for(const pull of pulls){
  const mounts=rows.filter(v=>v[5]<.1&&close(v[0],pull[0])&&Math.abs(v[1]-pull[1])<pull[5]/2);
  assert.equal(mounts.length,2);
  assert.ok(mounts.every(v=>v[2]+v[6]/2>=pane[2]-pane[6]/2&&v[2]-v[6]/2<=pull[2]+pull[6]/2));
 }
});

test('street signs are mounted on the outer awning below the first balcony',()=>{
 const w=new D.World(1337),cell=w.cell(1,1);
 const {boxes}=fixture(w,{key:'signs',x:0,z:0,cells:[cell]});
 let count=0;
 for(const b of cell.buildings.filter(b=>b.seed%4<1.2)){
  const sign=boxes.find(v=>v[7]===10+b.sign&&close(v[0],b.x)&&Math.abs(v[2]-b.z)<16);
  assert.ok(sign);
  const shade=boxes.find(v=>v[7]===1&&v[15]===5&&close(v[0],b.x)&&close(v[3],sign[3]));
  const rear=(sign[2]-shade[2])*Math.cos(sign[3])-sign[6]/2;
  const lip=shade[6]/2*Math.cos(shade[12]);
  assert.ok(rear<=lip&&rear>lip-.08);
  assert.ok(sign[1]-sign[5]/2>2.5&&sign[1]+sign[5]/2<3.83);
  count++;
 }
 assert.ok(count>0);
});
