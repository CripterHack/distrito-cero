'use strict';
const {readFileSync}=require('node:fs'),vm=require('node:vm');
const test=require('node:test'),assert=require('node:assert/strict');
const ctx={DC:{SkinRig:{bones:Array(49)}},console};
vm.createContext(ctx);
for(const file of ['core','renderer'])vm.runInContext(readFileSync('src/'+file+'.js','utf8'),ctx);
const {Renderer}=ctx.DC;
function renderer(daylight,rain,previewStudio=false){
 const r=Object.create(Renderer.prototype);
 Object.assign(r,{daylight,rain,previewStudio});
 return r;
}
test('the low evening sun lights the street with warmer, more lateral light than midday',()=>{
 const [night,evening,noon]=[0,.4,1].map(t=>renderer(t,0).cityLight());
 for(const f of [night,evening,noon]){
  assert.ok(Math.abs(Math.hypot(...f.sun)-1)<1e-6);
  for(const v of [f.direct,f.zenith,f.horizon])assert.ok(v.every(x=>x>0&&Number.isFinite(x)));
 }
 assert.ok(evening.sun[1]<.38&&noon.sun[1]>.68);
 assert.ok(evening.direct[0]/evening.direct[2]>1.8);
 assert.ok(night.direct[2]>night.direct[0]&&night.direct[2]<noon.direct[2]);
 assert.ok(night.horizon[0]<.14&&noon.horizon[0]>.48);
});
test('overcast daylight softens the key, without moving the shadow or regrading studio presets',()=>{
 const clear=renderer(.626,0).cityLight(),rain=renderer(.626,1).cityLight();
 assert.deepEqual(clear.sun,rain.sun);
 assert.ok(rain.direct[0]<clear.direct[0]*.8);
 assert.notDeepEqual(clear.zenith,rain.zenith);
 assert.deepEqual(renderer(.5,0,true).cityLight(),renderer(.5,1,true).cityLight());
 assert.ok(renderer(.5,0,true).cityLight().sun[1]>.7);
});
test('sky, reflection, static and skinned draws use identical frame lighting',()=>{
 const r=renderer(.43,1),p=r.cityLight();
 const programs=['sky','basic','dynamic'],calls=new Map();
 Object.assign(r,{gl:{uniform3fv:(name,value)=>calls.set(name,value)},uniform:(program,name)=>program+name});
 for(const key of programs)r.bindCityLight(key,p);
 for(const key of programs)for(const [uniform,field] of [['uSun','sun'],['uDirect','direct'],['uZenith','zenith'],['uHorizon','horizon']])
  assert.deepEqual(calls.get(key+uniform),p[field]);
});

test('the contact pass samples the scene depth in place and releases it with the colour target',()=>{
 let i=0;const storage=[],deleted=[];
 const gl={DEPTH_COMPONENT24:33190,FRAMEBUFFER_COMPLETE:1,createTexture:()=>({texture:++i}),createRenderbuffer:()=>({renderbuffer:++i}),createFramebuffer:()=>({fb:++i}),
   checkFramebufferStatus:()=>1,texImage2D:(...args)=>storage.push(args.slice(2,5)),deleteTexture:t=>deleted.push(t)};
 for(const k of ['bindTexture','texParameteri','bindFramebuffer','framebufferTexture2D','bindRenderbuffer','renderbufferStorage','framebufferRenderbuffer','deleteFramebuffer','deleteRenderbuffer'])gl[k]=()=>{};
 const r=Object.assign(renderer(1,0),{gl});
 const scene=r.targetBuffer(720,440,true,true),reflection=r.targetBuffer(360,220);
 assert.ok(scene.depthTex?.texture&&!scene.db);
 assert.ok(reflection.db?.renderbuffer&&!reflection.depthTex);
 assert.deepEqual(storage.filter(s=>s[0]===33190),[[33190,720,440]]);
 r.deleteTarget(scene);r.deleteTarget(reflection);
 assert.deepEqual(new Set(deleted),new Set([scene.depthTex,scene.tex,reflection.tex]));
});

test('the title frame keeps the player and the parked sedan visible without changing game state',()=>{
 const D=ctx.DC,p={x:5,y:0,z:8,yaw:0,car:null},car={x:5,z:11,yaw:0};
 for(const aspect of [16/9,4/3,390/844]){
  const r=Object.assign(renderer(.62,1),{camera:{},canvas:{width:aspect*800,height:800},reducedMotion:true});
  const sim={time:0,player:p,cars:[car],actor:()=>p},before=JSON.stringify(sim);
  function project(time){
   sim.time=time;r.updateCamera(sim,.017,{menu:true});
   const c=r.camera,projection=D.M4.perspective(r.fovOverride||Math.PI*.36,aspect,.15,1000);
   const m=D.M4.multiply(projection,D.M4.lookAt(c.eye,c.target));
   return [D.M4.project(m,[5,1.6,8]),D.M4.project(m,[5,.85,11])];
  }
  const shot=project(0);
  assert.equal(JSON.stringify(sim),before);
  assert.deepEqual(shot,project(32),'reduced motion must disable the title dolly');
  for(const q of shot)assert.ok(q&&Math.abs(q[0])<.96&&Math.abs(q[1])<.94,JSON.stringify(shot));
  if(aspect>1)assert.ok(shot[0][0]>.33&&shot[1][0]>0,JSON.stringify(shot));
 }
});
