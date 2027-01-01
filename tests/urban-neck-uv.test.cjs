'use strict';
const assert = require('node:assert/strict');
const fs = require('node:fs');
const test = require('node:test');
const vm = require('node:vm');

// Run the real garment decoder, fits and V flip. Model only the buffer transfers.
async function stage() {
  const prior = {};
  const gl = {
    ARRAY_BUFFER:1, ARRAY_BUFFER_BINDING:2, BUFFER_SIZE:3, NO_ERROR:0,
    bound:prior, writes:0, createTexture:()=>({}), getError:()=>0, isContextLost:()=>false,
    getParameter(key) { assert.equal(key,this.ARRAY_BUFFER_BINDING); return this.bound; },
    bindBuffer(target,vbo) { assert.equal(target,this.ARRAY_BUFFER); this.bound=vbo; },
    getBufferParameter(target,key) { assert.equal(key,this.BUFFER_SIZE); return this.bound.byteLength; },
    getBufferSubData(target,offset,dest) {
      new Uint8Array(dest.buffer,dest.byteOffset,dest.byteLength).set(new Uint8Array(this.bound,offset,dest.byteLength));
    },
    bufferSubData(target,offset,src) {
      this.writes++;
      new Uint8Array(this.bound,offset,src.byteLength).set(new Uint8Array(src.buffer,src.byteOffset,src.byteLength));
    },
  };
  class Renderer {
    constructor() {
      this.gl=gl; this.meshes={}; this.static={}; this.dynamic={}; this.lodParts=[[]];
    }
    createSkinMesh(data) { return {vbo:data.buffer, count:data.length/16, skinned:true}; }
  }
  const DC={Renderer,loadStreetAtlas:async()=>true};
  const env=vm.createContext({DC,atob});
  env.window=env;
  for (const name of ['player-outfit-data','player-outfit-materials','garment-fit','jacket-fit','player-outfit-renderer']) {
    vm.runInContext(fs.readFileSync('src/'+name+'.js','utf8'),env);
  }
  const r=new DC.Renderer();
  await r.playerOutfitReady;
  vm.runInContext(fs.readFileSync('tools/qa/urban_neck_uv.js','utf8'),env);
  const buffers=Object.fromEntries(r.playerOutfitParts.map(p=>[p.name,new Float32Array(r.meshes[p.key].vbo)]));
  const original=Object.fromEntries(Object.entries(buffers).map(([k,v])=>[k,v.slice()]));
  return {start:()=>env.urbanNeckUV(r),buffers,original,gl,prior};
}

test('the eight front seam faces alone change, with exact restoration across mode switches',async()=>{
  const {start,buffers,original,gl,prior}=await stage();
  const {report,set}=start();
  const ids={jacket:[4089,4243,4245,4578,5132],shirt:[419,450,801],jeans:[],shoes:[]};
  assert.equal(report.textureSize,1024);
  assert.equal(report.faces.length,8);
  assert.equal(report.excluded.length,1);
  assert.equal(report.excluded[0].part,'jacket');
  assert.equal(report.excluded[0].triangle,1961);
  assert.equal(gl.writes,0);
  assert.equal(gl.bound,prior);
  for (const mode of ['uv','omit','uv','base']) {
    assert.equal(set(mode),mode);
    assert.equal(gl.bound,prior);
    for (const [part,data] of Object.entries(buffers)) {
      const expected=original[part].slice();
      for (const id of ids[part]) {
        const start=id*48;
        if (mode==='omit') {
          for (const j of [16,32]) expected.copyWithin(start+j,start,start+16);
        } else if (mode==='uv') {
          const offsets=[6,22,38].map(i=>start+i);
          let changes=0;
          const [a,b,c]=offsets.map(off=>{
            for (const k of [off,off+1]) {
              if (data[k]===expected[k]) continue;
              changes++;
              const orig=original[part];
              assert.ok(offsets.some(j=>j!==off && orig[j]===orig[off] && orig[j+1]===orig[off+1]));
              assert.equal(Math.floor(1024*data[k]),Math.floor(1024*expected[k]));
              assert.ok([-1,1].some(sign=>data[k]===Math.fround(orig[k]+sign/65535)));
              expected[k]=data[k];
            }
            return [data[off],data[off+1]];
          });
          assert.equal(changes,1);
          assert.ok((b[0]-a[0])*(c[1]-a[1])>(c[0]-a[0])*(b[1]-a[1]));
        }
      }
      assert.deepEqual(new Uint8Array(data.buffer),new Uint8Array(expected.buffer));
    }
  }
  assert.throws(()=>set('other'),/mode/i);
});

test('an unexpected UV collapse stops the probe before the first write',async()=>{
  const {start,buffers,gl,prior}=await stage();
  buffers.shirt.copyWithin(22,6,8);
  assert.throws(start,/shirt/);
  assert.equal(gl.writes,0);
  assert.equal(gl.bound,prior);
});
