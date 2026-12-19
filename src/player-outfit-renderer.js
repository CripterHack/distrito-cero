/* The two cuts share the native player rig, hands, head and identity. */
'use strict';
(function(D){
 const cutMaterials = {jacket:54, shirt:55, jeans:56, shoes:57};
 const classicGarments = new Set(['jacket','pants','rubber','sole','metal']);
 const maps = [['color','uPlayerCoatColor'], ['normal','uPlayerCoatNormal'], ['orm','uPlayerCoatOrm']];
 class PlayerOutfitRenderer extends D.Renderer {
  constructor(...args){
   super(...args);
   this.playerOutfitParts = D.PlayerOutfitData.parts.map(part => {
    const key = 'playerOutfit_' + part.name, data = D.PlayerOutfitData.decode(part);
    if(part.name==='jeans')D.GarmentFit.jeans(data,true);
    if(part.name==='shirt')D.JacketFit.frontSeam(data);
    if(part.name==='jacket')D.JacketFit.fit(data);
    // Source UVs are glTF top-down. The renderer uploads the image bottom-up.
    for(let i=7;i<data.length;i+=16)data[i]=1-data[i];
    const mesh = this.createSkinMesh(data);
    mesh.crowd = true;
    this.meshes[key] = mesh; this.static[key] = []; this.dynamic[key] = [];
    return {key,name:part.name,material:cutMaterials[part.name],color:[1,1,1],vertices:mesh.count};
   });
   this.playerUrbanParts = this.lodParts[0].filter(part => !classicGarments.has(part.name)).concat(this.playerOutfitParts);
   this.playerOutfitTextures = maps.map(() => this.gl.createTexture());
   this.playerOutfitReady = Promise.all(maps.map(([name],i) =>
    D.loadStreetAtlas(this,this.playerOutfitTextures[i],D.PlayerOutfitMaps[name],12+i,10)
   )).then(results => (this.playerOutfitLoaded=results.every(Boolean)));
  }
  sceneUniforms(...args){
   super.sceneUniforms(...args);
   const program = args[4] || this.sceneProgram, gl=this.gl;
   if(program===this.basicSceneProgram)return;
   for(let i=0;i<maps.length;i++){
    gl.activeTexture(gl.TEXTURE0+12+i);
    gl.bindTexture(gl.TEXTURE_2D,this.playerOutfitLoaded?this.playerOutfitTextures[i]:this.white);
    gl.uniform1i(this.uniform(program,maps[i][1]),12+i);
   }
  }
 }
 D.Renderer=PlayerOutfitRenderer;
})(DC);
