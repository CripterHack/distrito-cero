'use strict';
const assert = require('node:assert/strict');
const fs = require('node:fs');
const test = require('node:test');
const vm = require('node:vm');

const stride = 49 * 16;
class StreetCast {
  renderPerson(n, isPlayer) { this.forwarded.push({n,isPlayer}); }
  chooseLOD(n, isPlayer, distance) { this.distance = distance; return distance < 16 ? 0 : 1; }
  add(list, ...record) { list.push(record); }
}

function scene() {
  const palettes = [];
  const ctx = vm.createContext({DC: {}, console});
  vm.runInContext(fs.readFileSync('src/core.js','utf8'),ctx);
  vm.runInContext(fs.readFileSync('src/skin-rig.js','utf8'),ctx);
  vm.runInContext(fs.readFileSync('src/market-ped-eyes.js','utf8'),ctx);
  const D = ctx.DC;
  Object.assign(D,{Renderer:StreetCast,MarketPedAsset:{
    clips:{Marcha:{duration:.7654},Reposo:{duration:4},Carrera:{duration:.52},Giro:{duration:1.4},FrenadaL:{duration:.49},FrenadaR:{duration:.49}},
    writePalette(out,...phase) { out.fill(3);palettes.push(phase); }
  }});
  vm.runInContext(fs.readFileSync('src/market-ped-renderer.js','utf8'),ctx);
  const r=Object.create(D.Renderer.prototype);
  Object.assign(r,{dynamic:[],forwarded:[],castStats:{actors:0,lod:[0,0,0],triangles:0},
    castCursor:1,posePixels:new Float32Array(stride*4),currentSim:{},camera:{eye:[100,2,100]},
    quality:'balanced',currentTime:1,marketPedLoaded:true,marketPedMotion:new WeakMap(),
    meshes:{marketPed0:{count:15},marketPed1:{count:6}}});
  return {r,palettes,D};
}
const person=(extra={})=>({personId:'m:1',visualModel:'mercado-higgsfield',x:101,z:99,yaw:1.2,
  groundY:.145,phase:Math.PI/2,moveSpeed:0,speed:1.35,...extra});

test('a marked civilian uses its own authored mesh and skin palette row on the pavement',()=>{
  const {r,palettes}=scene(), n=Object.freeze(person());
  r.renderPerson(n);
  assert.equal(r.forwarded.length,0);
  assert.equal(r.dynamic.length,2);
  const [body,shadow]=r.dynamic;
  assert.equal(body[0],'marketPed0');
  assert.deepEqual(body.slice(1,7),[n.x,.145,n.z,1,1,1]);
  assert.equal(body[8],52);
  assert.equal(body[10],n.yaw);
  assert.equal(body[12],201);
  assert.equal(shadow[0],'smoke');
  assert.ok(Math.abs(shadow[2]-.148)<1e-9);
  assert.deepEqual(palettes[0],[.25,.25,0,0]);
  assert.ok(r.posePixels.subarray(0,stride).every(v=>v===0),'player row must remain untouched');
  assert.ok(r.posePixels.subarray(stride,2*stride).every(v=>v===3));
  assert.equal(r.castStats.actors,1);
  assert.equal(r.castStats.triangles,5);
  assert.equal(r.castCursor,2);
});

test('both LODs share one actor phase, pause freezes transitions and panic runs in the same clothing',()=>{
  const {r,palettes}=scene(), n=person();
  r.renderPerson(n);
  r.camera.eye=[104,1.5,130];
  n.phase+=Math.PI;n.moveSpeed=1.35;r.currentTime+=.08;r.renderPerson(n);
  assert.equal(r.dynamic[2][0],'marketPed1');
  assert.equal(palettes[1][0],.75);
  assert.ok(palettes[1][2]>0 && palettes[1][2]<1);
  r.castCursor=1;r.renderPerson(n);
  assert.deepEqual(palettes[1],palettes[2]);
  n.panic=2;n.moveSpeed=3.78;r.currentTime+=.7;r.castCursor=1;r.renderPerson(n);
  assert.ok(palettes.at(-1)[3]>.98);
  assert.equal(r.forwarded.length,0);
});

test('players, other civilians, seated actors and studio previews retain their own path',()=>{
  for(const options of [{player:true},{previewStudio:true},{marketPedLoaded:false},{heroFallback:true},
    {actor:{visualModel:undefined}},{actor:{seated:true}},{castCursor:128}]){
    const {r}=scene(),{actor,player,...flags}=options;Object.assign(r,flags);
    const n=person(actor);r.renderPerson(n,!!player);
    assert.equal(r.forwarded.length,1);assert.equal(r.forwarded[0].n,n);
    assert.equal(r.forwarded[0].isPlayer,!!player);assert.deepEqual(r.dynamic,[]);
  }
});

test('the same marked mesh reacts to a hit and a stationary stun, without mutating combat state',()=>{
  const {r,palettes}=scene();
  const n=Object.freeze(person({moveSpeed:1.35,combatStunUntil:4,combatHitUntil:2}));
  r.renderPerson(n);
  const [body]=r.dynamic;
  assert.equal(body[0],'marketPed0');assert.notEqual(body[11],0);
  assert.equal(palettes[0][2],0);
  assert.equal(n.moveSpeed,1.35);
});

test('the one-shot turn stays in its starting frame across LOD, panic and repeated draws',()=>{
  const {r,palettes}=scene(), n=person({moveSpeed:1.35});
  const startYaw=n.yaw;
  r.renderPerson(n);
  n.sidewalkRoute={turn:{startYaw,progress:0}};n.moveSpeed=0;
  r.renderPerson(n);
  assert.deepEqual(palettes[1].slice(0,4),palettes[0]);
  assert.equal(palettes[1][4],0);
  assert.equal(palettes[1][5],0,'first frame must retain the incoming walk');
  for(const progress of [.07,.5,1]) {
    r.currentTime+=.09;r.castCursor=1;
    n.yaw=startYaw+progress*Math.PI;n.sidewalkRoute.turn.progress=progress;
    if(progress>=.5){r.camera.eye=[104,1.5,130];n.panic=2;}
    r.renderPerson(n);
    const [body,shadow]=r.dynamic.slice(-2);
    assert.equal(body[0],progress>=.5?'marketPed1':'marketPed0');
    assert.equal(body[10],startYaw,'instance yaw must not repeat the root rotation');
    assert.equal(shadow[10],n.yaw);
    assert.equal(palettes.at(-1)[4],progress);
    if(progress===.07)assert.ok(palettes.at(-1)[5]>0 && palettes.at(-1)[5]<1);
    else assert.equal(palettes.at(-1)[5],1);
    r.castCursor=1;r.renderPerson(n);
    assert.deepEqual(palettes.at(-1),palettes.at(-2));
  }
  n.sidewalkRoute.turn=null;r.currentTime+=.01;r.castCursor=1;r.renderPerson(n);
  assert.equal(r.dynamic.at(-2)[10],startYaw+Math.PI);
  assert.equal(palettes.at(-1)[1],0,'resume the authored exit breathing phase');
  assert.equal(palettes.at(-1).length,4);
  r.currentTime+=.4;r.castCursor=1;r.renderPerson(n);
  assert.ok(Math.abs(palettes.at(-1)[1]-.1)<1e-12);
});

test('a stop uses one fixed draw origin, tracks its shadow, and hands the last key to rest',()=>{
  const {r,palettes}=scene(), n=person({moveSpeed:1.35}), dirZ=-1;
  const startZ=n.z,reach=.1653272101033296;
  n.sidewalkRoute={brake:{clip:'FrenadaR',startX:n.x,startZ,progress:0}};
  r.renderPerson(n);
  for(const progress of [.2,.6,.98]){
    n.sidewalkRoute.brake.progress=progress;
    n.z=startZ+dirZ*reach*(1-(1-progress)**4);n.moveSpeed=1.35*(1-progress)**3;
    r.currentTime+=.1;
    if(progress>.5)r.camera.eye=[135,2,99];
    r.renderPerson(n);
    const [body,shadow]=r.dynamic.slice(-2);
    assert.equal(body[1],n.x);assert.equal(body[3],startZ);
    assert.equal(shadow[3],n.z);
    assert.deepEqual(palettes.at(-1).slice(4),[progress,1,'FrenadaR']);
  }
  n.sidewalkRoute.brake=null;n.sidewalkRoute.wait=2.4;n.z=startZ+dirZ*reach;
  n.moveSpeed=.00001;r.currentTime+=.01;r.renderPerson(n);
  assert.equal(r.dynamic.at(-2)[3],n.z);
  assert.equal(palettes.at(-1)[1],0);assert.equal(palettes.at(-1)[2],0);
});

function gazeScene(){
  const {r,D}=scene(), n=person({x:0,z:0,yaw:0});
  // The animated head can point elsewhere even while the instance stands still.
  let headYaw=0;
  D.MarketPedAsset.writePalette=out=>{
    const head=4*16;
    out[head]=out[head+10]=Math.cos(headYaw);
    out[head+8]=Math.sin(headYaw);out[head+2]=-out[head+8];
    out[head+5]=out[head+15]=1;
  };
  function draw(x,z,dt=1,actor=n){
    r.currentSim.actor=()=>({x,z});r.currentTime+=dt;r.castCursor=1;
    r.renderPerson(actor);
    return r.dynamic.at(-2)[7][0]-1;
  }
  return {draw,r,n,maximum:D.MarketPedEyes.gaze.maxShift,orient:yaw=>{headYaw=yaw;}};
}

test('the resident tracks the nearby player binocularly in animated head space, independent of the camera',()=>{
  const {draw,r,orient,maximum}=gazeScene();
  assert.equal(draw(0,3),0,'forward stays neutral');
  assert.ok(draw(2,2)>.95*maximum,'looks right');
  r.camera.eye=[100,1.5,110];
  assert.ok(draw(-2,2)<-.95*maximum,'far LOD looks left');
  orient(Math.PI);
  assert.ok(Math.abs(draw(-2,2))<1e-6,'the player is now behind the animated head');
  assert.ok(draw(-2,-2)>.95*maximum,'turning the head reverses its local horizontal axis');
  assert.ok(Math.abs(draw(-10,-10))<1e-6,'out of range returns to rest');
});

test('gaze shares a stable binocular offset per instance, freezes in pause and resets on backward time',()=>{
  const {draw,n,r,maximum}=gazeScene();
  const left=draw(-2,2),other=person({...n,personId:'second',yaw:Math.PI});
  assert.ok(left<-.95*maximum);
  assert.equal(draw(2,2,0),left);
  assert.equal(draw(-2,2,0,other),0);
  const crossing=draw(2,2,.025);
  assert.ok(crossing>left&&crossing<.95*maximum,'eye travel is continuous on a changed target');
  assert.equal(draw(2,2,0),crossing);
  assert.ok(draw(2,2,-1)>.95*maximum);
  assert.ok(Math.abs(r.marketPedMotion.get(n).gaze-(r.dynamic.at(-2)[7][0]-1))<1e-12);
});

test('the same resident blinks between open, partial and full contact at both street LODs',()=>{
  const {draw,r,n}=gazeScene(), second=person({...n,personId:'ped:39'});
  n.personId='ped:38';
  function frame(actor,time,distance=3){
    r.currentTime=time;r.camera.eye=[0,1.7,distance];draw(2,2,0,actor);
    const body=r.dynamic.at(-2);
    assert.equal(body[0],distance<16?'marketPed0':'marketPed1');
    return 1-body[7][1];
  }
  const samples=Array.from({length:600},(_,i)=>frame(n,i/120));
  assert.ok(samples.every(value=>value>=0&&value<=1));
  const peak=samples.indexOf(1),partial=samples.findIndex(value=>value>.2&&value<.8);
  assert.ok(peak>0,'both lids must meet during a natural blink');
  assert.ok(partial<peak&&partial>0,'closure takes multiple frames');
  assert.ok(samples.slice(peak+1,peak+18).some(value=>value>.2&&value<.8),'release takes multiple frames');
  assert.equal(samples[peak+24],0);
  for(const distance of [3,24]){
    assert.equal(frame(n,partial/120,distance),samples[partial],'time seek and LOD retain the same closure');
    assert.equal(frame(n,partial/120,distance),samples[partial],'repeated draw while paused');
    assert.equal(frame(n,peak/120,distance),1);
    assert.equal(frame({...n},peak/120,distance),1,'the same saved identity has the same phase after restore');
    assert.equal(frame(second,peak/120,distance),0,'a neighbouring resident has an independent phase');
  }
});

test('the six-clip street rig turns the eyes with the skull through the real Giro clip',()=>{
  const {r,D}=scene(),n=person({x:0,z:0,yaw:0});
  const ctx=vm.createContext({DC:{},atob});
  for(const source of ['data','pose','asset'])vm.runInContext(fs.readFileSync('src/market-ped-'+source+'.js','utf8'),ctx);
  D.MarketPedAsset=ctx.DC.MarketPedAsset;
  r.currentSim.player={x:2,z:2};
  n.sidewalkRoute={turn:{startYaw:0,progress:0}};
  function frame(progress){
    n.sidewalkRoute.turn.progress=progress;n.yaw=progress*Math.PI;
    r.currentTime+=1;r.castCursor=1;r.renderPerson(n);
    const body=r.dynamic.at(-2);
    assert.equal(body[10],0,'the rotating root is already in the skin palette');
    return body[7][0]-1;
  }
  const maximum=D.MarketPedEyes.gaze.maxShift;
  assert.ok(frame(0)>.95*maximum);
  assert.ok(frame(.5)<-.57*maximum,'the head has already turned past the target');
  assert.ok(Math.abs(frame(1))<1e-6,'the target is behind the head at the last key');
});
