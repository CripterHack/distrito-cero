/* Authoring only. Read one rendered player, then evaluate the production vertex
   shader over its real VBOs in the rig's bind pose. Runs in a private page. */
async ({preset, outfit, appearance})=>{
 const D=window.DC, app=DC_APP, r=app.renderer, g=r.gl;
 app.stopFrame?.();qaStopFrames();window.requestAnimationFrame=()=>0;
 await r.humanReady;
 if(!await r.playerOutfitReady||!r.playerOutfitLoaded)throw Error('Urban garment maps did not load');
 const record=D.Appearance.presets.find(p=>p.id===preset);
 if(!record)throw Error('Unknown creator preset');
 const sim=new D.Simulation(new D.World(1337)),look={...(appearance||record.look),outfit};
 sim.setIdentity(record.name,look);sim.free=true;sim.time=1;
 sim.peds.forEach(n=>n.hidden=true);r.world=sim.world;r.previewStudio=true;
 Object.assign(sim.player,{x:0,z:0,y:0,yaw:0,car:null,walk:0,moveSpeed:0});
 Object.assign(r.camera,{eye:[0,1.45,2.8],target:[0,1.,0],initialized:true});
 r.frame=0;r.render(sim);g.finish();
 const candidates=[...r.lodParts[0],...r.playerOutfitParts,...r.getHairParts(look.hairStyle,0)];
 const drawn=candidates.flatMap(part=>{
  const data=r.dynamic[part.key],row=Array.from(data);
  if(!row.length)return [];
  if(row.length!==16||row[15]!==200||row[7]!==part.material)throw Error('Ambiguous player draw '+part.name);
  return [{key:part.key,name:part.name,material:part.material,color:row.slice(8,11),vertices:part.vertices}];
 });
 if(drawn.filter(p=>p.material>=54&&p.material<=57).length!==(outfit===0?4:0))
  throw Error('Captured garment selection disagrees with profile');
 if(look.neckLength!==0)throw Error('Profile needs a rig with the matching fitted neck');
 const source=g.getAttachedShaders(r.sceneProgram).find(s=>g.getShaderParameter(s,g.SHADER_TYPE)===g.VERTEX_SHADER);
 const program=g.createProgram();
 for(const [type,src] of [[g.VERTEX_SHADER,g.getShaderSource(source)],
     [g.FRAGMENT_SHADER,'#version 300 es\nprecision highp float;out vec4 color;void main(){color=vec4(1.);}']]){
  const shader=g.createShader(type);g.shaderSource(shader,src);g.compileShader(shader);
  if(!g.getShaderParameter(shader,g.COMPILE_STATUS))throw Error(g.getShaderInfoLog(shader));g.attachShader(program,shader);
 }
 g.transformFeedbackVaryings(program,['vWorld','vNormal'],g.INTERLEAVED_ATTRIBS);g.linkProgram(program);
 if(!g.getProgramParameter(program,g.LINK_STATUS))throw Error(g.getProgramInfoLog(program));
 g.useProgram(program);
 const setTex=(name,slot,width,data)=>{
  const tex=g.createTexture();g.activeTexture(g.TEXTURE0+slot);g.bindTexture(g.TEXTURE_2D,tex);
  g.texParameteri(g.TEXTURE_2D,g.TEXTURE_MIN_FILTER,g.NEAREST);g.texParameteri(g.TEXTURE_2D,g.TEXTURE_MAG_FILTER,g.NEAREST);
  g.texImage2D(g.TEXTURE_2D,0,g.RGBA32F,width,1,0,g.RGBA,g.FLOAT,data);
  g.uniform1i(g.getUniformLocation(program,name),slot);
 };
 const dual=new Float32Array(D.SkinRig.bones.length*8);
 D.DualQuaternion.pack(D.SkinRig.rest(),dual,0);setTex('uCrowdDuals',8,dual.length/4,dual);
 setTex('uCharacterLooks',9,2,r.appearancePixels.slice(0,8));
 const uniform=name=>g.getUniformLocation(program,name);
 g.uniform1i(uniform('uCrowdBones'),3);g.uniform1i(uniform('uSkinned'),2);
 for(const name of ['uVP','uLightVP','uReflectVP'])g.uniformMatrix4fv(uniform(name),false,D.M4.identity());
 // Editable profiles use the native pupil at intermediate daylight (4.4 mm diameter).
 g.uniform1f(uniform('uDaylight'),.5);g.uniform1f(uniform('uTime'),1);g.uniform3f(uniform('uChunkOffset'),0,0,0);
 const feedback=g.createTransformFeedback(),out=g.createBuffer(),vao=g.createVertexArray();
 g.bindVertexArray(vao);g.bindTransformFeedback(g.TRANSFORM_FEEDBACK,feedback);
 g.vertexAttrib4f(3,0,0,0,0);g.vertexAttrib4f(6,0,0,0,200);
 // For pigment and roughness, run the game's material evaluation in UV space,
 // stopping immediately before the lighting integral. No studio lights are baked.
 const active=g.getAttachedShaders(r.sceneProgram);
 const fragment=g.getShaderSource(active.find(s=>g.getShaderParameter(s,g.SHADER_TYPE)===g.FRAGMENT_SHADER));
 const beforeLight='float nv=max(dot(n,view),.025);vec3 sky=';
 const position='gl_Position=uVP*vec4(vWorld,1.);';
 const vertexSource=g.getShaderSource(source);
 if(!fragment.includes(beforeLight)||!vertexSource.includes(position))throw Error('Material bake hooks changed');
 const bake=g.createProgram();
 // In UV rasterization, screen X and Y are chart U and V. The exported glTF
 // reverses V; reconstruct its orthonormal tangent basis before encoding normals.
 const normalOutput=`if(uBakeNormal==1){
   vec3 normal=normalize(vNormal),du=dFdx(vWorld),dv=-dFdy(vWorld);
   vec3 t=du-normal*dot(normal,du),local=vec3(0.,0.,1.);
   if(dot(t,t)>1e-20){t=normalize(t);vec3 b=cross(normal,t);b*=sign(dot(b,dv));
     local=normalize(vec3(dot(n,t),dot(n,b),dot(n,normal)));}
   frag=vec4(local*.5+.5,1.);return;
 }`;
 // glTF base-color textures bound every channel to one. Preserve chromaticity when a
 // native skin tint exceeds that range; a uniform shoulder leaves the darker pigment intact.
 const faceOutput=`float peak=max(base.r,max(base.g,base.b));
   if(uFaceGamut==1){frag=vec4(0.,0.,0.,peak>1.?1.:0.);return;}
   if(uFaceGamut==2 && peak>.90){
     float above=peak-.90;
     base*=(.90+.10*above/(.10+above))/peak;
   }`;
 // The new surface defines a continuous alpha. Read it independently from roughness
 // and keep shading the underlying pigment up to and across transparent edges.
 const spatialGroom=fragment.includes('groomCoverage(detailMaterial(46),vUV,vSurface,vLook.z)');
 const groomArgs=spatialGroom?'detailMaterial(46),vUV,vSurface,vLook.z':'detailMaterial(46),vUV';
 const groomCut='if(groomCoverage('+groomArgs+')<.5)discard;';
 const directionalGroom=fragment.includes(groomCut);
 if(fragment.includes('float groomCoverage(')&&!directionalGroom)throw Error('Hair coverage bake hook changed');
 const groomRead='if(uBakeCoverage==1){frag=vec4(vec3(groomCoverage('+groomArgs+')),1.);return;}';
 const bakeFragment=fragment.replace(groomCut,groomRead).replace('void main(){',
   'uniform int uBakeNormal;uniform int uFaceGamut;uniform int uBakeCoverage;void main(){');
 const output=normalOutput+faceOutput+'vec3 srgb=mix(base*12.92,1.055*pow(max(base,vec3(0.)),vec3(1./2.4))-.055,greaterThan(base,vec3(.0031308)));frag=vec4(srgb,max(rough,.01));return;';
 const uvVertex=vertexSource.replace('void main(){','layout(location=9) in vec2 aChart;uniform int uBakeMode;uniform vec4 uDisc;void main(){')
  .replace(position,`if(uBakeMode==1){vUV=vec2(float((gl_VertexID<<1)&2),float(gl_VertexID&2));}
   if(uBakeMode==2)vUV=(vec2(abs(vSurface.x),vSurface.y)-uDisc.xy)*uDisc.zw;
   gl_Position=vec4((uBakeMode==3?aChart:vUV)*2.-1.,0.,1.);`);
 for(const [type,src] of [[g.VERTEX_SHADER,uvVertex],[g.FRAGMENT_SHADER,bakeFragment.replace(beforeLight,output+beforeLight)]]){
  const shader=g.createShader(type);g.shaderSource(shader,src);g.compileShader(shader);
  if(!g.getShaderParameter(shader,g.COMPILE_STATUS))throw Error(g.getShaderInfoLog(shader));g.attachShader(bake,shader);
 }
 g.linkProgram(bake);if(!g.getProgramParameter(bake,g.LINK_STATUS))throw Error(g.getProgramInfoLog(bake));
 const irisBounds={};
 function discUV(raw){
  const lo=[Infinity,Infinity],hi=[-Infinity,-Infinity];
  for(let i=0;i<raw.length;i+=16){
   const x=Math.abs(raw[i]),y=raw[i+1];
   lo[0]=Math.min(lo[0],x);lo[1]=Math.min(lo[1],y);hi[0]=Math.max(hi[0],x);hi[1]=Math.max(hi[1],y);
  }
  const span=Math.max(hi[0]-lo[0],hi[1]-lo[1])*1.05;
  return [(lo[0]+hi[0]-span)*.5,(lo[1]+hi[1]-span)*.5,1/span,1/span];
 }
 const framebuffer=g.createFramebuffer(),target=g.createTexture();
 const fittedCharts=new Map();
 // The private VAO must carry the same rest-space deformation as the street
 // draw, both during transform feedback and when baking tangent-space normals.
 function bindShapeAttributes(mesh){
  for(const [location,buffer] of [[10,mesh.groomMorph],[11,mesh.clothRelief]]){
   if(buffer){
    g.bindBuffer(g.ARRAY_BUFFER,buffer);g.enableVertexAttribArray(location);
    g.vertexAttribPointer(location,4,g.BYTE,true,0,0);
   }else{
    g.disableVertexAttribArray(location);g.vertexAttrib4f(location,0,0,0,0);
   }
  }
 }
 window.readProfileBrow=()=>{
  if(!D.HairGeometry.browMap)return null;
  const {width,height,pixels}=D.HairGeometry.browMap();
  let packed='';
  for(let i=0;i<pixels.length;i+=8192)packed+=String.fromCharCode(...pixels.subarray(i,i+8192));
  return {width,height,rg:btoa(packed)};
 };
 window.readProfileHand=()=>{
  if(!D.HandDetail)return null; // Earlier profiles use an untextured skin material.
  if(!r.handDetailTexture||r.meshes.hero_skin.count!==D.PlayerHands?.skin?.vertices)
   throw Error('Missing native hand texture or geometry');
  const {width,height}=D.HandDetail,pixels=new Uint8Array(width*height*4);
  const previous=g.getParameter(g.READ_FRAMEBUFFER_BINDING),fb=g.createFramebuffer();
  try{
   g.bindFramebuffer(g.READ_FRAMEBUFFER,fb);
   g.framebufferTexture2D(g.READ_FRAMEBUFFER,g.COLOR_ATTACHMENT0,g.TEXTURE_2D,r.handDetailTexture,0);
   if(g.checkFramebufferStatus(g.READ_FRAMEBUFFER)!==g.FRAMEBUFFER_COMPLETE)
    throw Error('Incomplete hand pigment buffer');
   g.readPixels(0,0,width,height,g.RGBA,g.UNSIGNED_BYTE,pixels);
   if(g.isContextLost()||g.getError()!==g.NO_ERROR)throw Error('Hand pigment capture failed');
  }finally{
   g.bindFramebuffer(g.READ_FRAMEBUFFER,previous);g.deleteFramebuffer(fb);
  }
  let packed='';
  for(let i=0;i<pixels.length;i+=4)packed+=String.fromCharCode(pixels[i]);
  return btoa(packed);
 };
 window.setFittedChart=(key,encoded)=>{
  const raw=Uint8Array.from(atob(encoded),c=>c.charCodeAt(0)),uv=new Uint16Array(raw.buffer);
  const chart=g.createBuffer();g.bindBuffer(g.ARRAY_BUFFER,chart);g.bufferData(g.ARRAY_BUFFER,uv,g.STATIC_DRAW);
  fittedCharts.set(key,{uv,chart});
 };
 window.readProfileColor=(key,normal=false)=>{
  const part=drawn.find(p=>p.key===key),mesh=r.meshes[key],mat=part.material;
  const groom=mat===46||mat===47;
  // Every lock uses the same UV pigment and edge mask; one UV triangle avoids overdraw from stacked cards.
  // The temple taper and the original hairline mask both depend on the actual scalp surface.
  const compactGroom=mat===46||(mat===47&&!directionalGroom);
  const size=mat===41?256:compactGroom?512:1024;
  const square=mat>=54||mat===46||(mat===47&&directionalGroom&&!spatialGroom);
  g.useProgram(bake);g.bindVertexArray(vao);
  const u=name=>g.getUniformLocation(bake,name);
  const bind=(name,slot,tex)=>{g.activeTexture(g.TEXTURE0+slot);g.bindTexture(g.TEXTURE_2D,tex);g.uniform1i(u(name),slot);};
  bind('uSkinAlbedo',4,r.humanTextures.albedo);bind('uSkinNormal',5,r.humanTextures.normal);
  bind('uSkinRoughness',6,r.humanTextures.roughness);
  for(const [i,name] of ['uPlayerCoatColor','uPlayerCoatNormal','uPlayerCoatOrm'].entries())
   bind(name,12+i,r.playerOutfitTextures[i]);
  const fitted=fittedCharts.get(key);
  g.uniform1i(u('uBakeMode'),fitted?3:square?1:mat===41?2:0);
  g.uniform1i(u('uBakeNormal'),normal?1:0);g.uniform1i(u('uBakeCoverage'),0);
  g.uniform1i(u('uSkinned'),fitted||groom?2:0);g.uniform1i(u('uCrowdDuals'),8);g.uniform1i(u('uCharacterLooks'),9);
  if(fitted){g.bindBuffer(g.ARRAY_BUFFER,fitted.chart);g.enableVertexAttribArray(9);g.vertexAttribPointer(9,2,g.UNSIGNED_SHORT,true,0,0);}
  else g.disableVertexAttribArray(9);
  if(mat===41)g.uniform4fv(u('uDisc'),irisBounds[key]);
  g.uniform3f(u('uEye'),0,1.65,.65);g.uniform1f(u('uTime'),1);
  bindShapeAttributes(mesh);
  g.vertexAttrib4f(4,1,1,1,mat);g.vertexAttrib4f(5,...part.color,0);
  g.bindBuffer(g.ARRAY_BUFFER,mesh.vbo);
  for(const [loc,size,offset] of [[0,3,0],[1,3,12],[2,2,24],[7,4,32],[8,4,48]])
   g.vertexAttribPointer(loc,size,g.FLOAT,false,64,offset);
  g.bindFramebuffer(g.FRAMEBUFFER,framebuffer);g.activeTexture(g.TEXTURE1);g.bindTexture(g.TEXTURE_2D,target);
  g.texImage2D(g.TEXTURE_2D,0,g.RGBA8,size,size,0,g.RGBA,g.UNSIGNED_BYTE,null);
  g.texParameteri(g.TEXTURE_2D,g.TEXTURE_MIN_FILTER,g.NEAREST);g.texParameteri(g.TEXTURE_2D,g.TEXTURE_MAG_FILTER,g.NEAREST);
  g.framebufferTexture2D(g.FRAMEBUFFER,g.COLOR_ATTACHMENT0,g.TEXTURE_2D,target,0);
  if(g.checkFramebufferStatus(g.FRAMEBUFFER)!==g.FRAMEBUFFER_COMPLETE)throw Error('Incomplete UV bake target');
  g.disable(g.CULL_FACE);g.disable(g.DEPTH_TEST);g.disable(g.BLEND);g.disable(g.SCISSOR_TEST);
  g.colorMask(true,true,true,true);g.viewport(0,0,size,size);g.clearColor(0,0,0,0);g.clear(g.COLOR_BUFFER_BIT);
  const data=new Uint8Array(size*size*4);
  let faceGamut=0;
  if(mat===40){
   // Probe the actual fragment pigment before RGBA8 quantization, including profile tint and perfusion.
   g.uniform1i(u('uFaceGamut'),1);g.drawArrays(g.TRIANGLES,0,mesh.count);
   g.readPixels(0,0,size,size,g.RGBA,g.UNSIGNED_BYTE,data);
   for(let i=3;i<data.length;i+=4)if(data[i]){faceGamut=2;break;}
   g.clear(g.COLOR_BUFFER_BIT);
  }
  g.uniform1i(u('uFaceGamut'),faceGamut);
  g.drawArrays(g.TRIANGLES,0,square?3:mesh.count);
  g.readPixels(0,0,size,size,g.RGBA,g.UNSIGNED_BYTE,data);
  const encode=values=>{
   let bytes='';for(let i=0;i<values.length;i+=8192)bytes+=String.fromCharCode(...values.subarray(i,i+8192));
   return btoa(bytes);
  };
  const result={size,rgba:encode(data)};
  if(groom&&directionalGroom){
   g.uniform1i(u('uBakeCoverage'),1);g.clear(g.COLOR_BUFFER_BIT);
   g.drawArrays(g.TRIANGLES,0,square?3:mesh.count);
   g.readPixels(0,0,size,size,g.RGBA,g.UNSIGNED_BYTE,data);
   const coverage=new Uint8Array(size*size);
   for(let i=0;i<coverage.length;i++)coverage[i]=data[4*i];
   result.coverage=encode(coverage);
  }
  if(g.getError()!==g.NO_ERROR)throw Error('UV material bake failed '+key);
  g.bindFramebuffer(g.FRAMEBUFFER,null);g.useProgram(program);
  return result;
 };
 window.readProfilePart=key=>{
  const part=drawn.find(p=>p.key===key),mesh=r.meshes[key];
  const raw=new Float32Array(mesh.count*16),fitted=new Float32Array(mesh.count*6);
  bindShapeAttributes(mesh);
  g.bindBuffer(g.ARRAY_BUFFER,mesh.vbo);g.getBufferSubData(g.ARRAY_BUFFER,0,raw);
  for(const [loc,size,start] of [[0,3,0],[1,3,12],[2,2,24],[7,4,32],[8,4,48]]){
   g.enableVertexAttribArray(loc);g.vertexAttribPointer(loc,size,g.FLOAT,false,64,start);
  }
  g.vertexAttrib4f(4,1,1,1,part.material);g.vertexAttrib4f(5,...part.color,0);
  g.bindBuffer(g.TRANSFORM_FEEDBACK_BUFFER,out);g.bufferData(g.TRANSFORM_FEEDBACK_BUFFER,fitted.byteLength,g.DYNAMIC_READ);
  g.bindBufferBase(g.TRANSFORM_FEEDBACK_BUFFER,0,out);g.enable(g.RASTERIZER_DISCARD);
  g.beginTransformFeedback(g.POINTS);g.drawArrays(g.POINTS,0,mesh.count);g.endTransformFeedback();g.disable(g.RASTERIZER_DISCARD);
  g.getBufferSubData(g.TRANSFORM_FEEDBACK_BUFFER,0,fitted);
  if(g.isContextLost()||g.getError()!==g.NO_ERROR)throw Error('GPU capture failed for '+key);
  const fittedChart=fittedCharts.get(key);
  if(fittedChart){
   for(let i=0;i<mesh.count;i++){raw[i*16+6]=fittedChart.uv[i*2]/65535;raw[i*16+7]=fittedChart.uv[i*2+1]/65535;}
  }
  if(part.material===41){
   const d=irisBounds[key]=discUV(raw);
   for(let i=0;i<raw.length;i+=16){raw[i+6]=(Math.abs(raw[i])-d[0])*d[2];raw[i+7]=(raw[i+1]-d[1])*d[3];}
  }
  for(let i=0;i<mesh.count;i++)for(let j=0;j<6;j++)raw[i*16+j]=fitted[i*6+j];
  const bytes=new Uint8Array(raw.buffer);let text='';
  for(let i=0;i<bytes.length;i+=8192)text+=String.fromCharCode(...bytes.subarray(i,i+8192));
  return btoa(text);
 };
 const relief=D.FittedClothRelief;
 let fittedRelief;
 if(outfit===1&&relief){
  for(const part of drawn.filter(p=>p.material===31||p.material===32))
   if(!r.meshes[part.key].clothRelief)throw Error('Missing fitted relief stream '+part.name);
  const {source,sourceSha256,outfitSha256}=relief;
  fittedRelief={source,sourceSha256,outfitSha256};
 }
 return {preset,look,...(directionalGroom?{directionalGroom:true}:{}),...(fittedRelief?{fittedRelief}:{}),
  name:record.name,outfit:D.Appearance.outfits[outfit],drawn,version:D.BuildInfo.version};
}
