/* Render-only projection of reactive state. Meshes are authored locally / in Higgsfield. */
'use strict';
(function(D){
 const Base=D.Renderer;
 // All fixed details share the shell's metric origin, including its impact
 // deformation. Batch by finish so each group costs one draw for all cars.
 function sedanSurfaces(){
  const out={};
  const group=name=>out['sedan'+name]=[];
  const paint=group('Frame'),rubber=group('Seals'),alloy=group('Trim'),black=group('Mask');
  const projector=group('Projector'),white=group('Running'),tail=group('Tail'),stop=group('Stop'),reverse=group('Reverse');
  const sub=(a,b)=>a.map((x,i)=>x-b[i]);
  function tri(dst,a,b,c){
   const n=D.normalize(D.cross(sub(b,a),sub(c,a)));
   for(const p of [a,b,c])dst.push(...p,...n,p[0],p[1]);
  }
  // Rings wind counter-clockwise when viewed from the end of the extrusion.
  function prism(dst,back,face){
   for(let i=0;i<face.length;i++){
    const j=(i+1)%face.length;
    tri(dst,back[i],back[j],face[j]);tri(dst,back[i],face[j],face[i]);
   }
   for(let i=1;i<face.length-1;i++){
    tri(dst,face[0],face[i],face[i+1]);tri(dst,back[0],back[i+1],back[i]);
   }
  }
  function rail(dst,a,b,r,segments=6){
   const axis=D.normalize(sub(b,a));
   const u=D.normalize(D.cross(axis,Math.abs(axis[1])>.9?[0,0,1]:[0,1,0])),v=D.cross(axis,u);
   const ring=p=>Array.from({length:segments},(_,j)=>{
    const t=Math.PI*(2*j+1)/segments;
    return p.map((x,k)=>x+r*(u[k]*Math.cos(t)+v[k]*Math.sin(t)));
   });
   prism(dst,ring(a),ring(b));
  }
  // Octagonal reflector pockets with a swept-back outer edge.
  function lamp(dst,x,y,z,w,h,depth,sweep=0){
   const side=Math.sign(z),cut=Math.min(w,h)*.22;
   const points=[[-w/2+cut,-h/2],[w/2-cut,-h/2],[w/2,-h/2+cut],[w/2,h/2-cut],
    [w/2-cut,h/2],[-w/2+cut,h/2],[-w/2,h/2-cut],[-w/2,-h/2+cut]];
   const ring=d=>points.map(([dx,dy])=>[x+dx,y+dy*side,z-side*(sweep*dx*Math.sign(x)+d)]);
   prism(dst,ring(depth),ring(0));
  }
  const apertures=[];
  for(const s of [-1,1]){
   // Bridge the front and side panes from VisualGeometry at their seam.
   const A=[s*.818,.986,.931],B=[s*.663,1.505,.387],C=[s*.665,1.505,-.841],rear=[s*.818,.98,-1.387];
   rail(paint,A,B,.058,8);rail(paint,rear,C,.079,8);rail(paint,C,B,.038,8);
   const sealStart=rubber.length,trimStart=alloy.length;
   rail(rubber,[s*.837,.973,-.415],[s*.676,1.51,-.40],.044);
   rail(rubber,[s*.836,.981,-1.39],[s*.836,.981,.865],.036);
   rail(alloy,[s*.855,1.002,-1.36],[s*.855,1.002,.845],.012);
   apertures.push({s,sealStart,sealEnd:rubber.length,trimStart,trimEnd:alloy.length});
   rail(rubber,[s*.692,1.49,-.835],[s*.692,1.49,.328],.014);
   // A dark return gives the tire opening depth against the painted fender.
   for(const z of [-1.39,1.36]){
    const edge=a=>[s*(.956-.063*Math.max(0,Math.sin(a)*Math.sign(z))),.36+.427*Math.cos(a),z+.427*Math.sin(a)];
    for(let i=-7;i<7;i++)rail(rubber,edge(i*.21),edge((i+1)*.21),.022,4);
   }
   rail(alloy,[s*.969,.37,-.91],[s*.969,.37,.86],.012);
   // Twin projector cups, a light guide across their brow and an outer return.
   lamp(black,s*.616,.763,2.167,.446,.160,.132,.31);
   lamp(white,s*.614,.815,2.171,.39,.021,.008,.31);
   lamp(white,s*.805,.768,2.112,.022,.105,.008,.31);
   for(const x of [.49,.66]){
    const z=2.167-.31*(x-.616);
    rail(alloy,[s*x,.748,z-.036],[s*x,.748,z+.021],.054,14);
    rail(black,[s*x,.748,z+.02],[s*x,.748,z+.024],.046,14);
    rail(projector,[s*x,.748,z+.023],[s*x,.748,z+.03],.035,14);
   }
   lamp(black,s*.593,.451,2.245,.285,.105,.124,.07);
   lamp(white,s*.598,.452,2.249,.192,.016,.011,.07);
   // Red running light and a separate stop circuit. The reverse lens is
   // intentionally neutral when the car is not travelling backwards.
   lamp(black,s*.593,.732,-2.214,.467,.168,.176,.32);
   lamp(tail,s*.595,.789,-2.220,.398,.028,.012,.32);
   lamp(tail,s*.786,.737,-2.158,.023,.12,.014,.32);
   lamp(stop,s*.635,.726,-2.220,.244,.054,.015,.32);
   lamp(reverse,s*.443,.715,-2.268,.085,.046,.016,.32);
   rail(alloy,[s*.56,.375,-2.026],[s*.56,.375,-2.215],.054,12);
   rail(black,[s*.56,.375,-2.214],[s*.56,.375,-2.217],.045,12);
  }
  rail(rubber,[-.8,.992,.98],[.8,.992,.98],.031);
  rail(rubber,[-.816,.986,-1.425],[.816,.986,-1.425],.043);
  for(const z of [.4,-.861]){
   const rim=x=>[x,1.513+.027*(1-(x/.675)**2),z];
   for(let i=-3;i<3;i++)rail(paint,rim(i*.22),rim((i+1)*.22),.041);
  }
  lamp(black,0,.715,2.238,.767,.197,.150);
  for(let k=-2;k<=2;k++)lamp(alloy,0,.715+k*.032,2.244,.692-.022*Math.abs(k),.009,.01);
  lamp(black,0,.433,2.245,.855,.088,.094);
  lamp(black,0,.713,-2.195,.778,.187,.118);
  lamp(alloy,0,.786,-2.202,.708,.014,.011);
  lamp(alloy,0,.681,-2.204,.404,.109,.017);
  lamp(black,0,1.007,-1.435,.362,.057,.062);
  lamp(stop,0,1.012,-1.445,.324,.022,.016);
  // Open cars need a clear entrance. Keep the opposite window surround
  // and rear quarter fixed. Build the moving pieces around the same local
  // origin as vehicleBodyFrame.door().panel, including the tilted glass.
  for(const {s,sealStart,sealEnd,trimStart,trimEnd} of apertures){
   const side=s<0?'Left':'Right',seals=group('SealsOpen'+side),trim=group('TrimOpen'+side);
   seals.push(...rubber.slice(0,sealStart),...rubber.slice(sealEnd));
   trim.push(...alloy.slice(0,trimStart),...alloy.slice(trimEnd));
   rail(seals,[s*.836,.981,-1.39],[s*.836,.981,-.935],.036);
   rail(trim,[s*.855,1.002,-1.36],[s*.855,1.002,-.935],.012);
   const skin=group('DoorSkin'+side),frame=group('DoorRail'+side),pane=group('DoorGlass'+side);
   const profile=[[-.105,-.276],[-.025,-.276],[.012,-.239],[.014,-.15],[.012,.145],
    [-.014,.173],[-.111,.188],[-.126,.141],[-.12,-.22]];
   if(s<0)profile.reverse();
   const section=z=>profile.map(([x,y])=>[s*x,y,z]);
   prism(skin,section(-.849),section(.849));
   const back=[-s*.104,.182,-.841],topBack=[-s*.264,.663,-.746];
   const front=[-s*.104,.182,.835],topFront=[-s*.264,.663,.419];
   const corners=[back,topBack,topFront,front];
   for(let j=0;j<4;j++)rail(frame,corners[j],corners[(j+1)%4],j===3?.031:.022);
   rail(frame,[-s*.104,.182,-.345],[-s*.264,.663,-.33],.033);
   if(s<0)corners.reverse();
   tri(pane,corners[0],corners[1],corners[2]);tri(pane,corners[0],corners[2],corners[3]);
  }
  return out;
 }
 // Wipers sweep in the inclined plane of the actual windshield. Absolute
 // simulation time keeps shadow, reflection and colour passes identical.
 function wipers(r,c,body){
  if(c.damage.front>.88)return;
  const L=r.dynamic,wet=r.rain>.04&&!(c.empUntil>r.currentTime)&&
   (!c.parked||r.currentSim?.actor?.()===c);
  const sweep=.061+(wet?.675*(1-Math.cos(r.currentTime*5.25)):0);
  const dx=-Math.cos(sweep),dv=Math.sin(sweep)/Math.hypot(.50,.56);
  // Each 468 mm rubber blade flexes in three sections. Follow the same
  // bowed surface as VisualGeometry.glassFront, clear of its outer surface.
  function position(pivot,length){
   const x=pivot+length*dx,v=.026+length*dv,u=x/(.795-.15*v);
   const bow=(1-u*u)*Math.sin(Math.PI*v)*.027;
   return body.point(x,1+v*.50+bow*.3,.98-.56*v+bow+.025);
  }
  for(const pivot of [-.032,.604]){
   let a=position(pivot,0);
   for(const length of [.146,.302,.458,.614]){
    const b=position(pivot,length),x=b[0]-a[0],y=b[1]-a[1],z=b[2]-a[2],arm=length===.146;
    r.add(L,'box',a[0]+x*.5,a[1]+y*.5,a[2]+z*.5,arm?.012:.021,arm?.012:.016,
     Math.hypot(x,y,z),[.012,.018,.02],4,0,Math.atan2(x,z),0,0,-Math.atan2(y,Math.hypot(x,z)),0);
    a=b;
   }
  }
 }
 class ReactiveRenderer extends Base{
  constructor(...args){super(...args);this.reducedMotion=matchMedia('(prefers-reduced-motion: reduce)').matches;
   this.assetParts=[];
   // Smoke is a soft, depth-tested billboard pass, never an opaque sphere or a shadow caster.
   const quad=[-.5,-.5,0,0,0,1,0,0,.5,-.5,0,0,0,1,1,0,.5,.5,0,0,0,1,1,1,-.5,-.5,0,0,0,1,0,0,.5,.5,0,0,0,1,1,1,-.5,.5,0,0,0,1,0,1];
   const sm=this.createMesh(quad);sm.chunks=[];sm.dynamicBuffer=this.gl.createBuffer();sm.transparent=true;this.meshes.smoke=sm;this.static.smoke=[];this.dynamic.smoke=[];
   for(const [key,data] of Object.entries(sedanSurfaces())){
    const mesh=this.createMesh(data);mesh.chunks=[];mesh.dynamicBuffer=this.gl.createBuffer();
    if(key.startsWith('sedanDoorGlass'))mesh.transparent=true;
    this.meshes[key]=mesh;this.static[key]=[];this.dynamic[key]=[];
   }
   for(const part of D.VehicleAsset?.parts||[]){const raw=atob(part.data),bytes=new Uint8Array(raw.length);for(let i=0;i<raw.length;i++)bytes[i]=raw.charCodeAt(i);const data=new Float32Array(bytes.buffer),key='asset_'+part.name;
    const mesh=this.createMesh(data);mesh.chunks=[];mesh.dynamicBuffer=this.gl.createBuffer();this.meshes[key]=mesh;this.static[key]=[];this.dynamic[key]=[];this.assetParts.push({...part,key});
   }
  }
  renderCar(c){
   D.ensureVehicle(c);const distance=D.distance(c,this.currentSim?.player||c);
   if(distance>=66||!this.assetParts.length){super.renderCar(c);return;}
   const L=this.dynamic,a=c.yaw,col=c.color,body=D.vehicleBodyFrame(c,this.currentTime);
   const {pitch,roll,point:rotate}=body;
   const put=(mesh,x,y,z,sx,sy,sz,color,mat=0,em=0,yaw=0,spin=0)=>{const q=rotate(x,y,z);this.add(L,mesh,...q,sx,sy,sz,color,mat,c.empUntil>this.currentTime?0:em,a+yaw,0,mat===5||mat===6?104:0,pitch+spin,roll);return q;};
   // Contact is a transparent ground effect, not a caster. Fade the tires
   // independently as the suspension unloads them or the LOD changes.
   const fade=D.clamp((66-distance)/12,0,1);
   const contact=(p,w,h,yaw,alpha,tire=false)=>{
    const floor=this.previewStudio?-.02:D.streetTop?.(this.world,p[0],p[2])??-.027;
    const weight=tire?D.clamp(1-(p[1]-.365-floor-.04)*5,.08,1):1;
    this.add(L,'smoke',p[0],floor+.012,p[2],w,h,1,[.002,.003,.004],37,
     alpha*fade*weight,yaw,0,0,-Math.PI/2);
   };
   contact([c.x,0,c.z],3.42,6.45,a,.78);
   const damage=c.damage,sideNames=['front','rear','left','right'],dominant=sideNames.reduce((best,k)=>damage[k]>damage[best]?k:best,'front'),d=damage[dominant];
   const open=c.boarding?c.doorOpen||0:c.doorUntil>this.currentTime?Math.sin(D.clamp((c.doorUntil-this.currentTime)/.85,0,1)*Math.PI):0;
   for(const part of this.assetParts){
    const glass=part.name.startsWith('GLASS');if(glass&&damage.front>.88&&part.name==='GLASS_windshield')continue;
    if(open>.05&&((part.name==='GLASS_side_L'&&c.doorSide<0)||(part.name==='GLASS_side_R'&&c.doorSide>0)))continue;
    const q=rotate(0,0,0);this.add(L,part.key,...q,1,1,1,glass?[.055,.13,.16]:col,glass?6:5,part.name==='BODY_shell'&&open>.04?-open:0,a,d,100+sideNames.indexOf(dominant),pitch,roll);
   }
   if(this.meshes.roof)put('roof',0,0,0,1,1,1,col,5);else put('body',0,1.53,-.25,1.40,.095,1.27,col,5);
   if(!this.meshes.roof)put('body',0,.95+damage.front*.09,1.44,1.36,.038,.85*(1-damage.front*.3),col.map(x=>x*(1-damage.front*.3)),5,0,0,-damage.front*.18);
   put('body',0,.937,-1.76,1.37,.036,.63*(1-damage.rear*.25),col,5,0,0,damage.rear*.14);
   put('body',0,.48,2.17-damage.front*.4,1.57,.21,.13,[.025,.034,.04],3);
   put('body',0,.48,-2.19+damage.rear*.4,1.6,.17,.12,[.025,.034,.04],3);
   const impact=100+sideNames.indexOf(dominant),origin=rotate(0,0,0);
   const trim=(key,color,mat,em=0)=>this.add(L,key,...origin,1,1,1,color,mat,
    c.empUntil>this.currentTime?0:em,a,d,impact,pitch,roll);
   const front=damage.front<=.75,rear=damage.rear<=.85;
   const aperture=open>.05&&c.doorSide?(c.doorSide<0?'OpenLeft':'OpenRight'):'';
   trim('sedanFrame',col,5);trim('sedanSeals'+aperture,[.018,.022,.026],4);
   trim('sedanTrim'+aperture,[.42,.47,.50],3);trim('sedanMask',[.018,.024,.032],3);
   trim('sedanProjector',front?[.73,.87,1]:[.055,.08,.09],3,front?3.8:0);
   trim('sedanRunning',front?[.68,.86,1]:[.07,.08,.08],3,front?2.1:0);
   trim('sedanTail',[.72,.024,.01],3,rear?1.6:0);
   // Negative throttle also marks the brake flag in drive(). Distinguish
   // braking to a halt from accelerating backwards, without changing input.
   const input=this.currentSim?.lastInput;
   const backing=c.speed<-.2&&input?.throttle<0&&!input.brake&&this.currentSim.actor?.()===c;
   trim('sedanStop',[.58,.013,.008],3,rear&&c.brake&&!backing?6:0);
   trim('sedanReverse',[.44,.49,.51],3,rear&&c.speed<-.2?3.2:0);
   wipers(this,c,body);
   for(const side of [-1,1]){
    const opening=c.doorSide===side?open:0,door=body.door(side,opening);
    const mounted=(key,x,y,z,w,h,len,color,mat)=>{
     const dir=body.direction(x,y,z,door.yaw);
     this.add(L,key,door.panel[0]+dir[0],door.panel[1]+dir[1],door.panel[2]+dir[2],
      w,h,len,color,mat,0,door.yaw,0,mat===5||mat===6?104:0,pitch,roll);
    };
    mounted('body',0,0,0,.035,.30,1.7,col,5);
    put('body',side*.946,.34,-.17,.06,.11,2.07,[.024,.034,.038],3);
    this.add(L,'box',...door.handle,.03,.036,.21,[.33,.40,.42],3,0,door.yaw,0,0,pitch,roll);
    if(opening>.05){
     const name=side<0?'Left':'Right';
     mounted('sedanDoorSkin'+name,0,0,0,1,1,1,col,5);
     mounted('sedanDoorRail'+name,0,0,0,1,1,1,[.018,.022,.026],4);
     mounted('sedanDoorGlass'+name,0,0,0,1,1,1,[.055,.13,.16],6);
    }
    // The stem, shell and dark reflective insert rotate with the opening panel.
    mounted('body',side*.026,.203,.652,.082,.135,.098,[.024,.031,.034],3);
    mounted('body',side*.121,.272,.652,.22,.125,.153,col,5);
    mounted('body',side*.122,.272,.574,.19,.095,.014,[.25,.34,.41],3);
    for(const front of [-1,1]){
     const axle=body.wheel(side,front),spin=axle.spin;
     contact(axle.point(0),.76,1.20,axle.yaw,.78,true);
     const wheelPart=(key,offset,w,h,d,color,mat,rotation)=>{
      this.add(L,key,...axle.point(offset),w,h,d,color,mat,0,axle.yaw,0,mat===4?105:0,axle.pitch+rotation,axle.roll);
     };
     wheelPart(this.meshes.tire?'tire':'wheel',0,.27,.73,.73,[.018,.023,.028],4,spin);
     wheelPart(this.meshes.rim?'rim':'wheel',.132,.025,.528,.528,[.36,.41,.44],3,spin);
     if(this.meshes.wheelAlloy){
      if(distance<(this.quality==='eco'?16:26)){
       wheelPart('wheelBrake',0,1,1,1,[.125,.145,.15],3,spin);
       wheelPart('wheelCaliper',0,1,1,1,[.225,.153,.092],3,-side*1.12);
      }else wheelPart('wheel',.078,.016,.41,.41,[.125,.145,.15],3,spin);
      wheelPart('wheelAlloy',0,1,1,1,[.40,.44,.46],3,spin);
     } else {
      wheelPart('wheel',.14,.026,.42,.42,[.21,.25,.27],3,spin);
     }
    }
    put('body',side*.37,.53,-.16,.48,.15,.57,[.05,.065,.067]);put('body',side*.37,.84,-.44,.45,.60,.16,[.043,.052,.056]);
   }
   put('body',0,1.443,.408,.23,.059,.032,[.06,.072,.077],3);
   put('box',0,1.497,.404,.018,.08,.017,[.035,.042,.045],3);
   put('body',0,.89,.67,1.44,.16,.30,[.024,.031,.037],4);if(this.meshes.steeringRing){const w=D.VehicleCabin?.wheel||{x:-.38,y:.995,z:.31,tilt:-.48};put('steeringRing',w.x,w.y,w.z,1,1,1,[.02,.025,.031],4,0,0,w.tilt);}
   if(damage.front>.28){for(let i=0;i<9;i++){const x=-.35+i*.085;put('box',x,1.10+(i%3)*.085,.76-i*.065,.014,.014,.22,[.49,.63,.67],3,0,.6+i*.2);}}
   if(d>.4){for(let k=0;k<8;k++){const front=dominant==='front'||dominant==='rear',sign=dominant==='rear'||dominant==='left'?-1:1;put('box',front?-.45+k*.11:sign*.943,.64+(k%3)*.039,front?sign*(2.08-d*.36):-.35+k*.09,front?.07:.02,.012,front?.012:.13,[.21,.26,.27],3);}}
   if(c.police){put('box',0,1.64,-.25,.90,.08,.23,[.027,.04,.05],3);const blink=Math.sin(this.currentTime*13+c.id)>0;put('body',-.24,1.72,-.25,.38,.13,.22,[.08,.25,1],0,blink?8:1);put('body',.24,1.72,-.25,.38,.13,.22,[1,.02,.012],0,blink?1:8);}
  }
  renderPlayer(sim){
   const p=sim.player,t=p.transition;
   if(t){const c=sim.cars[t.carIndex],f=D.clamp(t.elapsed/t.duration,0,1),e=f*f*(3-2*f),co=Math.cos(c.yaw),si=Math.sin(c.yaw),seat={x:c.x-.37*co,z:c.z+.37*si-.12};
    const from=t.enter?t.from:seat,to=t.enter?seat:t.to;
    this.renderPerson({...p,x:D.lerp(from.x,to.x,e),z:D.lerp(from.z,to.z,e),y:t.enter?-e*.05:-(1-e)*.05,yaw:D.turn(t.from.yaw,c.yaw,e*4),moveSpeed:1.5,walk:f*4,reach:.8,seated:t.enter?f>.8:f<.2,crouch:Math.sin(f*Math.PI)*.5},true);return;
   }
   if(p.car===null){this.renderPerson(p,true);return;}
   const c=sim.actor(),co=Math.cos(c.yaw),si=Math.sin(c.yaw);this.renderPerson({...p,x:c.x-.37*co,z:c.z+.37*si-.12,y:-.045,yaw:c.yaw,seated:true,moveSpeed:0,crouch:0,reach:.7},true);
  }
  renderReactive(sim){
   const env=sim.dynamics;if(!env)return;const L=this.dynamic,player=sim.player;
   // Match the shader's 1 - smoothstep(.18, .78, daylight).
   const twilight=D.clamp((.78-(this.daylight??0))/.60,0,1);
   const lampPower=6*twilight*twilight*(3-2*twilight);
   for(const p of env.hash.query(player.x,player.z,this.quality==='eco'?105:155)){
    const col=p.color,s=p.scale||1;
    const heldLift=p.held&&player.carry===p.id&&player.car===null&&!sim.access&&!this.previewStudio?(this.playerSurface?.(player.x,player.z).lift||0):0;
    const put=(mesh,x,y,z,sx,sy,sz,color=col,mat=0,em=0,pitch=0,roll=0,yaw=0)=>{
     let X=x,Y=y,Z=z,a=p.yaw;
     if(p.hinged){const xx=x,yy=y*Math.cos(p.angle)-z*Math.sin(p.angle),zz=y*Math.sin(p.angle)+z*Math.cos(p.angle);X=xx;Y=yy;Z=zz;a=p.fallYaw;pitch+=p.angle;}
     const co=Math.cos(a),si=Math.sin(a);this.add(L,mesh,p.x+(X*co+Z*si)*s,p.y+heldLift+Y*s+.02,p.z+(-X*si+Z*co)*s,sx*s,sy*s,sz*s,color,mat,em,a+yaw,0,0,pitch,roll);
    };
    if(p.type==='lamp'){
     put('body',0,.22,0,.40,.44,.40,col,3);if(this.meshes.lampMast)put('lampMast',0,0,0,1,1,1,col,3);else put('body',0,3.6,0,.12,7.2,.12,col,3);put('body',0,7.2,.82,.13,.15,1.8,col,3);put('body',0,7.18,1.5,.56,.12,.88,col,3);put('box',0,7.105,1.5,.45,.025,.73,(p.broken||p.empUntil>sim.time)?[.14,.15,.13]:p.warm?[1,.74,.42]:[.42,.73,1],0,(p.broken||p.empUntil>sim.time)?0:lampPower);
     if(p.broken)put('body',0,.6,0,.19,.13,.19,[.25,.27,.23],3);
    }else if(p.type==='tree'){
     if(this.renderTreeDetail){this.renderTreeDetail(p,put);continue;}put('body',0,1.8,0,.32,3.6,.32,col);for(let i=0;i<5;i++){const a=i*2.4,r=.4+(i%2)*.48;put('body',Math.cos(a)*r*.35,3.2+i*.12,Math.sin(a)*r*.35,.15,1.7,.15,col,0,0,.35,-.35,a);put('sphere',Math.cos(a)*r,4.05+(i%3)*.42,Math.sin(a)*r,2.25+(i%2)*.4,2.1,2.4,[.075,.145+(i%3)*.016,.10],8);}
    }else if(p.type==='crate'){
     if(p.broken){for(let k=0;k<4;k++)put('body',(k-1.5)*.17,.06,Math.sin(k)*.23,.40,.075,.12,col,0,0,.03*k,.05*k,k*.7);}else{put('body',0,.32,0,.67,.64,.67,col);for(let k of [-1,1]){put('box',k*.22,.32,.347,.058,.64,.024,[.17,.13,.07]);put('box',k*.22,.32,-.347,.058,.64,.024,[.17,.13,.07]);}put('box',0,.65,0,.25,.018,.23,[.64,.57,.39],3);}
    }else if(p.type==='bin'){
     const tilt=p.broken?1.3:Math.min(.3,Math.hypot(p.vx,p.vz)*.04);put('body',0,p.broken?.23:.48,0,.72,p.broken?.32:.94,.68,col,3,0,tilt);put('body',0,p.broken?.22:.98,.08,.80,.10,.76,[.10,.29,.28],3,0,tilt);if(!p.broken)put('box',0,.59,.35,.28,.18,.012,[.60,.73,.58]);
    }else if(p.type==='cone'){
     put('body',0,.04,0,.49,.08,.49,[.05,.06,.05],4);for(let k=0;k<6;k++)put('body',0,p.broken?.10:.12+k*.078,0,.34-k*.045,.08,.34-k*.045,k===3?[.79,.83,.78]:col,0,0,p.broken?1.5:0);
    }else if(p.type==='bench'){
     for(let k=0;k<4;k++)put('body',0,p.broken?.13:.53,k*.16-.25,1.65,.08,.13,col,0,0,0,p.broken?k*.1:0);if(!p.broken){for(const side of [-1,1])put('body',side*.62,.26,0,.08,.48,.57,[.07,.09,.085],3);put('body',0,.85,-.36,1.65,.45,.07,col);}
    }
   }
   const eye=this.camera.eye;
   for(const f of [...env.particles].sort((a,b)=>Math.hypot(b.x-eye[0],b.z-eye[2])-Math.hypot(a.x-eye[0],a.z-eye[2]))){
    if(D.distance(f,player)>100)continue;const smoke=f.material==='smoke',fade=D.clamp(f.life/f.total,0,1);
    if(smoke){const dx=eye[0]-f.x,dz=eye[2]-f.z,dy=eye[1]-f.y,alpha=Math.sin((1-fade)*Math.PI)*.48;
     this.add(L,'smoke',f.x,f.y,f.z,f.size*2.8,f.size*2.8,1,[.17,.19,.20],9,alpha,Math.atan2(dx,dz),f.angle,0,-Math.atan2(dy,Math.hypot(dx,dz)),0);
    }else this.add(L,'body',f.x,f.y,f.z,f.size*2,f.size,f.size,f.color,0,f.material==='metal'?fade*2.4:0,0,0,0,f.angle,f.angle*.7);
   }
   for(const m of env.marks)if(D.distance(m,player)<100)this.add(L,'box',m.x,-.008,m.z,.19,.012,.8,[.012,.016,.018],4,0,m.yaw);
  }
  updateCamera(sim,dt,options={}){
   super.updateCamera(sim,dt,options);
   if(!options.menu&&!options.photo&&!this.reducedMotion&&sim.trauma>0){const a=sim.trauma*sim.trauma*.10,t=sim.time;this.camera.eye[0]+=Math.sin(t*83)*a;this.camera.eye[1]+=Math.sin(t*67)*a;}
  }
 }
 D.Renderer=ReactiveRenderer;
})(DC);
