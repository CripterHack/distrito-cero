/* Visual upgrade layer. Does not own physics, inputs, mission or save state. */
'use strict';
(function(D){
 const Base=D.Renderer;
 // The HM08 lid opening is wider at the temporal corner and slightly below
 // the old globe centre. Fit the ocular surfaces in metres before building LODs.
 function fitEyes(data,part){
  const iris=part==='iris',globe=part==='eye';
  for(let i=0;i<data.length;i+=16){
   const side=Math.sign(data[i]),z=data[i+2],pupil=!iris&&!globe&&z>.10019;
   // The iris pigment already darkens toward its edge. Leave a fine physical
   // limbus outside it instead of a second broad ring of pupil material.
   const limbus=part==='pupil'&&!pupil,scale=limbus ? .95 : 1;
   const x=(data[i]-side*.0307781)*scale,y=(data[i+1]-1.6708135)*scale;
   data[i]=side*.03365+x;data[i+1]=1.66845+y;
   if(globe){data[i+2]=z+.0016;continue;}
   // The iris, pupil and limbus share an aspherical tear surface. Their
   // front faces follow its curvature and retain a small separation in depth.
   const rx=.0126,ry=.0122,capRadius=.0068;
   const sphere=Math.sqrt(Math.max(.01,1-(x/rx)**2-(y/ry)**2));
   const cap=Math.max(0,1-(x*x+y*y)/(capRadius*capRadius)),height=.00135;
   const originalMid=iris?.1000:pupil?.10063:.0995;
   data[i+2]=.0892+rx*sphere+height*cap*cap+(iris?.00013:pupil?.00027:0)+(z-originalMid)*.07;
   const slopeX=x/(rx*sphere)+4*height*x*cap/(capRadius*capRadius);
   const slopeY=rx*y/(ry*ry*sphere)+4*height*y*cap/(capRadius*capRadius);
   const length=Math.hypot(slopeX,slopeY,1);
   data[i+3]=slopeX/length;data[i+4]=slopeY/length;data[i+5]=1/length;
  }
 }
 // Local contacts on the full-resolution HM08 shell, measured before skinning.
 // Match all corner copies on the asset's own 0.1 mm grid, independent of UVs.
 function fitFace(data){
  for(let i=0;i<data.length;i+=16){
   const y=Math.round(data[i+1]*10000);
   if(y!==15806&&y!==15949&&y!==15764&&y!==15017)continue;
   const x=Math.round(data[i]*10000),z=Math.round(data[i+2]*10000);
   if(y===15017&&x===505&&z===-569)data[i]=.0504; // nape under rotation
   if(y===15806&&x===-405&&z===253)data[i]=-.0399; // below the jaw
   if(y===15949&&x===240&&z===1024)data[i+2]=.1025; // lip corner
   if(y===15764&&Math.abs(x)===335&&z===333){
    data[i]=Math.sign(x)*.0331;data[i+2]=.0329; // paired jaw hinge
   }
  }
 }
 function decode(part,portrait=true){
  const raw=atob(part.data),bytes=new Uint8Array(raw.length);for(let i=0;i<raw.length;i++)bytes[i]=raw.charCodeAt(i);
  if(bytes.length!==part.vertices*24)throw new Error('Corrupt hero asset size');
  const view=new DataView(bytes.buffer),out=new Float32Array(part.vertices*16);
  for(let i=0;i<part.vertices;i++){
   const b=i*24,o=i*16;for(let j=0;j<3;j++)out[o+j]=view.getInt16(b+j*2,true)/10000;
   let length=0;for(let j=0;j<3;j++){const v=view.getInt16(b+6+j*2,true)/32767;out[o+3+j]=v;length+=v*v;}
   length=Math.sqrt(length);for(let j=0;j<3;j++)out[o+3+j]/=length;
   for(let j=0;j<2;j++)out[o+6+j]=view.getUint16(b+12+j*2,true)/65535;
   for(let j=0;j<4;j++){out[o+8+j]=view.getUint8(b+16+j);out[o+12+j]=view.getUint8(b+20+j)/255;}
  }
  if(portrait&&(part.name==='eye'||part.name==='iris'||part.name==='pupil'))fitEyes(out,part.name);
  D.SkinRig.validate(out);return out;
 }
 // Interpolate the two measured radial sections with a periodic cubic B-spline.
 // Its analytic gradient supplies the normal of the displaced cloth even where
 // a crease runs diagonally between sparse vertices in the original mesh.
 function clothSpline(t,weight,slope){
  const r=1-t,t2=t*t,r2=r*r;
  weight[0]=r*r2/6;weight[1]=(4-6*t2+3*t*t2)/6;
  weight[2]=(1+3*t+3*t2-3*t*t2)/6;weight[3]=t*t2/6;
  slope[0]=-r2/2;slope[1]=-2*t+1.5*t2;slope[2]=.5+t-1.5*t2;slope[3]=t2/2;
 }
 function clothRelief(data,name){
  const {rows,columns,parts}=D.FittedClothRelief,part=parts[name];
  const fields=part.sides.map(s=>Int8Array.from(atob(s),c=>c.charCodeAt(0)));
  const packed=new Int8Array(data.length/4);
  const u=new Float64Array(4),du=new Float64Array(4),v=new Float64Array(4),dv=new Float64Array(4);
  const vScale=(rows-1)/(part.high-part.low),uScale=columns/(2*Math.PI);
  const byte=value=>Math.round(127*Math.max(-1,Math.min(1,value)));
  const sleeve=name==='jacket';
  for(let i=0;i<data.length;i+=16){
   const x=data[i],y=data[i+1],z=data[i+2],ax=Math.abs(x);
   if(y<=part.low||y>=part.high||(sleeve&&ax<=.166))continue;
   const localX=ax-(part.centreX+part.centreSlope*(y-part.jointY)),radius2=localX*localX+z*z;
   if(radius2<.0001)continue;
   const angle=Math.atan2(z,localX)*uScale+columns,level=(y-part.low)*vScale;
   const col=Math.floor(angle),row=Math.floor(level),field=fields[x<0?0:1];
   clothSpline(angle-col,u,du);clothSpline(level-row,v,dv);
   let k=0,angular=0,vertical=0;
   for(let b=0;b<4;b++){
    const start=Math.max(0,Math.min(row+b-1,rows-1))*columns;
    let band=0,arc=0;
    for(let a=0;a<4;a++){
     const sample=field[start+(col+a-1)%columns];
     band+=sample*u[a];arc+=sample*du[a];
    }
    k+=v[b]*band;angular+=v[b]*arc;vertical+=dv[b]*band;
   }
   // The fitted torso and sleeve touch at the underarm; fade into that seam
   // through 45 mm of the outer panel. Cuffs and central torso stay pinned.
   const t=sleeve?Math.min(1,(ax-.166)/.045):1,mask=t*t*(3-2*t),side=Math.sign(x);
   const scale=.23/127;
   const thetaSlope=angular*uScale*scale*mask/radius2;
   const dx=side*(k*scale*6*t*(1-t)/.045-z*thetaSlope);
   const dy=vertical*vScale*scale*mask+z*part.centreSlope*thetaSlope;
   const dz=localX*thetaSlope;
   const at=i/4;
   packed[at]=byte(k/127*mask);
   // The largest measured slope is 21.63 / m in the sleeve.
   packed[at+1]=byte(dx/24);packed[at+2]=byte(dy/24);packed[at+3]=byte(dz/24);
  }
  return packed;
 }
 class RealismRenderer extends Base{
  constructor(...args){
   super(...args);this.heroParts=[];this.heroPalette=D.SkinRig.rest();this.visuals=D.VisualGeometry.build();
   const map={coupe:'asset_BODY_shell',glassFront:'asset_GLASS_windshield',glassRear:'asset_GLASS_rear',glassLeft:'asset_GLASS_side_L',glassRight:'asset_GLASS_side_R'};
   for(const[name,data]of Object.entries(this.visuals)){
    const key=map[name]||name;if(this.meshes[key])this.deleteMesh(this.meshes[key]);
    const m=this.createMesh(data);m.chunks=[];m.dynamicBuffer=this.gl.createBuffer();this.meshes[key]=m;this.static[key]=[];this.dynamic[key]=[];
   }
   // Missing optional vertex arrays (including authoring VAOs) are neutral.
   this.gl.vertexAttrib4f(11,0,0,0,0);
   for(const source of D.HeroAsset.parts){
    // Keep the original cluster input for distance LODs in CastRenderer.
    const part=D.PlayerHands?.[source.name]||source;
    const data=decode(part),key='hero_'+part.name;
    if(part.name==='face')fitFace(data);
    if(part.name==='pants'){D.GarmentFit.jeans(data,false);D.GarmentFit.knees(data);D.GarmentFit.lining(data);}
    if(part.name==='jacket'||part.name==='pants'||part.name==='metal')D.GarmentFit.hem(data,part.name);
    const m=this.createSkinMesh(data);
    if(part.name==='jacket'||part.name==='pants'){
     const gl=this.gl;
     m.clothRelief=gl.createBuffer();gl.bindVertexArray(m.vao);
     gl.bindBuffer(gl.ARRAY_BUFFER,m.clothRelief);gl.bufferData(gl.ARRAY_BUFFER,clothRelief(data,part.name),gl.STATIC_DRAW);
     gl.enableVertexAttribArray(11);gl.vertexAttribPointer(11,4,gl.BYTE,true,0,0);
    }
    this.meshes[key]=m;this.static[key]=[];this.dynamic[key]=[];this.heroParts.push({...part,data:undefined,key});
   }
   this.humanTextures={};this.humanTextureStatus={loaded:0,failed:0,bytes:0};
   this.handDetailReady=this.loadHandDetail();
   this.humanReady=Promise.all([this.loadHumanTextures(),this.handDetailReady]).then(([maps])=>maps);
   this.visualStats={heroTriangles:this.heroParts.reduce((s,p)=>s+p.vertices/3,0),heroParts:this.heroParts.length,bones:D.SkinRig.bones.length,nativeRecipe:true};
  }
  loadHandDetail(){
   const source=D.HandDetail,g=this.gl;
   if(!source||!D.PlayerHands?.skin)return Promise.resolve(false);
   return new Promise(resolve=>{
    const image=new Image();
    image.onerror=()=>resolve(false);
    image.onload=()=>{
     if(this.disposed||this.resources.disposed||g.isContextLost()||
        image.width!==source.width||image.height!==source.height){resolve(false);return;}
     const active=g.getParameter(g.ACTIVE_TEXTURE),flip=g.getParameter(g.UNPACK_FLIP_Y_WEBGL);
     g.activeTexture(g.TEXTURE9);
     const previous=g.getParameter(g.TEXTURE_BINDING_2D),texture=g.createTexture();
     try{
      if(!texture){resolve(false);return;}
      g.bindTexture(g.TEXTURE_2D,texture);g.pixelStorei(g.UNPACK_FLIP_Y_WEBGL,true);
      g.texImage2D(g.TEXTURE_2D,0,g.R8,g.RED,g.UNSIGNED_BYTE,image);
      g.texParameteri(g.TEXTURE_2D,g.TEXTURE_WRAP_S,g.CLAMP_TO_EDGE);
      g.texParameteri(g.TEXTURE_2D,g.TEXTURE_WRAP_T,g.CLAMP_TO_EDGE);
      g.texParameteri(g.TEXTURE_2D,g.TEXTURE_MIN_FILTER,g.LINEAR_MIPMAP_LINEAR);
      g.generateMipmap(g.TEXTURE_2D);
      this.handDetailTexture=texture;resolve(true);
     }catch{
      g.deleteTexture(texture);resolve(false);
     }finally{
      g.bindTexture(g.TEXTURE_2D,previous);g.pixelStorei(g.UNPACK_FLIP_Y_WEBGL,flip);g.activeTexture(active);
     }
    };
    image.src=source.uri;
   });
  }
  loadHumanTextures(){
   const g=this.gl;
   return Promise.all(['albedo','normal','roughness'].map((key,i)=>new Promise(resolve=>{
    const source=D.HumanMaterials[key],texture=g.createTexture();this.humanTextures[key]=texture;
    const fallback=key==='normal'?[128,128,255,255]:key==='roughness'?[170,170,170,255]:[184,139,114,255];
    const active=g.getParameter(g.ACTIVE_TEXTURE);g.activeTexture(g.TEXTURE4+i);g.bindTexture(g.TEXTURE_2D,texture);
    g.texImage2D(g.TEXTURE_2D,0,g.RGBA,1,1,0,g.RGBA,g.UNSIGNED_BYTE,new Uint8Array(fallback));
    g.texParameteri(g.TEXTURE_2D,g.TEXTURE_MIN_FILTER,g.LINEAR);g.texParameteri(g.TEXTURE_2D,g.TEXTURE_MAG_FILTER,g.LINEAR);
    g.texParameteri(g.TEXTURE_2D,g.TEXTURE_WRAP_S,g.REPEAT);g.texParameteri(g.TEXTURE_2D,g.TEXTURE_WRAP_T,g.CLAMP_TO_EDGE);g.activeTexture(active);
    const image=new Image();image.onload=()=>{
     if(this.disposed||this.resources.disposed||g.isContextLost()){resolve(false);return;}
     const previous=g.getParameter(g.ACTIVE_TEXTURE),flip=g.getParameter(g.UNPACK_FLIP_Y_WEBGL);g.activeTexture(g.TEXTURE4+i);g.bindTexture(g.TEXTURE_2D,texture);g.pixelStorei(g.UNPACK_FLIP_Y_WEBGL,true);
     g.texImage2D(g.TEXTURE_2D,0,g.RGBA,g.RGBA,g.UNSIGNED_BYTE,image);g.generateMipmap(g.TEXTURE_2D);g.texParameteri(g.TEXTURE_2D,g.TEXTURE_MIN_FILTER,g.LINEAR_MIPMAP_LINEAR);
     g.pixelStorei(g.UNPACK_FLIP_Y_WEBGL,flip);g.activeTexture(previous);this.humanTextureStatus.loaded++;this.humanTextureStatus.bytes+=image.width*image.height*4*4/3;resolve(true);
    };
    image.onerror=()=>{if(this.disposed||this.resources.disposed||g.isContextLost()){resolve(false);return;}this.humanTextureStatus.failed++;console.warn('Embedded human map could not be decoded:',key);resolve(false);};image.src=source.uri;
   })));
  }
  sceneUniforms(...args){
   super.sceneUniforms(...args);const g=this.gl,p=args[4]||this.sceneProgram;
   for(const [key,name,unit]of [['albedo','uSkinAlbedo',4],['normal','uSkinNormal',5],['roughness','uSkinRoughness',6]]){
    g.activeTexture(g.TEXTURE0+unit);g.bindTexture(g.TEXTURE_2D,this.humanTextures[key]);g.uniform1i(this.uniform(p,name),unit);
   }
  }
  deleteMesh(m){const g=this.gl;g.deleteVertexArray(m.vao);g.deleteBuffer(m.vbo);if(m.groomMorph)g.deleteBuffer(m.groomMorph);if(m.clothRelief)g.deleteBuffer(m.clothRelief);if(m.dynamicBuffer)g.deleteBuffer(m.dynamicBuffer);for(const c of m.chunks||[])g.deleteBuffer(c.buffer);}
  createSkinMesh(data){
   const g=this.gl,vao=g.createVertexArray(),vbo=g.createBuffer();g.bindVertexArray(vao);g.bindBuffer(g.ARRAY_BUFFER,vbo);g.bufferData(g.ARRAY_BUFFER,data,g.STATIC_DRAW);
   for(const [loc,size,offset] of [[0,3,0],[1,3,12],[2,2,24],[7,4,32],[8,4,48]]){g.enableVertexAttribArray(loc);g.vertexAttribPointer(loc,size,g.FLOAT,false,64,offset);g.vertexAttribDivisor(loc,0);}
   return{vao,vbo,count:data.length/16,skinned:true,palette:this.heroPalette,chunks:[],dynamicBuffer:g.createBuffer(),dynamicCount:0};
  }
  renderPerson(n,isPlayer=false){
   if(!isPlayer||!this.heroParts?.length||this.heroFallback)return super.renderPerson(n,isPlayer);
   const q=D.SkinRig.pose(n,this.currentTime||0);this.heroPalette.set(q.matrices);
   this.add(this.dynamic,'smoke',n.x,-.010,n.z,.75,.53,1,[.004,.006,.008],37,.50*Math.exp(-Math.max(0,n.y||0)*2),n.yaw,0,0,-Math.PI/2);
   for(const part of this.heroParts)this.add(this.dynamic,part.key,n.x,q.rootY,n.z,q.scale,q.scale,q.scale,part.color,part.material,0,n.yaw,0,0);
  }
  renderTreeDetail(p,put){
   const low=D.distance(p,this.currentSim.player)>(this.quality==='eco'?40:78);
   put(low?'treeWoodLow':'treeWood',0,0,0,1,1,1,[.16,.115,.072],35);
   // Canopy remains below original contact envelope. Wind does not alter gameplay collision.
   put(low?'treeLeavesLow':'treeLeaves',0,0,0,.91,.93,.91,[.070,.155,.071],36);
  }
 }
 D.Realism={decode,fitFace};D.Renderer=RealismRenderer;
})(DC);
