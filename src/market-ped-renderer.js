/* Draw the authored market resident in the existing crowd passes and palette texture. */
'use strict';
(function(D){
 const model='mercado-higgsfield',material=52,atlasUnit=11;
 // market_ped_atlas.py packs body V into the upper 475 intervals of a 503-interval chart.
 // The separate finger-wall chart ends at 19/503; the body starts at 28/503.
 const bodyVScale=503/475,chartSplit=23.5/503;
 const wrap=value=>value-Math.floor(value);
 function blinkSeed(n){
  const id=String(n.personId??n.id??n.variant??0);
  let hash=0;
  for(let i=0;i<id.length;i++)hash=(Math.imul(hash,31)+id.charCodeAt(i))|0;
  return D.rng(hash)();
 }
 function gazeToward(player,x,z,yaw,palette){
  if(!player)return 0;
  const dx=player.x-x,dz=player.z-z,range=Math.hypot(dx,dz);
  if(!(range>.3&&range<8))return 0;
  // The turn clip rotates the skull while the instance stays at its starting yaw.
  // Column Z of the posed head's skin matrix is its actual local forward axis.
  const head=4*16,facing=yaw+Math.atan2(palette[head+8],palette[head+10]);
  const sin=Math.sin(facing),cos=Math.cos(facing);
  const side=(cos*dx-sin*dz)/range,front=(sin*dx+cos*dz)/range;
  const attention=D.clamp((front-.20)/.40,0,1)*D.clamp((8-range)/3,0,1);
  const excursion=Math.sign(side)*D.clamp((Math.abs(side)-.025)/.625,0,1);
  return D.MarketPedEyes.gaze.maxShift*attention*excursion;
 }
 class MarketPedRenderer extends D.Renderer{
  constructor(...args){
   super(...args);
   this.marketPedMotion=new WeakMap();
   this.marketEyeOrigins=new Float32Array(D.MarketPedEyes.origins.flat());
   const gaze=D.MarketPedEyes.gaze;
   const centers=gaze.origins.flatMap(([x,y])=>[x+gaze.patchSize[0]/2,y+gaze.patchSize[1]/2]);
   this.marketGazeMap=new Float32Array([...centers,gaze.centerX,gaze.centerY,gaze.pixelsPerMetre,gaze.patchSize[1]/2-.5]);
   const blink=D.MarketPedEyes.blink;
   this.marketBlinkMap=new Float32Array([blink.contourRow+.5-gaze.patchSize[1]/2,blink.upperDepth,blink.lowerDepth,blink.upperShare]);
   this.marketLidSkinOffset=blink.upperSkinRow-blink.contourRow;
   for(const [lod] of D.MarketPedAsset.levels.entries()){
    const key='marketPed'+lod,mesh=this.createSkinMesh(D.MarketPedAsset.decodeLevel(lod));
    mesh.crowd=true;mesh.linearCrowd=true;
    this.meshes[key]=mesh;this.static[key]=[];this.dynamic[key]=[];
   }
   this.marketPedTexture=this.gl.createTexture();
   this.marketPedReady=D.loadStreetAtlas(this,this.marketPedTexture,D.MarketPedAsset.atlas,atlasUnit,6,D.MarketPedEyes.color)
    .then(ready=>(this.marketPedLoaded=ready));
  }
  sceneUniforms(...args){
   super.sceneUniforms(...args);
   const g=this.gl,program=args[4]||this.sceneProgram;
   if(program===this.basicSceneProgram)return;
   g.activeTexture(g.TEXTURE0+atlasUnit);
   g.bindTexture(g.TEXTURE_2D,this.marketPedLoaded?this.marketPedTexture:this.white);
   g.uniform1i(this.uniform(program,'uMarketPedAtlas'),atlasUnit);
   g.uniform2fv(this.uniform(program,'uMarketEyeOrigins[0]'),this.marketEyeOrigins);
   g.uniform4fv(this.uniform(program,'uMarketGazeMap[0]'),this.marketGazeMap);
   g.uniform4fv(this.uniform(program,'uMarketBlinkMap'),this.marketBlinkMap);
   g.uniform1f(this.uniform(program,'uMarketLidSkinOffset'),this.marketLidSkinOffset);
   g.uniform2f(this.uniform(program,'uMarketEyeSurface'),D.MarketPedEyes.normalSlope,D.MarketPedEyes.roughnessFloor);
   g.uniform2f(this.uniform(program,'uMarketPedBodyUV'),this.playerOutfitLoaded?bodyVScale:0,chartSplit);
  }
  updateDynamic(sim){
   super.updateDynamic(sim);
   this.castStats.marketPed=this.meshes.marketPed0.dynamicCount+this.meshes.marketPed1.dynamicCount;
  }
  renderPerson(n,isPlayer=false){
   if(isPlayer||n.visualModel!==model||n.seated||this.previewStudio||this.heroFallback||
      !this.marketPedLoaded||this.castCursor>=128)return super.renderPerson(n,isPlayer);

   const eye=this.camera.eye,y=(n.groundY||0)+(n.y||0);
   const distance=Math.hypot(n.x-eye[0],y+.9-eye[1],n.z-eye[2]);
   const lod=Math.min(1,this.chooseLOD(n,false,distance)),key='marketPed'+lod;
   const t=this.currentTime,stunned=n.combatStunUntil>t,speed=stunned?0:(n.moveSpeed??n.speed??0);
   const walking=D.clamp(speed/.65,0,1),running=D.clamp((speed-1.50)/(3.78-1.50),0,1);
   const tilt=stunned?.36:n.combatHitUntil>t?-.17*Math.sin(Math.PI*D.clamp((n.combatHitUntil-t)/.45,0,1)):0;
   const last=this.marketPedMotion.get(n),dt=last?t-last.time:Infinity;
   // Fade between clips in game time; a paused or repeated draw keeps the pose fixed.
   const blend=dt<0?1:1-Math.exp(-12*dt);
   const step=n.sidewalkRoute?.brake,brake=step&&D.MarketPedAsset.clips[step.clip]?step:null;
   const finishedBrake=last?.braking && !brake;
   const walk=finishedBrake && (n.sidewalkRoute.wait>0 || speed<.01)?0:D.lerp(last?.walk??walking,walking,blend),run=D.lerp(last?.run??running,running,blend);
   const reaction=D.lerp(last?.reaction??tilt,tilt,blend);
   const turn=D.MarketPedAsset.clips.Giro && n.sidewalkRoute?.turn;
   // The turn ends on Reposo's first key in the new facing direction.
   const idleStart=last&&dt>=0?((last.turning&&!turn||finishedBrake)?t:last.idleStart):0;
   const slot=this.castCursor++,stride=D.SkinRig.paletteStride;
   const palette=this.posePixels.subarray(slot*stride,(slot+1)*stride);
   const walkPhase=wrap((n.phase||0)/(2*Math.PI)),idlePhase=wrap((t-idleStart)/D.MarketPedAsset.clips.Reposo.duration);
   if(brake){
    D.MarketPedAsset.writePalette(palette,walkPhase,idlePhase,walk,run,brake.progress,1,brake.clip);
   }else if(turn){
    // Preserve the incoming pose briefly when panic reverses a moving actor.
    const entry=D.clamp(turn.progress/.13,0,1);
    D.MarketPedAsset.writePalette(palette,walkPhase,idlePhase,walk,run,turn.progress,entry*entry*(3-2*entry));
   }else D.MarketPedAsset.writePalette(palette,walkPhase,idlePhase,walk,run);
   const x=brake?brake.startX:n.x,z=brake?brake.startZ:n.z,yaw=turn?turn.startYaw:n.yaw;
   const player=this.currentSim.actor?.()??this.currentSim.player;
   // Eyes lead the head. Sample them again after the slower upper-body turn
   // so that only the remaining excursion reaches the eye material.
   const request=turn||brake||stunned||n.panic>0||n.combatHitUntil>t?0:
    .36*(1-run)*gazeToward(player,x,z,yaw,palette)/D.MarketPedEyes.gaze.maxShift;
   // At the first sighting only the eyes can acquire a target. There is
   // no elapsed time to rotate the spine or skull, even after a clock reset.
   const attention=last&&dt>=0?D.lerp(last.attention,request,1-Math.exp(-5*dt)):0;
   D.MarketPedPose?.glance(palette,attention);
   const target=gazeToward(player,x,z,yaw,palette);
   const gaze=last&&dt>=0?D.lerp(last.gaze,target,blend):target;
   const seed=last?.blinkSeed??blinkSeed(n);
   // Use the cast's simulation-time eyelid cycle. Lashes remain in contact for
   // the top of the stroke, including when the peak falls between two frames.
   const closure=Math.min(1,D.SkinRig.blink(t,seed)/.92);
   this.marketPedMotion.set(n,{time:t,walk,run,reaction,idleStart,turning:!!turn,braking:!!brake,attention,gaze,blinkSeed:seed});
   // Material 52 carries gaze and lid opening in its unused pigment multipliers.
   this.add(this.dynamic,key,x,y,z,1,1,1,[1+gaze,1-closure,1],material,0,yaw,reaction,200+slot);
   this.add(this.dynamic,'smoke',n.x,(n.groundY||0)+.003,n.z,.68,.46,1,[.004,.006,.008],37,
            .48*Math.exp(-Math.max(0,n.y||0)*2),n.yaw,0,0,-Math.PI/2);
   this.castStats.actors++;this.castStats.lod[lod]++;this.castStats.triangles+=this.meshes[key].count/3;
  }
 }
 D.Renderer=MarketPedRenderer;
})(DC);
