'use strict';
const {test}=require('node:test'),assert=require('node:assert/strict');
const fs=require('node:fs'),path=require('node:path'),vm=require('node:vm');
class Capture{
 constructor(){
  this.gl={createBuffer(){}};
  this.meshes={roof:{}};this.static={};this.dynamic={};
 }
 createMesh(data){return{data};}
 renderCar(){this.distant=true;}
}
const ctx=vm.createContext({DC:{Renderer:Capture,Simulation:class{}},matchMedia:()=>({matches:false}),atob});
for(const file of ['core','dynamics','visual-geometry','vehicle-asset','reactive-renderer'])
 vm.runInContext(fs.readFileSync(path.join(__dirname,'../src',file+'.js'),'utf8'),ctx);
const D=ctx.DC,r=new D.Renderer();
function draw({time=1,rain=0,distance=2,car={},actor=false,input={}}={}){
 const c=D.ensureVehicle({x:0,z:0,yaw:0,speed:0,parked:false,color:[.1,.2,.3],...car});
 const parts=[],snapshot=JSON.stringify(c);
 Object.assign(r,{rain,quality:'high',currentSim:{lastInput:input,player:{x:distance,z:0},actor(){return actor?c:null;}},currentTime:time,
  add(list,key,x,y,z,w,h,d,color,mat=0,em=0,yaw=0,seed=0,detail=0,pitch=0,roll=0){
   parts.push({key,p:[x,y,z],w,h,d,mat,em,yaw,seed,detail,pitch,roll});
  }});
 r.renderCar(c);
 assert.equal(JSON.stringify(c),snapshot);
 return parts;
}
const part=(parts,key)=>{const p=parts.find(x=>x.key===key);assert.ok(p,key);return p;};
test('sedan surrounds, optics and glass seals use shared, finite car-space meshes',()=>{
 const parts=draw();
 let count=0;
 for(const key of ['sedanFrame','sedanSeals','sedanTrim','sedanMask','sedanProjector','sedanRunning','sedanTail','sedanStop','sedanReverse']){
  const p=part(parts,key),mesh=r.meshes[key].data;
  assert.equal(mesh.length%24,0);
  assert.ok(mesh.every(Number.isFinite));
  assert.equal(parts.filter(q=>q.key===key).length,1);
  assert.equal(p.detail,100);
  for(let i=0;i<mesh.length;i+=8){
   const [x,y,z,nx,ny,nz]=mesh.slice(i,i+6);
   assert.ok(Math.abs(x)<1.12&&y>=.24&&y<1.60&&Math.abs(z)<2.29,key);
   assert.ok(Math.abs(Math.hypot(nx,ny,nz)-1)<1e-5,key);
  }
  count+=mesh.length/24;
 }
 assert.ok(count>0&&count<=3600,count);
 assert.ok(draw({distance:65.99}).some(p=>p.key==='sedanFrame'));
 assert.equal(draw({distance:66}).length,0);
});
test('position, brake and white reverse lights are independent and respond to damage and EMP',()=>{
 const level=(car,key)=>part(draw({car}),key).em;
 assert.ok(level({},'sedanTail')>0);
 assert.equal(level({},'sedanStop'),0);
 assert.ok(level({brake:1},'sedanStop')>level({},'sedanTail'));
 assert.equal(level({brake:1},'sedanReverse'),0);
 assert.ok(level({speed:-2},'sedanReverse')>0);
 for(const car of [{empUntil:3},{damage:{front:1,rear:1,left:0,right:0}}]){
  const p=draw({car:{...car,brake:1,speed:-2}});
  for(const key of ['sedanTail','sedanStop','sedanReverse','sedanRunning','sedanProjector'])assert.equal(part(p,key).em,0);
 }
 const crash=draw({car:{damage:{front:.62,rear:.35,left:.79,right:.2}}});
 assert.equal(part(crash,'sedanMask').detail,102);
 assert.equal(part(crash,'sedanMask').seed,.79);
});
test('paint and folding mirror housings follow the visible door panel and its suspension',()=>{
 const panels=parts=>parts.filter(p=>p.key==='body'&&p.w===.035&&p.d===1.7);
 const mirrors=parts=>parts.filter(p=>p.key==='body'&&p.mat===5&&p.w===.22);
 const gap=(p,q)=>Math.hypot(...p.p.map((x,i)=>x-q.p[i]));
 for(const side of [-1,1]){
  const states=[0,.5,1].map(doorOpen=>draw({car:{yaw:.74,doorOpen,doorSide:side,boarding:true,suspension:{pitch:-.13,roll:.06}}}));
  const i=side<0?0:1;
  const rest=gap(mirrors(states[0])[i],panels(states[0])[i]);
  for(const p of states){
   assert.equal(part(p,'roof').detail,104);
   assert.ok(Math.abs(gap(mirrors(p)[i],panels(p)[i])-rest)<1e-8);
   assert.equal(mirrors(p)[i].yaw,panels(p)[i].yaw);
  }
  assert.ok(gap(mirrors(states[2])[i],mirrors(states[0])[i])>.07);
 }
});
// Test against the actual curved production buffer substituted by RealismRenderer.
const windshield=D.VisualGeometry.build().glassFront;
function glassZ(x,y){
 for(let i=0;i<windshield.length;i+=24){
  const a=windshield.slice(i,i+3),b=windshield.slice(i+8,i+11),c=windshield.slice(i+16,i+19);
  const area=(b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1]);
  const u=((x-a[0])*(c[1]-a[1])-(y-a[1])*(c[0]-a[0]))/area;
  const v=((y-a[1])*(b[0]-a[0])-(x-a[0])*(b[1]-a[1]))/area;
  if(u>=0&&v>=0&&u+v<=1)return a[2]+u*(b[2]-a[2])+v*(c[2]-a[2]);
 }
 assert.fail('Wiper outside the windshield: '+[x,y]);
}
test('paired rain wipers remain on the inclined glass with no drift on paused or dry frames',()=>{
 const blades=opts=>draw(opts).filter(p=>p.key==='box'&&p.w===.021&&p.h===.016);
 const rest=blades({});
 assert.ok(rest.length>=2&&rest.length%2===0);
 assert.deepEqual(blades({time:4}),rest);
 assert.deepEqual(blades({rain:.9,car:{parked:true}}),rest);
 assert.deepEqual(blades({rain:.9,car:{empUntil:4}}),rest);
 assert.equal(blades({rain:1,car:{damage:{front:.94,left:0,right:0,rear:0}}}).length,0);
 let rise=0;
 for(let n=0;n<=40;n++){
  const opts={time:n/20,rain:.74,actor:true,car:{parked:true}},pair=blades(opts);
  assert.deepEqual(pair,blades(opts));assert.equal(pair.length,rest.length);
  for(const p of pair){
   rise=Math.max(rise,p.p[1]-rest[0].p[1]);
   for(const s of [-.5,0,.5]){
    const x=p.p[0]+s*p.d*Math.sin(p.yaw)*Math.cos(p.pitch),y=p.p[1]-s*p.d*Math.sin(p.pitch);
    const z=p.p[2]+s*p.d*Math.cos(p.yaw)*Math.cos(p.pitch);
    const offset=z-glassZ(x,y);
    assert.ok(offset>.018&&offset<.035,offset);
   }
  }
 }
 assert.ok(rise>.15);
});

test('five contact patches track road, wheel pivots, steering and the approach to the distant model',()=>{
 D.streetTop=(world,x,z)=>x<0?-.027:-.04;
 try{
  const car={steerAngle:.29,yaw:.3};
  const parts=draw({car}),wheels=parts.filter(v=>v.detail===105),shadows=parts.filter(v=>v.mat===37);
  assert.equal(wheels.length,4);
  assert.equal(shadows.length,5);
  for(const wheel of wheels){
   const shadow=shadows.find(p=>p.p[0]===wheel.p[0]&&p.p[2]===wheel.p[2]);
   assert.equal(shadow.key,'smoke');
   assert.equal(shadow.pitch,-Math.PI/2);
   assert.equal(shadow.yaw,wheel.yaw);
   assert.ok(shadow.em>0&&shadow.em<1);
   const height=D.streetTop({},shadow.p[0],shadow.p[2]);
   assert.ok(shadow.p[1]>height&&shadow.p[1]<height+.02);
  }
  const fading=draw({car,distance:65.5}).filter(p=>p.mat===37);
  assert.ok(fading.every(p=>p.em<.15));
 }finally{delete D.streetTop;}
});

test('reverse throttle releases the stop circuit once the player car is backing up',()=>{
 const car={brake:1,speed:-3},actor=true;
 const backing=draw({car,actor,input:{throttle:-1}});
 assert.ok(part(backing,'sedanReverse').em>0);
 assert.equal(part(backing,'sedanStop').em,0);
 assert.ok(part(draw({car,actor,input:{throttle:-1,brake:true}}),'sedanStop').em>0);
 assert.ok(part(draw({car:{...car,speed:3},actor,input:{throttle:-1}}),'sedanStop').em>0);
});

test('opened side clears the aperture and carries its sill, window and upper frame with the handle',()=>{
 for(const side of [-1,1]){
  const name=side<0?'Left':'Right';
  function crosses(parts){
   return parts.filter(p=>/^sedan(Seals|Trim)/.test(p.key)).some(p=>{
    const v=r.meshes[p.key].data;
    for(let i=0;i<v.length;i+=24){
     const center=k=>(v[i+k]+v[i+k+8]+v[i+k+16])/3;
     if(center(0)*side>.66&&center(1)>.91&&center(1)<1.4&&Math.abs(center(2))<.8)return true;
    }
    return false;
   });
  }
  const car={doorSide:side,boarding:true,suspension:{pitch:-.12,roll:.08},yaw:.76};
  assert.ok(crosses(draw({car})));
  for(const doorOpen of [.06,.35,.9,1]){
   const parts=draw({car:{...car,doorOpen}});
   assert.equal(crosses(parts),false,'a fixed trim strip still crosses the opening');
   const panel=parts.filter(p=>p.key==='body'&&p.w===.035&&p.d===1.7)[side<0?0:1];
   for(const component of ['Skin','Rail','Glass']){
    const piece=part(parts,'sedanDoor'+component+name);
    assert.deepEqual(piece.p,panel.p);
    assert.deepEqual([piece.yaw,piece.pitch,piece.roll],[panel.yaw,panel.pitch,panel.roll]);
    const stream=r.meshes[piece.key].data;
    assert.ok(stream.every(Number.isFinite));
    const y=stream.filter((_,i)=>i%8===1);
    const min=Math.min(...y),max=Math.max(...y);
    if(component==='Skin')assert.ok(min<=-.27&&max>=.16);
    else if(component==='Glass')assert.ok(min<=.20&&max>=.64);
    else assert.ok(min<.18&&max>=.64);
   }
  }
 }
});
