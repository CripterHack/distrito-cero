'use strict';
const test=require('node:test'), assert=require('node:assert/strict');
const fs=require('node:fs'),vm=require('node:vm'),crypto=require('node:crypto');
const read=file=>fs.readFileSync(file,'utf8');
const hash=data=>crypto.createHash('sha256').update(data).digest('hex');

function fixture(){
 const images=[], uploads=[], deleted=[];
 const DC={PlayerHands:{skin:{}},SkinRig:{bones:Array(49)}};
 const ctx=vm.createContext({DC,Image:class{constructor(){images.push(this);}},console});
 for(const mod of ['core','graphics-resources','hand-detail','renderer','realism-renderer'])
  vm.runInContext(read('src/'+mod+'.js'),ctx);
 let active=0,flip=false,lost=false;
 const prior={id:0},units=new Map([[9,prior]]);
 const gl={
  ACTIVE_TEXTURE:1,TEXTURE_BINDING_2D:2,UNPACK_FLIP_Y_WEBGL:3,TEXTURE9:9,
  isContextLost:()=>lost,activeTexture:u=>{active=u;},bindTexture:(_,t)=>units.set(active,t),
  getParameter:key=>key===1?active:key===2?units.get(active):flip,
  pixelStorei:(_,x)=>{flip=x;},texParameteri(){},generateMipmap(){},
  texImage2D(...args){uploads.push({active,flip,texture:units.get(active),data:args.at(-1)});}
 };
 for(const k of ['Buffer','Texture','Framebuffer','Renderbuffer','VertexArray','Program','Shader']){
  gl['create'+k]=()=>({kind:k});
  gl['delete'+k]=v=>deleted.push(v);
 }
 const create=()=>{
  const r=Object.create(DC.Renderer.prototype);
  r.gl=gl;r.resources=new DC.GLResources(gl);r.handDetailReady=r.loadHandDetail();
  return r;
 };
 return {DC,images,uploads,deleted,create,lost:v=>{lost=v;},
  restored:()=>active===0&&flip===false&&units.get(9)===prior};
}

test('embedded pigment exactly matches the CC0 hand chart and its provenance',()=>{
 const {DC}=fixture(),m=JSON.parse(read('assets/hand-detail/manifest.json'));
 const png=fs.readFileSync('assets/hand-detail/pigment.png');
 assert.match(m.license,/CC0.*MakeHuman HM08.*Aksel Skin by Mindfront/);
 assert.deepEqual(m.inputSha256,{
  'base.obj':'8e761e6624b8f54536409135d1636da63b32486a90d4897f84e121d144f6fb4c',
  'adult.target':'70e228ba7164737dae664454394536fc5935fa48d333c1a97d77e2dc6eacc5f5',
  'Aksel_Skin_diffuse.png':'268ee6d1ea9665f8050d040c7b47971884428628021418ae52f68912859f5e60'
 });
 assert.equal(hash(png),m.sha256);
 assert.equal(DC.HandDetail.uri,'data:image/png;base64,'+png.toString('base64'));
 assert.equal(DC.HandDetail.sha256,m.sha256);
 assert.equal(png[25],0,'single grayscale channel');
 assert.deepEqual([png.readUInt32BE(16),png.readUInt32BE(20)],[416,400]);
 assert.equal(m.dorsalContrast,.60);
 assert.ok(Math.abs(m.gainMean-1)<.003);
 assert.ok(m.pairedBilinearDifferencesP95_Max[1]<.02);
 assert.ok(m.wristBilinearMaxError<.001);
});

test('hand pigment uploads only for the current GL generation and restores pixel state',async()=>{
 const f=fixture(),old=f.create();f.lost(true);
 const image=f.images[0];Object.assign(image,{width:416,height:400});image.onload();
 assert.equal(await old.handDetailReady,false);
 f.lost(false);
 const stale=f.create(),r=f.create();
 for(const im of f.images.slice(1)){Object.assign(im,{width:416,height:400});im.onload();}
 assert.equal(await stale.handDetailReady,false);
 assert.equal(await r.handDetailReady,true);
 assert.equal(f.uploads.length,1);
 const entry=f.uploads[0];
 assert.equal(entry.texture,r.handDetailTexture);assert.equal(entry.active,9);
 assert.equal(entry.flip,true);assert.ok(f.restored());
 r.resources.dispose();assert.deepEqual(f.deleted,[entry.texture]);
});

test('a missing or failed hand map leaves the original skin and sampler intact',async()=>{
 const f=fixture(),r=f.create();f.images[0].onerror();
 assert.equal(await r.handDetailReady,false);
 delete f.DC.HandDetail;
 assert.equal(await f.create().handDetailReady,false);
 const legacy=fixture();delete legacy.DC.PlayerHands;
 assert.equal(await legacy.create().handDetailReady,false);
 assert.equal(legacy.images.length,0);
 assert.equal(f.uploads.length,0);assert.ok(f.restored());
});

test('a rejected R8 upload releases the texture and leaves the previous GL state usable',async()=>{
 const f=fixture(),r=f.create();
 r.gl.texImage2D=()=>{throw Error('upload failure');};
 Object.assign(f.images[0],{width:416,height:400}).onload();
 assert.equal(await r.handDetailReady,false);
 assert.equal(r.handDetailTexture,undefined);
 assert.equal(f.deleted.length,1);assert.equal(r.resources.stats().counts.Texture,0);
 assert.ok(f.restored());
});

test('only the LOD0 skin draw gets pigment, even with a partial batch failure',async()=>{
 const f=fixture(),r=f.create(),g=r.gl;
 Object.assign(f.images[0],{width:416,height:400}).onload();
 await r.handDetailReady;
 const draws=[],uniforms={};
 let active='scene',mesh,fail=false;
 Object.assign(g,{
  getParameter:()=>active,useProgram:p=>{active=p;},bindVertexArray:vao=>{mesh=vao;},
  uniform1i:(name,value)=>{uniforms[name]=value;},uniform1f(){},uniform3fv(){},
  bindBuffer(){},enableVertexAttribArray(){},vertexAttribPointer(){},vertexAttribDivisor(){},
  drawArraysInstanced(){
   if(fail)throw Error('draw failure');
   draws.push([mesh,!!uniforms.uUseHandPigment]);
  }
 });
 r.sceneProgram='scene';r.shadowProgram='shadow';r.uniform=(_,name)=>name;
 const names=['hero_skin','hero_nails','crowd1_skin','crowd2_skin'];
 r.meshes=Object.fromEntries(names.map(vao=>[vao,{vao,skinned:true,chunks:[],dynamicCount:1,count:3}]));
 r.drawMeshes();
 assert.equal(uniforms.uHandPigment,9);
 assert.deepEqual(draws,names.map(name=>[name,name==='hero_skin']));
 draws.length=0;active='shadow';r.drawMeshes();
 assert.deepEqual(draws,names.map(name=>[name,false]));
 active='scene';fail=true;
 assert.throws(()=>r.drawMeshes(),/draw failure/);
 assert.equal(uniforms.uUseHandPigment,0);
});
