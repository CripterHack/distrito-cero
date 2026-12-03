'use strict';
// Verify that the editable meshes retain every visible street corner, including finger webs.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const {decodeGlb, accessor} = require('../tools/export_human_tangents.cjs');

const root = path.resolve(__dirname, '..');
const output = process.argv[2];
if (!output) throw new Error('Pass the directory produced by export_market_resident.py');
const context = vm.createContext({DC: {MarketPedPose: {}}, atob});
for (const name of ['market-ped-data', 'market-ped-asset']) {
  vm.runInContext(fs.readFileSync(path.join(root, 'src', name + '.js'), 'utf8'), context);
}
const resident = context.DC.MarketPedAsset;
const source = decodeGlb(fs.readFileSync(path.join(root, context.DC.MarketPedData.source)));
const read = (glb, index) => accessor(glb.document, glb.binary, index);
function inverseBindMatrices(glb) {
  const info = glb.document.accessors[glb.document.skins[0].inverseBindMatrices];
  const view = glb.document.bufferViews[info.bufferView];
  assert.equal(info.type, 'MAT4');
  assert.equal(info.componentType, 5126);
  assert.equal(info.count, 49);
  assert.equal(view.byteStride ?? 64, 64);
  const offset = (view.byteOffset ?? 0)+(info.byteOffset ?? 0);
  return glb.binary.subarray(offset, offset+info.count*64);
}
function equalAccessor(a, b) {
  assert.equal(a.a.count, b.a.count);
  for (let i = 0; i < a.a.count; i++) assert.ok(a.row(i).equals(b.row(i)));
}
for (const [lod, level] of resident.levels.entries()) {
  const file = path.join(output, 'lod'+lod, 'residente-mercado-lod'+lod+'.glb');
  const actual = decodeGlb(fs.readFileSync(file)), doc = actual.document;
  assert.equal(doc.skins.length, 1);
  assert.deepEqual(doc.skins[0].joints, source.document.skins[0].joints);
  assert.ok(inverseBindMatrices(actual).equals(inverseBindMatrices(source)));
  assert.deepEqual(doc.animations.map(a => a.name), source.document.animations.map(a => a.name));
  doc.animations.forEach((anim, i) => {
    const original = source.document.animations[i];
    assert.deepEqual(anim.channels, original.channels);
    for (const [j, sampler] of anim.samplers.entries()) {
      for (const k of ['input', 'output']) equalAccessor(read(actual, sampler[k]), read(source, original.samplers[j][k]));
    }
  });
  const model = resident.decodeLevel(lod), prims = doc.meshes[0].primitives;
  const groups = prims.map(p => ({
    index: read(actual, p.indices),
    attr: Object.fromEntries(Object.entries(p.attributes).map(([key,value]) => [key,read(actual,value)])),
    corner: 0,
  }));
  assert.equal(groups.length, 2);
  assert.ok(prims[0].attributes.TANGENT !== undefined);
  const body = doc.materials[prims[0].material];
  assert.equal(body.pbrMetallicRoughness.baseColorTexture.texCoord, 1, 'orbital colour needs its own UV set');
  assert.equal(body.normalTexture.texCoord ?? 0, 0);
  assert.equal(body.pbrMetallicRoughness.metallicRoughnessTexture.texCoord ?? 0, 0);
  assert.ok(groups[0].attr.TEXCOORD_1);
  for (let i = 0; i < model.length; i += 16) {
    const wall = model[i+7] < .05, g = groups[Number(wall)], idx = g.index.value(g.corner++);
    const uv = wall ? [(4.5+503*model[i+6])/512, (23.5-503*model[i+7])/28]
                    : [model[i+6], Math.min(1, Math.max(0, (1-model[i+7])*503/475))];
    for (const [key, start, n] of [['POSITION',0,3], ['NORMAL',3,3], ['JOINTS_0',8,4]]) {
      for (let k=0; k<n; k++) assert.ok(Math.abs(g.attr[key].value(idx,k)-model[i+start+k]) < 2e-6);
    }
    for (let k=0; k<4; k++) assert.equal(g.attr.WEIGHTS_0.value(idx,k), Math.round(255*model[i+12+k]));
    for (let k=0; k<2; k++) assert.ok(Math.abs(g.attr.TEXCOORD_0.value(idx,k)-uv[k]) < 2e-6);
  }
  for (const group of groups) assert.equal(group.corner,group.index.a.count);
  assert.equal(model.length/48,level.triangles);
  console.log('LOD',lod,level.triangles,'triangles;',groups[1].corner/3,'interdigital triangles;',doc.animations.length,'source clips');
}
