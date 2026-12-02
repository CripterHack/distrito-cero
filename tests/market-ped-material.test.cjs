'use strict';
const test = require('node:test'), assert = require('node:assert/strict');
const fs = require('node:fs'), vm = require('node:vm');
const {decodeGlb,accessor} = require('../tools/export_human_tangents.cjs');

function resident(){
 const ctx=vm.createContext({DC:{Renderer:class{sceneUniforms(){}}},atob,Uint8Array,Float32Array,DataView});
 for(const source of ['data','pose','asset','renderer'])
  vm.runInContext(fs.readFileSync('src/market-ped-'+source+'.js','utf8'),ctx);
 return ctx.DC;
}

function uniforms(D,ready,pass){
 const writes=new Map(),units=[];
 const r=Object.create(D.Renderer.prototype);
 Object.assign(r,{sceneProgram:{},basicSceneProgram:{},marketPedLoaded:true,playerOutfitLoaded:ready,
  uniform:(_,name)=>name,marketPedTexture:{},gl:{TEXTURE0:0,TEXTURE_2D:1,activeTexture:unit=>units.push(unit),
   bindTexture(){},uniform1i:(key,value)=>writes.set(key,value),uniform2f:(key,a,b)=>writes.set(key,[a,b])}});
 r.sceneUniforms(null,null,0,{},pass==='basic'?r.basicSceneProgram:r.sceneProgram);
 return {writes,units};
}

test('the resident only reads the shared 1K maps when ready and leaves the static shader unbound',()=>{
 const D=resident();
 const active=uniforms(D,true), waiting=uniforms(D,false), basic=uniforms(D,true,'basic');
 const uv=active.writes.get('uMarketPedBodyUV');assert.ok(uv && uv[0]>1 && uv[1]>0);
 assert.equal(waiting.writes.get('uMarketPedBodyUV')[0],0);
 assert.equal(basic.writes.size,0);assert.deepEqual(active.units,[11]);assert.deepEqual(waiting.units,[11]);
});

test('both crowd LODs recover original body UVs and keep the source hand walls in the separate swatch',()=>{
 const D=resident(), [scale,cut]=uniforms(D,true).writes.get('uMarketPedBodyUV')||[];
 assert.ok(Number.isFinite(scale));
 const {document:d,binary:b}=decodeGlb(fs.readFileSync('assets/higgsfield-20261125/character-walk.glb'));
 const {primitives:ps}=d.meshes[0], body=new Map(), hands=new Set();
 const coord=xyz=>xyz.join(',');
 for(const [pi,p] of ps.entries()){
  const pos=accessor(d,b,p.attributes.POSITION),uv=accessor(d,b,p.attributes.TEXCOORD_0);
  for(let i=0;i<pos.a.count;i++){
   const k=coord([0,1,2].map(j=>pos.value(i,j)));
   if(pi===1){hands.add(k);continue;}
   if(!body.has(k))body.set(k,[]);
   body.get(k).push([uv.value(i,0),uv.value(i,1)]);
  }
 }
 for(const lod of [0,1]){
  const data=D.MarketPedAsset.decodeLevel(lod);
  let swatch=0,skin=0;
  for(let i=0;i<data.length;i+=48){
   const wall=data[i+7]<cut;
   for(const off of [i,i+16,i+32]){
    const k=coord(Array.from(data.subarray(off,off+3))),u=data[off+6],v=data[off+7];
    assert.equal(v<cut,wall,'triangle crosses the gap between charts');
    if(wall){assert.ok(hands.has(k));continue;}
    const originalTopDownV=(1-v)*scale;
    assert.ok(body.get(k)?.some(([x,y])=>Math.abs(u-x)<4e-7&&Math.abs(originalTopDownV-y)<4e-7),'source UV mismatch');
   }
   if(wall)swatch++;else skin++;
  }
  assert.equal(swatch,1062);assert.ok(skin>4000);
 }
});

test('the 1K pigment, normal and ORM and the street mesh have the same 4K donor',()=>{
 const D=resident();vm.runInNewContext(fs.readFileSync('src/player-outfit-materials.js','utf8'),{DC:D});
 assert.equal(D.PlayerOutfitMaps.sourceSha256,D.MarketPedData.sourceSha256);
 assert.equal(D.PlayerOutfitMaps.size,1024);
 for(const kind of ['color','normal','orm'])assert.match(D.PlayerOutfitMaps[kind],/^data:image\/webp;base64,/);
});
