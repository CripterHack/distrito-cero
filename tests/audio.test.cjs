'use strict';
const test=require('node:test'),assert=require('node:assert/strict');
const fs=require('node:fs'),vm=require('node:vm');

// Exercise the actual equipment and audio layers in build order. The offline
// render in SPEC-030 measures the samples produced by Chromium's real nodes.
class Param{
 constructor(){this.value=0;}
 setTargetAtTime(v,t,k){assert.ok(Number.isFinite(v+t+k)&&k>0);this.value=v;}
 setValueAtTime(v,t){assert.ok(Number.isFinite(v+t));this.value=v;}
 linearRampToValueAtTime(v,t){this.setValueAtTime(v,t);}
 exponentialRampToValueAtTime(v,t){assert.ok(v>0);this.setValueAtTime(v,t);}
}
class Node{
 constructor(){
  for(const key of ['gain','frequency','pan','Q','threshold','knee','ratio','attack','release'])this[key]=new Param();
 }
 connect(n){return n;}
 disconnect(){this.disconnected=true;}
 start(t=0){this.startTime=t;}
 stop(t){this.endTime=t;}
}
class Context{
 constructor(){this.sampleRate=8000;this.currentTime=0;this.destination=new Node();this.sources=[];this.state='running';}
 createBuffer(n,len){const data=new Float32Array(len);return {getChannelData:()=>data,duration:len/this.sampleRate};}
 source(){const node=new Node();this.sources.push(node);return node;}
 createOscillator(){return this.source();}
 createBufferSource(){return this.source();}
 createGain(){return new Node();}
 createBiquadFilter(){return new Node();}
 createStereoPanner(){return new Node();}
 createDynamicsCompressor(){return new Node();}
}
const ctx=vm.createContext({setTimeout,AudioContext:Context,DC:{App:class {},Renderer:class {}}});
for(const file of ['core','world','frontier-world','equipment','character-motion','frontier-renderer','audio','equipment-ui'])
 vm.runInContext(fs.readFileSync('src/'+file+'.js','utf8'),ctx);
const D=ctx.DC;
function simulation(){
 return {player:{car:null,x:0,z:0,yaw:0,grounded:true,walk:0,moveSpeed:0},
  time:0,wanted:0,cars:[],actor(){return this.player.car===null?this.player:this.cars[this.player.car];},
  equipment:{selected:'pistol',reloadId:null,reloading:0}};
}
async function setup(){
 const a=new D.Audio();await a.start();
 const sim=simulation();
 const tick=(t,rain=0,yaw=0)=>{sim.time=t;a.ctx.currentTime=t;a.update(sim,false,rain,yaw);};
 tick(0);
 return {a,sim,tick};
}

test('footsteps use streamed roadway, sidewalk and park solids without loading other sectors',()=>{
 const w=new D.World(1337);
 const grass=w.home.blocks.find(c=>c.park);
 const points=[[162.8,141.6,2,-.027],[156.85,141.6,0,.15],[grass.x,grass.z,4,.175]];
 for(const [x,z]of points)w.cell(Math.floor(x/84),Math.floor(z/84));
 const keys=[...w.cells.keys()];
 for(const [x,z,m,h]of points){
  assert.equal(D.streetMaterial(w,x,z),m);
  assert.ok(Math.abs(D.streetTop(w,x,z)-h)<1e-6);
 }
 assert.equal(D.streetTop(w,8000,8000),undefined);
 assert.equal(D.streetMaterial(w,8000,8000),undefined);
 assert.deepEqual([...w.cells.keys()],keys);
});

test('footfalls track alternating half cycles, skip airborne steps and reset after a scene change',async()=>{
 const {a,sim:s,tick}=await setup(),p=s.player,hits=[];
 a.footstep=(...args)=>hits.push(args);
 Object.assign(p,{moving:true,moveSpeed:3});
 for(let i=1;i<=20;i++){p.walk=i*.4;tick(i/30);}
 assert.deepEqual(hits.map(v=>v[1]),[1,0]);
 p.grounded=false;p.walk=10;tick(.8);
 assert.equal(hits.length,2);
 p.grounded=true;p.landing=1;tick(.9);tick(1);
 assert.equal(hits.length,3);assert.equal(hits[2][2],true);
 p.walk=20;tick(8);
 s.access={};p.walk=23;tick(8.15);
 assert.equal(hits.length,3);
 a.update(simulation(),false,0);assert.equal(hits.length,3);
});

test('traffic and siren follow the camera and exclude disabled and stolen patrols',async()=>{
 const {a,sim:s,tick}=await setup();s.wanted=2;
 s.cars=[{x:-9,z:0,speed:7,yaw:Math.PI/2,police:true}];
 tick(.1);assert.ok(a.traffic.pan.value>0&&a.siren.pan.value>0&&a.siren.gain.value>0);
 const near=a.traffic.gain.value;
 s.cars[0].x=-26;tick(.2,0,Math.PI);
 assert.ok(a.traffic.pan.value<0&&a.traffic.gain.value<near&&a.siren.pan.value<0);
 s.cars[0].empUntil=2;tick(.3);assert.equal(a.siren.gain.value,0);
 s.cars[0].stolen=true;tick(2.2);assert.equal(a.siren.gain.value,0);
});

test('running gear follows braking and wet roads while EMP silences combustion only',async()=>{
 const {a,sim:s,tick}=await setup();
 s.player.car=0;const car={speed:13,x:0,z:0,yaw:0,brake:0};s.cars=[car];
 tick(.1);const dry=a.tires.gain.value;
 assert.ok(dry>0&&a.engine.gain.value>0);assert.equal(a.traffic.gain.value,0);
 car.brake=1;tick(.2,1);
 assert.ok(a.skid.gain.value>0&&a.tires.gain.value>dry&&a.rainL.gain.value>0);
 car.empUntil=2;tick(.3);assert.equal(a.engine.gain.value,0);assert.ok(a.tires.gain.value>0);
 s.player.car=null;tick(.4);assert.equal(a.tires.gain.value,0);assert.equal(a.skid.gain.value,0);
});

test('reload foley follows simulation progress and drops cancelled stages',async()=>{
 const {a,sim:s,tick}=await setup(),e=s.equipment;
 const duration=D.Equipment.get('pistol').reload;
 const advance=(t,v)=>{e.reloading=(1-v)*duration;tick(t);};
 e.reloadId='pistol';advance(.01,0);advance(.15,.15);
 const baseline=a.ctx.sources.length;
 advance(.3,.26);assert.ok(a.ctx.sources.length>baseline);
 const once=a.ctx.sources.length;
 advance(.38,.29);assert.equal(a.ctx.sources.length,once);
 e.reloadId=null;e.reloading=0;tick(.48);tick(.65);tick(.8);tick(1);
 assert.equal(a.ctx.sources.length,once);
});

test('weapon impulses have separate attacks, body and tails, limited lifetime and bounded polyphony',async()=>{
 const {a,sim:s}=await setup(),c=a.ctx;
 const before=c.sources.length;
 a.effect('shot',s);
 const added=c.sources.slice(before);
 assert.ok(added.length>=3&&added.some(o=>o.buffer)&&added.some(o=>o.startTime>0));
 for(const o of added){assert.ok(o.endTime>o.startTime);o.onended();assert.ok(o.disconnected);}
 assert.equal(a.voices.size,0);
 for(let i=0;i<50;i++)a.effect('explosion',s);
 assert.ok(a.voices.size>0&&a.voices.size<=48);
});

test('muting and pausing silence every bus, cancel tails and reuse one graph on resume',async()=>{
 const {a,sim:s,tick}=await setup(),c=a.ctx;
 tick(.1,1);a.effect('reward',s);const count=c.sources.length;
 a.update(s,true,1);assert.equal(a.master.gain.value,0);
 a.effect('shot',s);assert.equal(c.sources.length,count);
 a.mute(true);a.setVolume(.35);tick(.2,1);
 assert.equal(a.master.gain.value,0);
 a.mute(false);assert.equal(a.master.gain.value,.35);
 await a.start();assert.equal(a.ctx,c);assert.equal(c.sources.length,count);
});

test('the mixer does not consume the simulation RNG or mutate actors, inventory or effects',async()=>{
 const {a,sim:s}=await setup();
 s.random=()=>assert.fail('game random stream consumed');
 Object.freeze(s.player);Object.freeze(s.equipment);Object.freeze(s.cars);
 s.weaponEffects=[{kind:'blast',point:[3,1,-2]}];Object.freeze(s.weaponEffects);
 const data=JSON.stringify(s);
 for(const name of ['shot','equip','reload','reloadDone','dry','gauss','emp','launch','explosion','swing','throw','crash','horn','door','reward']){
  a.effect(name,s,.4);a.update(s,false,1,.4);
 }
 assert.equal(JSON.stringify(s),data);
});

test('unavailable devices, interrupted contexts and missing stereo panners allow a later retry',async()=>{
 const a=new D.Audio();
 try{
  ctx.AudioContext=null;await a.start();assert.equal(a.ctx,null);
  ctx.AudioContext=class {constructor(){throw Error('Device unavailable');}};
  await a.start();assert.equal(a.ctx,null);
  ctx.AudioContext=class extends Context{
   constructor(){super();this.state='interrupted';this.createStereoPanner=null;}
   async resume(){this.state='running';}
  };
  await a.start();assert.equal(a.ctx.state,'running');
  const s=simulation();s.cars=[{x:6,z:3,yaw:0,speed:12}];
  a.update(s,false,.5);a.effect('shot',s);assert.ok(a.voices.size>0);
  a.ctx.state='closed';const closed=a.ctx;
  await a.start();assert.notEqual(a.ctx,closed);assert.equal(a.voices.size,0);
 }finally{ctx.AudioContext=Context;}
});

test('a blast is delayed with distance, pans with camera yaw and can run without Array.findLast',async()=>{
 const {a,sim:s}=await setup(),c=a.ctx;
 const seen=[];a.burst=(hz,len,gain,delay,pan)=>seen.push({gain,delay,pan});
 s.weaponEffects=[{kind:'blast',point:[7,0,0]},{kind:'blast',point:[-34.3,0,0]}];
 s.weaponEffects.findLast=undefined;
 a.effect('explosion',s,0);
 assert.ok(Math.abs(seen[0].delay-.1)<1e-6&&seen[0].pan>0);
 seen.length=0;a.effect('explosion',s,Math.PI);
 assert.ok(seen[0].pan<0&&c.sources.length>0);
});

test('rain patter has discrete impacts on top of the continuous stereo bed and stops in dry weather',async()=>{
 const {a,tick}=await setup();
 const hits=[];a.burst=(hz,duration,gain,delay,pan)=>hits.push({hz,duration,gain,pan});
 for(let i=1;i<=60;i++)tick(i/60,1);
 assert.ok(hits.length>=2&&hits.length<=12);
 assert.ok(hits.some(v=>v.pan!==hits[0].pan));
 const wet=hits.length;
 for(let i=61;i<=120;i++)tick(i/60,0);
 assert.equal(hits.length,wet);assert.equal(a.rainL.gain.value,0);assert.equal(a.rainR.gain.value,0);
});
