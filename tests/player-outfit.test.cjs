'use strict';
const assert = require('node:assert/strict');
const fs = require('node:fs');
const test = require('node:test');
const vm = require('node:vm');

function stage() {
  class Renderer {
    constructor() {
      this.lodParts = [[{name:'face'}, {name:'skin'}, {name:'iris'}, {name:'jacket'}, {name:'pants'}, {name:'rubber'}, {name:'sole'}, {name:'metal'}]];
      this.dynamic = {}; this.static = {}; this.meshes = {};
      this.gl = {createTexture:() => ({}), TEXTURE0:100, TEXTURE_2D:5};
    }
    createSkinMesh(data) { return {count:data.length / 16}; }
  }
  const uploads = [];
  const DC = {Renderer, loadStreetAtlas:async (r,t,s,unit,level) => { uploads.push([unit,level]); return true; }};
  const context = vm.createContext({DC, Uint8Array, Float32Array, DataView, atob, Uint16Array});
  for (const file of ['player-outfit-data','player-outfit-materials','garment-fit','jacket-fit','player-outfit-renderer']) {
    vm.runInContext(fs.readFileSync('src/'+file+'.js','utf8'),context);
  }
  return {DC,uploads};
}

test('the urban outfit keeps the player head and extremities, replaces the original garments exactly once and loads three PBR maps', async () => {
  const {DC,uploads} = stage(), renderer = new DC.Renderer();
  assert.ok(await renderer.playerOutfitReady);
  assert.equal(renderer.playerOutfitLoaded,true);
  assert.deepEqual(uploads,[[12,10],[13,10],[14,10]]);
  assert.deepEqual(Array.from(renderer.playerOutfitParts,p=>p.material),[54,55,56,57]);
  assert.deepEqual(Array.from(renderer.playerUrbanParts,p=>p.name),['face','skin','iris','jacket','shirt','jeans','shoes']);
  for (const part of renderer.playerOutfitParts) {
    assert.ok(renderer.meshes[part.key].crowd);
    assert.equal(renderer.meshes[part.key].count,part.vertices);
    assert.ok(part.vertices>=3 && part.vertices%3===0);
  }
});
