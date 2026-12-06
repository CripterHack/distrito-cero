'use strict';
const fs = require('node:fs');
const path = require('node:path');
const crypto = require('node:crypto');
const assert = require('node:assert/strict');
const {decodeGlb} = require('../export_human_tangents.cjs');
const {checkReport} = require('./validate_glb.cjs');

const hash = bytes => crypto.createHash('sha256').update(bytes).digest('hex');

async function validateDirectory(directory, dependency, sourceHtml) {
 const moduleRoot = path.resolve(dependency);
 const info = JSON.parse(fs.readFileSync(path.join(moduleRoot, 'package.json')));
 assert.equal(info.name, 'gltf-validator'); assert.equal(info.version, '2.0.0-dev.3.10');
 const validator = require(moduleRoot);
 let expectedHtml = sourceHtml && hash(fs.readFileSync(sourceHtml));
 const results = [];
 for (const [preset, outfit, name] of [['nomada', 0, 'nomada-urbano'], ['aurora', 1, 'aurora-entallado']]) {
  const file = name+'.glb';
  const bytes = fs.readFileSync(path.join(directory, file));
  const meta = JSON.parse(fs.readFileSync(path.join(directory, name+'.json')));
  assert.equal(meta.file, file); assert.equal(meta.bytes, bytes.length); assert.equal(meta.sha256, hash(bytes));
  assert.equal(meta.preset, preset); assert.equal(meta.look.outfit, outfit);
  assert.match(meta.htmlSha256, /^[a-f0-9]{64}$/);
  expectedHtml ??= meta.htmlSha256;
  assert.equal(meta.htmlSha256, expectedHtml);
  const {document: doc} = decodeGlb(bytes);
  assert.equal(doc.extras.htmlSha256, expectedHtml); assert.deepEqual(doc.extras.appearance, meta.look);
  assert.equal(doc.skins.length, 1); assert.equal(doc.skins[0].joints.length, 49);
  assert.equal(new Set(doc.animations.map(a=>a.name)).size, 11);
  const groups = new Map(meta.drawn.map(p=>[p.name,p]));
  assert.equal(groups.size, meta.drawn.length);
  assert.deepEqual([...groups.keys()].sort(), doc.meshes.map(m=>m.name).sort());
  const common = ['face','skin','hair','eye','iris','pupil','nails','root','locks'];
  const clothes = outfit === 0 ? ['jacket','shirt','jeans','shoes'] : ['jacket','pants','rubber','sole','metal'];
  assert.deepEqual([...groups.keys()].sort(), [...common,...clothes].sort());
  const sourceCount = meta.drawn.reduce((n,p)=>n+p.vertices/3,0);
  assert.equal(meta.sourceTriangles,sourceCount);
  for(const name of ['root','locks']){
   const material=doc.materials.find(m=>m.name===name);
   const pbr=material.pbrMetallicRoughness;
   assert.ok(Number.isInteger(pbr.baseColorTexture?.index),name+' needs native hair pigment and coverage');
   assert.ok(Number.isInteger(pbr.metallicRoughnessTexture?.index),name+' needs native fiber roughness');
   if(meta.directionalGroom){
    const model=material.extensions?.KHR_materials_anisotropy;
    assert.ok(doc.extensionsUsed.includes('KHR_materials_anisotropy') && model?.anisotropyStrength>0);
    assert.ok(Number.isInteger(model.anisotropyTexture?.index),'A standard viewer must receive the strand axis');
    const geometry=doc.meshes.find(mesh=>mesh.name===name).primitives[0];
    assert.ok(Number.isInteger(geometry.attributes.TANGENT),'Directional fibres require an authored tangent');
    for(const info of [pbr.baseColorTexture,pbr.metallicRoughnessTexture]){
     const sampler=doc.samplers[doc.textures[info.index].sampler];
     assert.equal(sampler.wrapS,33071,'Clamp along the strands');
     assert.equal(sampler.wrapT,10497,'Wrap around the scalp');
    }
   }
   assert.equal(material.alphaMode,'MASK');assert.equal(material.alphaCutoff,.5);assert.equal(material.doubleSided,true);
  }
  if (meta.fittedRelief) {
   assert.equal(outfit,1);
   assert.deepEqual(doc.extras.fittedRelief,meta.fittedRelief);
   assert.match(doc.asset.copyright,/crease relief.*Higgsfield/);
   assert.match(meta.fittedRelief.sourceSha256,/^[0-9a-f]{64}$/);
   assert.match(meta.fittedRelief.outfitSha256,/^[0-9a-f]{64}$/);
  }
  if (outfit === 1) {
   const textures = new Set();
   for (const name of ['jacket','pants']) {
    const material = doc.materials.find(m=>m.name===name);
    const pbr = material.pbrMetallicRoughness;
    for (const slot of [pbr.baseColorTexture,pbr.metallicRoughnessTexture,material.normalTexture]) {
     assert.ok(Number.isInteger(slot?.index),'Missing fitted cloth map for '+name);
     textures.add(slot.index);
    }
    assert.equal(pbr.roughnessFactor,1); assert.equal(pbr.metallicFactor,0);
   }
   assert.equal(textures.size,6,'Jacket and denim require their own chart textures');
  }
  let triangles = 0;
  for (const [index,mesh] of doc.meshes.entries()) {
   const instances = doc.nodes.filter(n=>n.mesh===index);
   assert.equal(instances.length,1); assert.equal(instances[0].skin,0);
   assert.equal(mesh.primitives.length,1);
   const prim = mesh.primitives[0], group = groups.get(mesh.name);
   assert.ok(prim.attributes.JOINTS_0 !== undefined && prim.attributes.WEIGHTS_0 !== undefined);
   const count = doc.accessors[prim.indices].count/3;
   assert.equal(count,group.vertices/3-group.omittedCollapsedTriangles);
   if(doc.materials[prim.material].normalTexture)assert.ok(prim.attributes.TANGENT !== undefined);
   triangles += count;
  }
  assert.equal(meta.triangles,triangles);
  assert.ok(doc.images.every(im=>im.bufferView!==undefined&&!im.uri));
  const report = await validator.validateBytes(new Uint8Array(bytes), {
   uri:file, maxIssues:10000,
   externalResourceFunction: async()=>{throw Error('Profile contains an external dependency');}
  });
  fs.writeFileSync(path.join(directory,name+'-khronos.json'),JSON.stringify(report,null,2)+'\n');
  const counts = checkReport(report);
  assert.equal(counts.warnings,0,'Khronos reported a warning for '+file);
  results.push({file,sha256:meta.sha256,triangles,...counts});
 }
 return results;
}

if (require.main===module) {
 const [directory,dependency,html] = process.argv.slice(2);
 if(!directory || !dependency)throw Error('Usage: node tools/qa/validate_player_profiles.cjs PROFILE_DIRECTORY VALIDATOR_MODULE_DIRECTORY [SOURCE_HTML]');
 validateDirectory(directory,dependency,html).then(result=>console.log(JSON.stringify(result,null,2)))
  .catch(error=>{console.error(error);process.exitCode=1;});
}
