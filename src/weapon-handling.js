/* Coordinated fictional game-prop contacts, v0.19.
 * Surface anchors, wrist landmarks and visible pieces use the same rigid frame.
 * Pure mounting reads. Animation springs are transient and never enter saves.
 * These are artistic animation fixtures, not weapon engineering data. */
'use strict';
(function(D){
 const clamp=D.clamp,lerp=D.lerp;
 const sm=(a,b,x)=>{const t=clamp((x-a)/(b-a),0,1);return t*t*(3-2*t);};
 const mix=(a,b,t)=>a.map((v,i)=>lerp(v,b[i],t));
 const vec=p=>({x:p[0],y:p[1],z:p[2]});
 const add=(a,b)=>a.map((v,i)=>v+b[i]);
 const sub=(a,b)=>a.map((v,i)=>v-b[i]);
 // Palm-side contact reference relative to the existing neutral wrist joint.
 // Mirrored X is the palm thickness. Negative Y runs from wrist into palm.
 const palmLandmark=k=>[k==='L'?.013:-.013,-.049,0];
 // Visual landmarks of this avatar and its fictional game prop. QA samples
 // their geometry independently. These are not physical optical parameters.
 const SIDEARM_SIGHT={eye:[.0308,1.6708,.0876],rear:[0,.0735,-.01],front:[0,.0795,.22]};
 // Coordinated long-arm art references: sampled upper-jacket triangle, not the shoulder pivot.
 // These three bind points are verified against the unchanged authored jacket.
 const RIFLE_DOCK=[[.0561,1.455,.0867],[.0584,1.463,.0807],[.0434,1.4566,.0884]];
 const OPEN_DOCK={rear:[0,.0735,-.01],axis:[0,.006,.43],halfX:.026,minY:-.114,maxY:-.035};
 const SCOPE_DOCK={rear:[0,.133,-.02],axis:[0,0,.322],halfX:.026,minY:-.0545,maxY:.0245};
 const PRIMARY={p:[.031,-.107,-.030],palm:[-1,0,0],fingers:[0,-.10,.994987]};
 const SUPPORT={p:[-.003,-.047,.224],palm:[0,1,0],fingers:[.84,0,.542586]};
 const profiles={
  unarmed:{family:'none'},
  pistol:{family:'sidearm',support:{p:[-.040,-.113,-.037],palm:[1,0,0],fingers:[0,-.10,.994987]},reload:'magazine'},
  revolver:{family:'sidearm',support:{p:[-.040,-.116,-.036],palm:[1,0,0],fingers:[0,-.10,.994987]},reload:'cylinder'},
  smg:{family:'long',support:SUPPORT,reload:'magazine',dock:OPEN_DOCK},
  rifle:{family:'long',support:SUPPORT,reload:'magazine',dock:OPEN_DOCK},
  shotgun:{family:'long',support:{...SUPPORT,p:[-.003,-.080,.223]},reload:'port',dock:OPEN_DOCK},
  sniper:{family:'long',support:SUPPORT,reload:'magazine',dock:SCOPE_DOCK},
  gauss:{family:'heavy',support:{...SUPPORT,p:[-.006,-.092,.240]},reload:'magazine'},
  emp:{family:'heavy',support:{...SUPPORT,p:[-.006,-.090,.230]},reload:'magazine'},
  launcher:{family:'heavy',support:{...SUPPORT,p:[-.006,-.062,.240]},reload:'port'},
  baton:{family:'melee',primary:{p:[.031,0,-.080],palm:[-1,0,0],fingers:[0,0,1]}},
  blade:{family:'melee',primary:{p:[.025,0,-.080],palm:[-1,0,0],fingers:[0,0,1]}},
  grenade:{family:'throw',primary:{p:[.056,.020,.015],palm:[-1,0,0],fingers:[0,-1,0]}},
  binoculars:{family:'optics'}
 };
 // Calibrated on posed skin and nails, in the tube's local frame.
 // Rows run from .445 to 1.085 rad in .08 rad increments. Columns are
 // thumb, index, middle, ring, little. Both hands use the same fit.
 const OPTICAL_CURL=[
  [.536,.449,.260,.117,.073],[.582,.516,.333,.157,.079],
  [.625,.570,.406,.205,.093],[.666,.609,.470,.260,.113],
  [.706,.640,.522,.319,.141],[.750,.662,.564,.378,.180],
  [.794,.678,.599,.432,.223],[.834,.688,.626,.476,.266],
  [.863,.694,.647,.513,.307]
 ];
 function opticalGrip(side,angle,radius){
  const c=Math.cos(.39),s=Math.sin(.39),t=Math.sin(angle);
  return{p:[side*(.064+radius*c),radius*s,0],palm:[-side*c,-s,0],
   fingers:[-side*s*t,c*t,Math.cos(angle)]};
 }
 function freeze(o){Object.values(o).forEach(v=>{if(v&&typeof v==='object'&&!Object.isFrozen(v))freeze(v);});return Object.freeze(o);}
 freeze(profiles);
 const profile=id=>profiles[id]||profiles.unarmed;
 function frame(palm,fingers){
  const p=D.normalize(palm),dot=D.dot(p,fingers);
  let f=sub(fingers,p.map(v=>v*dot));
  if(Math.hypot(...f)<1e-6)f=D.cross(p,Math.abs(p[1])<.8?[0,1,0]:[0,0,1]);
  return{palm:p,fingers:D.normalize(f)};
 }
 function palmOffset(k,orientation){
  const side=k==='R'?1:-1,x=orientation.palm.map(v=>-side*v),y=orientation.fingers.map(v=>-v),z=D.cross(x,y),a=palmLandmark(k);
  return x.map((v,i)=>v*a[0]+y[i]*a[1]+z[i]*a[2]);
 }
 // Closed poses are fitted once in prop-local space. Only finger flexion changes:
 // no hand/arm anchors, bone lengths, physics or save data are owned here.
 // The volumes match authored cosmetic props; they are not fabrication dimensions.
 const fingerFits=new Map(),CONTACT_SHAPES=freeze({
  primary:{kind:'grip',p:[0,-.11,-.016],s:[.060,.17,.080]},
  fore:{kind:'box',p:[0,-.005,.31],s:[.09,.08,.20]},
  magazine:{kind:'box',p:[0,-.135,.12],s:[.058,.18,.095]},
  pistolMagazine:{kind:'box',p:[0,-.18,-.016],s:[.056,.08,.072]}
 });
 function fingerDistance(p,shape){
  const v=sub(p,shape.p);
  if(shape.kind==='box'){const q=v.map((x,i)=>Math.abs(x)-shape.s[i]/2);return Math.hypot(...q.map(x=>Math.max(x,0)))+Math.min(Math.max(...q),0);}
  const t=Math.abs(v[1]/shape.s[1]),taper=t>.44?.96-(Math.min(.5,t)-.44)/.06*.18:1-t/.44*.04;
  const a=shape.s[0]*taper/2,b=shape.s[2]*taper/2,k0=Math.hypot(v[0]/a,v[2]/b),k1=Math.hypot(v[0]/a/a,v[2]/b/b);
  const radial=k1>1e-8?k0*(k0-1)/k1:-Math.min(a,b),cap=Math.abs(v[1])-shape.s[1]/2;
  return Math.hypot(Math.max(radial,0),Math.max(cap,0))+Math.min(Math.max(radial,cap),0);
 }
 function fitFingers(key,k,socket,shape,source,names){
  if(fingerFits.has(key))return fingerFits.get(key);
  const rig=D.SkinRig;if(!rig)return null; // Some authoring tools load no human rig.
  const side=k==='R'?1:-1,o=frame(socket.palm,socket.fingers),x=o.palm.map(v=>-side*v),y=o.fingers.map(v=>-v),z=D.cross(x,y);
  const wrist=sub(socket.p,palmOffset(k,o)),bind=rig.bones[rig.ids['hand'+k]][2];
  const point=p=>wrist.map((v,i)=>v+x[i]*p[0]+y[i]*p[1]+z[i]*p[2]);
  const result={fingers:{},scales:{},profile:key};
  for(const f of rig.fingers[k])if(names.includes(f.name)){
   const angles=source.fingers[f.name];
   const clearance=values=>{
    let p=sub(f.joints[0],bind),angle=0,min=Infinity;
    for(let j=0;j<3;j++){
     angle-=side*values[j];
     const d=sub(j<2?f.joints[j+1]:f.tip,f.joints[j]),c=Math.cos(angle),s=Math.sin(angle),v=[d[0]*c-d[1]*s,d[0]*s+d[1]*c,d[2]];
     for(const u of [0,.25,.5,.75,1]){
      // Tapered phalanx envelope follows the hand's authoring recipe. A small
      // margin accommodates quantization and DQ blending between finger joints.
      const radius=f.radius*lerp([1.13,1,.87][j],[1,.87,.61][j],u)+.0007;
      min=Math.min(min,fingerDistance(point(add(p,v.map(v=>v*u))),shape)-radius);
     }
     p=add(p,v);
    }
    return min;
   };
   let low=0,high=null;
   const at=t=>clearance(angles.map(v=>v*t));
   if(at(0)>.0005){
    // Find the FIRST contact rather than allowing a finger to pass through and
    // emerge on the other side. All iterations are bounded and cached.
    for(let i=1;i<=24;i++){const t=i*1.25/24;if(at(t)<.0005){high=t;break;}low=t;}
    if(high!==null)for(let i=0;i<12;i++){const t=(low+high)/2;if(at(t)>=.0005)low=t;else high=t;}
   }
   const scale=high===null?1:low;
   const fitted=angles.map(v=>v*scale);
   // Keep proximal contact and bend free distal joints around the virtual prop.
   for(const joint of [2,1]){
    const initial=fitted[joint],limit=Math.min(joint===2?1.15:1.45,initial+.75);let lo=initial,hi=null;
    for(let i=1;i<=16;i++){const v=lerp(initial,limit,i/16),candidate=fitted.slice();candidate[joint]=v;if(clearance(candidate)<.0005){hi=v;break;}lo=v;}
    if(hi!==null)for(let i=0;i<10;i++){const v=(lo+hi)/2,candidate=fitted.slice();candidate[joint]=v;if(clearance(candidate)>=.0005)lo=v;else hi=v;}
    fitted[joint]=lo;
   }
   // The conservative envelope touches near the knuckle but leaves the
   // distal skin clear. Fit each magazine once in its local frame.
   if(key==='magazine-pistol-L')fitted[1]+=PISTOL_PAD_CURL[f.name];
   if(key==='magazine-long-L'){
    // Let the little finger clear the near edge before curling around it.
    if(f.name==='little')fitted[0]-=.10;
    fitted[1]+=LONG_PAD_CURL[f.name];
   }
   result.fingers[f.name]=fitted;result.scales[f.name]=scale;
  }
  freeze(result);fingerFits.set(key,result);return result;
 }
 function contactFitStats(){return{cached: fingerFits.size,profiles:[...fingerFits.values()].map(f=>({profile:f.profile,scales:{...f.scales}}))};}
 // Offline-calibrated thumb references. Opposition moves a virtual metacarpal
 // base; the three flexion values still articulate the existing 49-bone rig.
 // No per-frame search, no asset or save ownership. Mirroring lives in SkinRig.
 const THUMB_POSES=freeze({
  // Rest the right thumb alongside the upper trim, clear of the receiver.
  primary:{opposition:[.039080,1.033827,.006649],flexion:[.531065,-.083367,.723688]},
  fore:{opposition:[-0.7,0.146495,0.381539],flexion:[-0.4,0.768448,0.714]},
  magazine:{opposition:[-0.288832,0.524227,0.129151],flexion:[0.130342,0.845,0.267843]},
  pistolMagazine:{opposition:[-.20543,.144,.15925],flexion:[.13311,.58514,.50884]}
 });
 // The support hand wraps the dominant fingers on short props, not the same
 // empty volume as the main grip. Calibrated offline against skin and opposing
 // digit envelopes; no anchors, bone lengths or game-state rules are changed.
 const SIDEARM_WRAP=freeze({
  fingers:{index:[.225,.993773,.435519],middle:[.409582,.239548,1.28],ring:[.463377,.28,.856352],little:[.393728,.263935,.454081]},
  thumb:{opposition:[-.335,0,.23],flexion:[0,0,0]}
 });
 // Radians fitted to skinned fingertips. The knuckle swings out before
 // the last two joints curl past the corner of the seated magazine.
 function poseIndex(grip,press){
  grip.indexPress=press;
  // Settle the pad against the trigger even during a short press.
  const t=sm(0,1,press),arc=4*t*(1-t);
  grip.indexLift=lerp(-.265,-.51,t)-.12*arc;
  grip.fingers.index=[
   lerp(-.02,-.10,t)-.28*arc,
   lerp(.148,.68,t)+.21*arc,
   lerp(.08,.40,t)+.22*arc
  ];
 }
 // Radians calibrated against the posed distal skin on the moving magazine.
 const LONG_PAD_CURL=freeze({index:.077,middle:.075,ring:.069,little:.498});
 const PISTOL_PAD_CURL=freeze({index:.075,middle:.075,ring:.07,little:.36});
 // The little finger wraps the seated magazine below the pistol grip.
 const PISTOL_WRAP=freeze({...SIDEARM_WRAP,fingers:{...SIDEARM_WRAP.fingers,little:[.205,.264,.454]}});
 const thumbReference=g=>({opposition:[0,0,0],flexion:g.fingers.thumb});
 const mixThumb=(a,b,t)=>({opposition:mix(a.opposition,b.opposition,t),flexion:mix(a.flexion,b.flexion,t)});
 function applyThumb(g,p){g.thumbOpposition=p.opposition.slice();g.fingers.thumb=p.flexion.slice();}
 function spring(x,v,omega,dt){const b=v+omega*x,d=Math.exp(-omega*dt);return[(x+b*dt)*d,(v-omega*b*dt)*d];}
 function beginEquip(sim,handoff=null){const e=sim.equipment;const h=e.handling={item:e.selected,serial:e.shotSerial||0,kick:0,velocity:0,ready:0,rifleAim:0,longarmAim:0,triggerWeight:0,lagYaw:0,lagPitch:0,velYaw:0,velPitch:0,lastYaw:sim.player.yaw||0,lastPitch:e.pitch||0};if(handoff)h.handoff=handoff;return h;}
 // A short presentation-only handover reuses this mount and the existing IK.
 // Gameplay reads the original trace through shotOrigin(), without a handover.
 const HANDOFF_SECONDS=.40,RELOAD_HANDOFF_SECONDS=.60,SIDEARM_HANDOFF_SECONDS=.90;
 const ease=x=>{x=clamp(x,0,1);return clamp(x*x*x*(x*(x*6-15)+10),0,1);};
 function present(sim,actorOverride=null){
  const e=sim.equipment,h=e.handling,swap=h?.item===e.selected?h.handoff:null;
  // A real action takes precedence: never show the previous prop firing or
  // use a visually interpolated muzzle to alter a gameplay trace.
  return mount(sim,actorOverride,swap&&!e.reloading&&swap.serial===(e.shotSerial||0)?swap:null);
 }
 function captureSwitch(sim,next,actorOverride=null,shown=null){
  const e=sim.equipment,from=profile(e.selected),to=profile(next);
  const sidearms=from.family==='sidearm'&&to.family==='sidearm';
  // Explicit measured routes only; other tools/heavy props stay immediate.
  const crossFamily=e.selected==='rifle'&&next==='pistol'||e.selected==='pistol'&&next==='rifle';
  const rifleRevolver=e.selected==='rifle'&&next==='revolver'||e.selected==='revolver'&&next==='rifle';
  const smgRevolver=e.selected==='smg'&&next==='revolver'||e.selected==='revolver'&&next==='smg';
  const pistolSmg=e.selected==='pistol'&&next==='smg'||e.selected==='smg'&&next==='pistol';
  const pistolShotgun=e.selected==='pistol'&&next==='shotgun'||e.selected==='shotgun'&&next==='pistol';
  const shotgunRevolver=e.selected==='shotgun'&&next==='revolver'||e.selected==='revolver'&&next==='shotgun';
  if(e.selected===next||!(from.dock&&to.dock||sidearms||crossFamily||rifleRevolver||smgRevolver||pistolSmg||pistolShotgun||shotgunRevolver)||!sim.equipmentAvailable())return null;
  // The UI may supply the visible mount before clearing aim or from its frozen
  // selector. Copy only pose data below; never retain closures or game state.
  // Other callers keep the original tracked/logical capture path.
  const m=shown||present(sim,actorOverride),p=sim.player,c=Math.cos(p.yaw||0),s=Math.sin(p.yaw||0),delta=sub(m.origin,[p.x||0,p.y||0,p.z||0]);
  // Measured reload exits reuse the captured piece/pose and its existing return.
  // A third displayed prop remains outside this pair, even after cancellation.
  if(rifleRevolver&&!['rifle','revolver'].includes(m.displayItem))return null;
  // Measured SMG reload exits reuse the visible piece and existing return.
  // Keep third displayed props excluded, including a frozen selector snapshot.
  if(smgRevolver&&!['smg','revolver'].includes(m.displayItem))return null;
  if(pistolSmg&&!['pistol','smg'].includes(m.displayItem))return null;
  if(pistolShotgun&&!['pistol','shotgun'].includes(m.displayItem))return null;
  if(shotgunRevolver&&!['shotgun','revolver'].includes(m.displayItem))return null;
  return {age:0,duration:sidearms||crossFamily||rifleRevolver||smgRevolver||pistolSmg||pistolShotgun||shotgunRevolver?SIDEARM_HANDOFF_SECONDS:e.reloading>0?RELOAD_HANDOFF_SECONDS:(e.handling?.handoff?.duration||HANDOFF_SECONDS),clearance:(crossFamily||rifleRevolver||smgRevolver||pistolSmg||pistolShotgun||shotgunRevolver)?.12:(e.handling?.handoff?.clearance||.08),serial:e.shotSerial||0,item:m.displayItem,origin:[delta[0]*c-delta[2]*s,delta[1],delta[0]*s+delta[2]*c],
   yaw:D.wrap(m.yaw-(p.yaw||0)),pitch:m.pitch,roll:m.roll,aim:m.aim,kick:m.kick,reload:m.reload,
   braceWeight:m.braceWeight,coordination:m.coordination,lookPitch:m.lookPitch,
   contacts:structuredClone(m.localContacts),grips:structuredClone(m.grips),magazine:structuredClone(m.magazine)};
 }
 // Recoil decays at 14/s. Keep closing for the first 75 ms after a shot
 // even on a one-tick tap. Reloading and equipment changes take priority.
 const pressing=e=>!e.reloading&&(e.trigger||e.recoil>.35);
 function step(sim,dt){
  if(!Number.isFinite(dt)||dt<=0)return;
  const e=sim.equipment;if(!e)return;dt=Math.min(dt,.25);
  const fam=profile(e.selected).family,omega=fam==='heavy'?19:fam==='sidearm'?25:22;
  let h=e.handling;
  if(!h||h.item!==e.selected)h=beginEquip(sim);
  if(h.serial!==(e.shotSerial||0)){h.serial=e.shotSerial||0;h.velocity=Math.min(65,h.velocity+(fam==='heavy'?40:fam==='sidearm'?37:31));}
  [h.kick,h.velocity]=spring(h.kick,h.velocity,omega,dt);
  h.ready=D.damp(h.ready,1,fam==='sidearm'?6:11,dt);
  if(profile(e.selected).dock){const key=e.selected==='rifle'?'rifleAim':'longarmAim';h[key]=D.damp(h[key]??e.aimWeight??0,clamp(e.aimWeight||0,0,1),5,dt);}
  const trigger=pressing(e)?1:0;h.triggerWeight=D.damp(h.triggerWeight||0,trigger,trigger?40:22,dt);
  const yaw=sim.player.yaw||0,pitch=e.pitch||0,dy=D.wrap(yaw-(h.lastYaw??yaw)),dp=pitch-(h.lastPitch??pitch);
  if(Math.abs(dy)>1.2||Math.abs(dp)>1){h.lagYaw=h.lagPitch=h.velYaw=h.velPitch=0;}
  else{
   h.lagYaw=clamp((h.lagYaw||0)-dy*.10,-.045,.045);h.lagPitch=clamp((h.lagPitch||0)-dp*.09,-.035,.035);
   [h.lagYaw,h.velYaw]=spring(h.lagYaw,h.velYaw||0,17,dt);[h.lagPitch,h.velPitch]=spring(h.lagPitch,h.velPitch||0,18,dt);
  }
  h.lastYaw=yaw;h.lastPitch=pitch;
  if(h.handoff){h.handoff.age+=dt;if(h.handoff.age>=(h.handoff.duration||HANDOFF_SECONDS)||e.reloading>0||h.handoff.serial!==(e.shotSerial||0))delete h.handoff;}
 }
 function actor(n,m,e){
  const a={...n,neckDrop:m.neckDrop??n.neckDrop??0,handTargets:m.hands,handGrips:m.grips,
   weaponPose:{aim:m.aim,reload:m.reload,family:m.family,kick:m.kick,brace:m.braceWeight||0},reach:.72,
   bodyLean:m.aim*.020-m.kick*.022,lookYaw:-(m.braceWeight||0)*.235,lookPitch:m.lookPitch??(-(e.pitch||0)*.50+m.aim*.025)};
  // Coordination belongs to the visible pose, even while leaving a docked prop.
  if(profile(e.selected).dock||m.coordination){a.weaponPose.rifle=m.coordination||0;a.lookRoll=-.30*(m.coordination||0);}
  return a;
 }
 // The visual low guard has more clearance than the original gameplay trace.
 // Both use the same frame calculation. Never move a hit or an obstruction check.
 function shotOrigin(sim){return mount(sim,null,null,true).muzzle;}
 function mount(sim,actorOverride=null,handover=null,forShot=false){
  const p=actorOverride||sim.player,e=sim.equipment,w=D.Equipment.get(e.selected)||D.Equipment.get('unarmed'),spec=profile(w.id),family=spec.family;
  const u=handover?clamp(handover.age/(handover.duration||HANDOFF_SECONDS),0,1):1,weight=ease(u);
  const blend=(key,target)=>handover?lerp(handover[key],target,weight):target;
  const requestedAim=clamp(e.aimWeight||0,0,1),time=sim.time||0,speed=clamp(p.motion?.speed??p.moveSpeed??0,0,6),phase=p.motion?.phase??p.walk??0;
  const state=e.handling?.item&&e.handling.item!==w.id?null:e.handling;
  const kick=blend('kick',clamp(state?.kick??(e.recoil||0)*.45,0,1.3)),ready=clamp(state?.ready??1,0,1);
  // A sidearm cannot reach its aim pose ahead of its draw presentation. The
  // squared readiness starts gently without delaying input, firing or camera.
  const dock=spec.dock,aimKey=w.id==='rifle'?'rifleAim':'longarmAim';
  const visualAim=dock&&Number.isFinite(state?.[aimKey])?clamp(state[aimKey],0,1):requestedAim;
  const aim=blend('aim',(family==='sidearm'||dock)?visualAim*ready*ready:visualAim);
  const t=e.reloading>0&&w.reload?clamp(1-e.reloading/w.reload,0,1):0;
  const reload=blend('reload',sm(0,.16,t)*(1-sm(.82,1,t))),contact=sm(.045,.24,t)*(1-sm(.84,1,t));
  const heavy=family==='heavy',optic=family==='optics',sidearm=family==='sidearm',melee=family==='melee',thrown=family==='throw',long=family==='long'||heavy;
  const longMagazine=long&&spec.reload==='magazine';
  const drum=spec.reload==='cylinder'&&!forShot;
  const rifleRelease=sm(0,.32,t)*(1-sm(.68,1,t));
  const coordination=blend('coordination',dock?sm(.12,.95,aim)*sm(.15,1,ready)*(1-rifleRelease):0);
  // A docked prop starts in supported low guard. Fading the shoulder before
  // the hands are in reach lets the rigid-frame projection push its stock
  // into the chest. Readiness still controls inclination and aim, not support.
  const braceWeight=blend('braceWeight',long?(dock?(1-reload*.25):aim*(1-reload*.82)*ready):0);
  const gait=clamp(speed/4,0,1)*(1-aim*.90)*(1-reload),sway=Math.sin(phase)*.007*gait;
  const inertia={yaw:(state?.lagYaw||0)*(1-aim*.7),pitch:(state?.lagPitch||0)*(1-aim*.7)};
  const eye=1.670-(D.CharacterFit?.drop(sim.appearance?.neckLength)||.045);
  const pistol=w.id==='pistol'&&!forShot;
  // The detached piece and its hand share this frame. Bring it forward before
  // extraction, then recover the same low guard after seating the magazine.
  const pull=sm(.27,.46,t)*(1-sm(.62,.80,t));
  // Fade the eye constraint over that same arc. Independent curves make
  // the support hand snap upward at high elevation on the way back.
  const lift=pistol?sm(0,.27,t)*(1-sm(.73,1,t)):0;
  const opticsPose=optic&&!forShot;
  const pos=[optic?0:sidearm?.045:melee||thrown?.22:.12,
   (p.y||0)+(optic?lerp(1.27,eye-.012,aim):melee||thrown?1.06:lerp(1.285,sidearm?1.505:1.37,aim))-(p.crouch||0)*.22,
   optic?lerp(.22,.135,aim):sidearm?lerp(.24,.515,aim):melee||thrown?.22:lerp(.145,.235,aim)];
  if(opticsPose&&D.SkinRig&&D.NaturalMotion){
   pos[1]=(p.y||0)+1.27-(p.crouch||0)*.22;
   pos[2]=.316;
  }
  pos[0]+=sway;
  const bob=Math.sin(time*1.47)*.0014+Math.cos(phase*2)*.003*gait-(1-ready)*.06;
  const yaw=(p.yaw||0)+blend('yaw',sway*.3+inertia.yaw);
  const carry=optic?(e.pitch||0)*aim:melee?-.30+kick*.9:thrown?-.26+kick*1.2:lerp(-.34,e.pitch||0,aim);
  let tilt;
  if(pistol){
   const chest=(p.y||0)+1.345-(p.crouch||0)*.22;
   pos[1]=lerp(pos[1]+bob,chest+.050*aim+.012*pull,lift);
   const guard=lerp(.386,.515,aim)-.010*(1-ready);
   pos[2]=lerp(guard,.385+.020*aim+.012*pull,lift)-kick*.012;
   const level=-.075+aim*(clamp(e.pitch||0,-.075,.42)-.09);
   tilt=lerp(carry-(1-ready)*.07,level,lift)+kick*.035;
  }else{
   pos[1]+=bob-reload*(sidearm?.11:.035);
   pos[2]-=kick*(heavy?.023:.012)+reload*(sidearm?.11:.075)+(1-ready)*.05;
   tilt=carry+kick*(heavy?.050:.035)-reload*.25-(1-ready)*(dock?.08:.18);
  }
  if(!forShot&&heavy&&spec.reload==='magazine'&&t){
   // Keep the moving box in front of the waist; the wrist projection below
   // still owns reach. Both ends recover the carry and leave shots alone.
   const crouch=p.crouch||0;
   pos[1]=lerp(pos[1],(p.y||0)+1.36+.095*pull-.22*crouch,reload);
   pos[2]=lerp(pos[2],.40+.055*crouch+.015*pull,reload);
   tilt=lerp(tilt,-.40,reload);
  }
  // Carry the cylinder forward in low guard so the hands do not fold
  // into the chest. At full aim the existing eye alignment already clears it.
  if(drum&&t)pos[2]+=.20*reload*(1-aim);
  const pitch=blend('pitch',tilt+inertia.pitch);
  const roll=blend('roll',reload*(sidearm?-.22:-.14)+Math.sin(phase+.35)*.014*gait);
  const cy=Math.cos(yaw),sy=Math.sin(yaw),cx=Math.cos(-pitch),sx=Math.sin(-pitch),cz=Math.cos(roll),sz=Math.sin(roll);
  function oriented(q,a,b){const x=q[0],y=q[1]*a-q[2]*b,z=q[1]*b+q[2]*a,xx=x*cz-y*sz,yy=x*sz+y*cz;return[xx*cy+z*sy,yy,-xx*sy+z*cy];}
  function direction(q){return oriented(q,cx,sx);}
  const c=Math.cos(p.yaw||0),s=Math.sin(p.yaw||0);
  let origin=[(p.x||0)+pos[0]*c+pos[2]*s,pos[1],(p.z||0)-pos[0]*s+pos[2]*c];
  // Derive the brace from the same procedural torso before its arm IK is solved.
  const neckDrop=D.CharacterFit?.drop(sim.appearance?.neckLength)||.045;
  const lookPitch=blend('lookPitch',-(e.pitch||0)*.50+aim*.025);
  const poseInfo={aim,reload,kick,family,braceWeight,neckDrop,coordination,lookPitch},posed=D.SkinRig&&D.NaturalMotion?D.SkinRig.pose(actor(p,poseInfo,e),time):null;
  const shoulders={};
  for(const k of['L','R']){
   const bind=D.SkinRig?.bones[D.SkinRig.ids['upperArm'+k]]?.[2]||[k==='L'?-.2115:.2115,1.435,0];
   const q=posed?D.SkinRig.transform(posed.matrices.subarray(D.SkinRig.ids['upperArm'+k]*16,D.SkinRig.ids['upperArm'+k]*16+16),bind):bind;
   shoulders[k]=[(p.x||0)+q[0]*c+q[2]*s,q[1]+(posed?.rootY??((p.y||0)-(p.crouch||0)*.22)),(p.z||0)-q[0]*s+q[2]*c];
  }
  if(opticsPose&&posed){
   // Reuse the posed head and the midpoint of the fitted pupils. Leave
   // room for the moving brow and the bridge of the nose at steep angles.
   const i=D.SkinRig.ids.head*16;
   const ep=D.SkinRig.transform(posed.matrices.subarray(i,i+16),D.CharacterFit.point([0,1.66845,.10322],neckDrop));
   const centre=[(p.x||0)+ep[0]*c+ep[2]*s,posed.rootY+ep[1],(p.z||0)-ep[0]*s+ep[2]*c];
   const relief=.035+.010*sm(.54,.75,-pitch)+.008*sm(.47,.75,pitch);
   // Readiness already eases in. A second ramp here makes the elbow
   // catch up abruptly when raising immediately after selection.
   const travel=lerp(aim,sm(0,1,aim),.25)*ready;
   const goal=add(centre,direction([0,0,.112+relief]));
   // Follow a shallow arc in the actor frame. Looking up already
   // carries the instrument clear of the chest.
   const arc=travel*(1-travel),forward=.28*(1-sm(0,.5,pitch))*arc;
   origin=add(mix(origin,goal,travel),[forward*s,.035*arc,forward*c]);
  }
  let sighting=null;
  if(sidearm&&posed){
   // Reuse the torso/head palette already evaluated for arm reach. Later arm
   // IK does not move the eye. No extra pose evaluation or skeleton deformation.
   const ref=SIDEARM_SIGHT,eyeBind=D.CharacterFit.point(ref.eye,neckDrop);
   const ep=D.SkinRig.transform(posed.matrices.subarray(D.SkinRig.ids.head*16,D.SkinRig.ids.head*16+16),eyeBind);
   const eye=[(p.x||0)+ep[0]*c+ep[2]*s,posed.rootY+ep[1],(p.z||0)-ep[0]*s+ep[2]*c];
   // Align the quiet pose, then let the existing impulse rotate about the
   // dominant grip. Disabling alignment on firing would yank the prop downward.
   const quietPitch=pitch-kick*.035,qa=Math.cos(-quietPitch),qb=Math.sin(-quietPitch),quiet=q=>oriented(q,qa,qb);
   const localAxis=D.normalize(sub(ref.front,ref.rear)),axis=quiet(localAxis),rear=add(origin,quiet(ref.rear));
   const delta=sub(eye,rear),along=D.dot(delta,axis),offset=sub(delta,axis.map(v=>v*along)),length=Math.hypot(...offset);
   const weight=sm(.12,.95,aim)*sm(.15,1,ready)*(1-(pistol?lift:reload));
   const scale=weight*Math.min(1,.22/Math.max(length,1e-9));
   const pivotDelta=sub(quiet(PRIMARY.p),direction(PRIMARY.p));
   const correction=add(offset.map(v=>v*scale),pivotDelta.map(v=>v*weight));
   origin=add(origin,correction);
   // With the view pitched fully down the seated base can touch a broad
   // shirt. Slide along the sight line, retaining its transverse alignment.
   if(pistol&&pitch<-.45){
    const clearance=.055*sm(.45,.75,-pitch)*(1-lift);
    origin=add(origin,axis.map(v=>v*clearance));
   }
   sighting={eye,axis:direction(localAxis),weight,requested:length,applied:length*scale,correction,recoilAngle:kick*.035};
  }
  const stock=[0,-.012,-.238],shoulderTarget=add(shoulders.R,[.010*c+.024*s,-.040,-.010*s+.024*c]);
  if(long){const planted=sub(shoulderTarget,direction(stock));origin=mix(origin,planted,braceWeight);origin=add(origin,direction([0,0,-kick*.007*braceWeight]));}
  let rifleDock=null;
  if(dock&&posed){
   const world=q=>[(p.x||0)+q[0]*c+q[2]*s,posed.rootY+q[1],(p.z||0)-q[0]*s+q[2]*c];
   const transform=(bone,q)=>world(D.SkinRig.transform(posed.matrices.subarray(D.SkinRig.ids[bone]*16,D.SkinRig.ids[bone]*16+16),q));
   const a=sim.appearance||D.Appearance.default();
   const patch=RIFLE_DOCK.map(q=>transform('chest',D.CharacterFit.point(D.Appearance.shapePoint(q,31,a.build,a.face,a.neck||0),neckDrop)));
   const target=[0,1,2].map(i=>patch.reduce((sum,q)=>sum+q[i],0)/3);
   const eye=transform('head',D.CharacterFit.point(SIDEARM_SIGHT.eye,neckDrop));
   const rear=dock.rear,axis=direction(D.normalize(dock.axis)),forward=direction([0,0,1]);
   // Solve the longitudinal degree of freedom against the actual cloth patch.
   // The eye sets transverse placement; the existing two-arm projection wins
   // if an extreme angle is unreachable. Neither bones nor face are stretched.
   const distance=(D.dot(sub(add(target,direction(rear)),eye),forward)+.2385+.010+.018*sm(0,.3,-pitch))/D.dot(axis,forward);
   const aligned=sub(add(eye,axis.map(v=>v*distance)),direction(rear));
   // Keep the lowered/reloading stock in front of the same garment patch.
   // A small outward arc clears the swept buttplate while the head and torso
   // settle, then vanishes exactly at the already validated aiming endpoint.
   const gap=.030+.020*sm(.25,.60,-pitch);
   const carrying=sub(add(target,direction([0,0,gap])),direction([0,(dock.minY+dock.maxY)/2,-.2385]));
   const transition=add(mix(carrying,aligned,coordination),direction([0,0,.045*4*coordination*(1-coordination)]));
   // Never blend through the old interior origin during initial preparation.
   // This is the same supported endpoint when ready=1, not a second mount.
   origin=transition;
   rifleDock={target,eye,weight:coordination,reference:'jacket-triangle-8898'};
  }
  if(handover){
   const q=handover.origin,from=[(p.x||0)+q[0]*c+q[2]*s,(p.y||0)+q[1],(p.z||0)-q[0]*s+q[2]*c];
   origin=mix(from,origin,weight);
  }
  const detached=spec.reload==='magazine'&&e.reloading>0;
  // Cache fitting must use the new prop's canonical surface, never the old
  // magazine retained below for presentation during the first half of a swap.
  // The left palm needs another 0.6 mm on the long box during extraction.
  const magazineSurface=sidearm?[-.030,-.180,-.018]:[-.0316,-.145,.12];
  const magazine={offset:detached?[-.025*pull,-.211*pull,.025*pull]:[0,0,0],rotation:[0,0,detached?-.23*pull:0],
   pivot:sidearm?[0,-.18,-.016]:[0,-.135,.12],surface:magazineSurface,attachedToHand:detached&&t>=.24&&t<=.84};
  // A cancelled reload returns the visible piece before changing models.
  // The shorter long-to-long swap needs more of its first half for seating.
  const extracted=handover?.magazine?.attachedToHand&&Math.hypot(...handover.magazine.offset)>0;
  const longReturn=handover?.magazine?.attachedToHand&&['smg','rifle','sniper'].includes(handover.item);
  const pistolReturn=extracted&&handover.item==='pistol';
  const returning=longReturn||pistolReturn;
  const seatEnd=longReturn?.445:.36;
  // Keep the fingers around the box until the old prop leaves the screen.
  const hold=longReturn?1-sm(.50,.90,u):pistolReturn?1-ease((u-seatEnd)/seatEnd):0;
  if(handover?.magazine&&u<.5){
   // Cancellation ends the logical reload immediately. The one visible old
   // piece returns to its seat before that prop is replaced at mid-handoff.
   // Preserve its transform at age zero, not an extra magazine or ammo event.
   const old=handover.magazine,seat=ease(returning?u/seatEnd:u*2);
   Object.assign(magazine,{offset:mix(old.offset,[0,0,0],seat),rotation:mix(old.rotation,[0,0,0],seat),
    pivot:old.pivot.slice(),surface:old.surface.slice(),attachedToHand:longReturn||(pistolReturn?u<seatEnd:u===0&&old.attachedToHand)});
  }
  function partLocal(role,q){if(role!=='magazine')return q.slice();const z=magazine.rotation[2],co=Math.cos(z),si=Math.sin(z),v=sub(q,magazine.pivot);return add(add([v[0]*co-v[1]*si,v[0]*si+v[1]*co,v[2]],magazine.pivot),magazine.offset);}
  const localRotate=(role,q)=>{if(role!=='magazine')return q.slice();const z=magazine.rotation[2],c=Math.cos(z),s=Math.sin(z);return[q[0]*c-q[1]*s,q[0]*s+q[1]*c,q[2]];};
  const contacts={R:spec.primary||PRIMARY};let support=spec.support;
  function magazineFrame(){
   return frame(localRotate('magazine',[1,0,0]),localRotate('magazine',[0,-.10,.994987]));
  }
  let opticalCurl;
  if(optic){
   // Move back from the objective to the body of the tube. Roll around
   // it on the way down, lifting the base of the thumb at steep angles.
   // Spread the turn across 42% of the stroke. The cubic starts with
   // finite slope and reaches the carrying grip with zero angular speed.
   const turn=clamp((1-aim)/.42,0,1);
   const angle=lerp(.445,.84,turn+turn*turn*(1-turn)),rollUp=lerp(angle,1.085,sm(0,.68,-pitch));
   const radius=.053+.003*sm(.70,1.10,rollUp);
   contacts.R=opticalGrip(1,rollUp,radius);
   support=opticalGrip(-1,rollUp,radius);
   const u=clamp((rollUp-.445)/.08,0,OPTICAL_CURL.length-1);
   const i=Math.min(Math.floor(u),OPTICAL_CURL.length-2);
   const [thumb,index,middle,ring,little]=mix(OPTICAL_CURL[i],OPTICAL_CURL[i+1],u-i);
   opticalCurl={thumb,index,middle,ring,little};
  }
  if(reload&&support){
   const surface=spec.reload==='magazine'?partLocal('magazine',magazine.surface):
    drum?[-.0535,-.081,.078]:[-.051,-.105,spec.reload==='cylinder'?.078:.22];
   if(spec.reload==='port')surface[1]-=.045*Math.sin(Math.PI*sm(.2,.82,t));
   const orientation=magazineFrame();
   support={p:mix(support.p,surface,contact),...frame(mix(support.palm,orientation.palm,contact),mix(support.fingers,orientation.fingers,contact))};
  }
  if(drum&&reload){
   // Pass under the guard on the way to the raised drum and back.
   const arc=sm(0,.06,t)*(1-sm(.19,.29,t))+sm(.80,.89,t)*(1-sm(.95,1,t));
   support.p[0]-=.021*arc;
   support.p[1]-=.014*arc;
  }
  if(!forShot&&reload&&longMagazine){
   // Pass outside the leading corner before the palm rotates flat.
   support.p[0]-=.061*4*contact*(1-contact)*(1.4-contact);
   // Drop below the fore-end before the fingers leave or regain the support.
   const edge=Math.min(t,1-t);
   support.p[1]-=.044*sm(0,.045,edge)*(1-sm(.06,.15,edge));
  }
  if(support)contacts.L=support;
  if(handover)for(const k of Object.keys(contacts)){
   const old=handover.contacts[k],next=contacts[k];
   if(old)contacts[k]={p:mix(old.p,next.p,weight),...frame(mix(old.palm,next.palm,weight),mix(old.fingers,next.fingers,weight))};
  }
  if(hold){
   // Keep the captured socket as the release reference even after its model
   // leaves the screen. Switching to the next prop's socket would snap the palm.
   const surface=partLocal('magazine',handover.magazine.surface),pose=magazineFrame(),reach=contacts.L;
   contacts.L={p:mix(reach.p,surface,hold),...frame(mix(reach.palm,pose.palm,hold),mix(reach.fingers,pose.fingers,hold))};
  }
  // Once the magazine seats, pass around the dominant fingertips on the
  // way to the next prop. Clear the thumb before changing the visible prop.
  if(pistolReturn)contacts.L.p[0]-=.015*sm(seatEnd,.49,u)*(1-sm(.64,.90,u));
  // The incoming long prop has a deep box between the grip and the
  // fore-end. Take the fingertips around its outside, then ease back in.
  if(pistolReturn&&long)contacts.L.p[0]-=.102*sm(.38,.70,u)*(1-sm(.79,1,u));
  if(longReturn)contacts.L.p[0]-=(long?.095:.078)*sm(.50,.70,u)*(1-sm(.76,1,u));
  const localHands={},orientations={};
  for(const [k,v]of Object.entries(contacts))if(family!=='none'){const f=frame(v.palm,v.fingers);orientations[k]=f;localHands[k]=sub(v.p,palmOffset(k,f));}
  // Project a rigid mount into both reach spheres. No limb is scaled to reach a prop.
  // The constraint takes precedence over a rigid shoulder brace at extreme angles.
  let fitDistance=0;
  if(posed&&family!=='none')for(let pass=0;pass<5;pass++)for(const k of Object.keys(localHands)){
   const hand=add(origin,direction(localHands[k])),delta=sub(hand,shoulders[k]),len=Math.hypot(...delta),limit=.547;
   if(len>limit){const d=(len-limit);const correction=delta.map(v=>-v/len*d);origin=add(origin,correction);fitDistance+=d;}
  }
  if(handover){
   // The support hand releases while the dominant hand carries the prop
   // outside the torso. Keeping BOTH grips rigid here makes their reach
   // projection undo the clearance arc and push the stock into the body.
   const start=origin.slice(),arc=16*u*u*(1-u)*(1-u);
   // Measured rifle/sidearm routes need 4 cm more as the stock crosses low guard.
   // Reuse the same zero-endpoint arc; a rapid retarget retains its envelope.
   origin=add(origin,direction([0,0,(handover.clearance||.08)*arc]));
   const wrist=add(origin,direction(localHands.R)),delta=sub(wrist,shoulders.R),length=Math.hypot(...delta);
   if(length>.547){fitDistance+=length-.547;origin=add(origin,delta.map(v=>-v*(length-.547)/length));}
   if(hold){
    // The left wrist also limits the arc while seating the piece. Both arms
    // reach the starting mount. Interpolate toward it to keep both in range.
    const base=sub(add(start,direction(localHands.L)),shoulders.L);
    const outer=Math.hypot(...add(base,sub(origin,start).map(x=>x*hold)));
    if(outer>.547){
     const inner=Math.hypot(...base),allowed=inner>=.547?0:(.547-inner)/(outer-inner);
     fitDistance+=(1-allowed)*Math.hypot(...sub(origin,start));
     origin=mix(start,origin,allowed);
    }
   }
   const actual=sub(origin,start),local=[[1,0,0],[0,1,0],[0,0,1]].map(axis=>D.dot(actual,direction(axis)));
   // A hand still holding the magazine travels with the arc. Only the
   // released hand needs the independent approach to the new prop.
   if(hold)for(let i=0;i<3;i++)local[i]*=1-hold;
   contacts.L={...contacts.L,p:sub(contacts.L.p,local)};
   localHands.L=sub(localHands.L,local);
  }
  const point=(x,y,z)=>add(origin,direction([x,y,z]));
  function socket(k){
   const local=localHands[k],o=orientations[k],wrist=point(...local);
   let pole=k==='L'?[-.72,-1,-.18]:[.60,-1,-.30];
   if(optic){
    // In actor space the downward normal to the shoulder-wrist vector
    // in the sagittal plane stays clear of the IK singularity. Bias out.
    const delta=sub(wrist,shoulders[k]),dy=delta[1],dz=delta[0]*s+delta[2]*c;
    // Open the elbows before the cups reach the eyes.
    const spread=1.04+.49*sm(-.17,1,aim),down=Math.cos(spread);
    pole=[(k==='L'?-1:1)*Math.sin(spread)*Math.hypot(dy,dz),-dz*down,dy*down];
   }
   return{...vec(wrist),orientation:frame(direction(o.palm),direction(o.fingers)),pole};
  }
  const hands={},palmContacts={},grips={};
  for(const k of Object.keys(localHands)){hands[k]=socket(k);palmContacts[k]={...vec(point(...contacts[k].p)),local:contacts[k].p.slice()};}
  const trigger=Number.isFinite(state?.triggerWeight)?clamp(state.triggerWeight,0,1):pressing(e)?1:0;
  function grip(amount,style){
   const f={};for(const name of['index','middle','ring','little','thumb']){
    const v=style==='optics'?opticalCurl[name]:clamp(amount*(name==='little'?1.05:name==='ring'?1.025:1),0,.94);
    f[name]=name==='thumb'?[v*.86,v*.34,v*.23]:[v*.97,v*1.36,v*.86];
   }
   // Keep the empty-hand preview independent of prop contacts.
   if(style==='primary'&&family==='none'){
    f.index=mix([.10,.12,.08],[.43,.67,.30],trigger);
    return{amount,style,fingers:f,indexLift:lerp(-.10,.035,trigger)};
   }
   return{amount,style,fingers:f,indexLift:0};
  }
  grips.R=grip(optic?.38:melee?.78:thrown?.63:.76,optic?'optics':melee?'melee':thrown?'throw':'primary');
  const fingerContacts={};
  if(sidearm||long)applyThumb(grips.R,THUMB_POSES.primary);
  if(sidearm||long){
   const fit=fitFingers('primary-R','R',PRIMARY,CONTACT_SHAPES.primary,grips.R,['middle','ring','little']);
   if(fit){Object.assign(grips.R.fingers,fit.fingers);fingerContacts.R={profile:fit.profile,weight:1};}
  }
  if(hands.L){
   // Finish closing before the attached piece starts moving.
   const close=pistol?sm(.18,.27,t):longMagazine?sm(.17,.24,t):sm(.20,.29,t);
   const approach=sm(.035,.13,t)*(1-close);
   const freeTravel=clamp(approach+sm(.84,.89,t)*(1-sm(.94,1,t)),0,1);
   const holding=lerp(optic?.38:sidearm?.61:heavy?.53:.52,.70,contact);
   grips.L=grip(lerp(holding,.16,freeTravel),reload?'reload':optic?'optics':sidearm?'wrap':'support');
   const base=grip(optic?.38:sidearm?.61:heavy?.53:.52,'support');
   const fore=['smg','rifle','sniper'].includes(w.id)?fitFingers('fore-L','L',SUPPORT,CONTACT_SHAPES.fore,base,['index','middle','ring','little']):null;
   const mag=spec.reload==='magazine'?fitFingers(sidearm?'magazine-pistol-L':'magazine-long-L','L',
    {p:magazineSurface,palm:[1,0,0],fingers:[0,-.10,.994987]},sidearm?CONTACT_SHAPES.pistolMagazine:CONTACT_SHAPES.magazine,grip(.70,'reload'),['index','middle','ring','little']):null;
   const wrap=w.id==='pistol'?PISTOL_WRAP:sidearm?SIDEARM_WRAP:null;
   if(fore||mag||wrap){
    // The larger fitted arcs need a wider release window at native frame times.
    // Start opening after the piece is seated; close gradually on the foregrip.
    const opening=sm(.80,.91,t),digitTravel=clamp(approach+opening*(1-sm(sidearm?.87:.91,1,t)),0,1);
    // Delay only the left index, which passes over the right middle finger.
    const indexTravel=pistol?approach+opening*(1-sm(.915,1,t)):digitTravel;
    const loose=grip(.16,'reload');
    for(const name of ['index','middle','ring','little']){
     const carried=wrap?.fingers[name]||fore?.fingers[name]||base.fingers[name],held=mag?.fingers[name]||grip(.70,'reload').fingers[name];
     grips.L.fingers[name]=mix(mix(carried,held,contact),loose.fingers[name],name==='index'?indexTravel:digitTravel);
    }
    const carriedThumb=wrap?wrap.thumb:fore?THUMB_POSES.fore:thumbReference(base);
    const heldThumb=mag?(sidearm?THUMB_POSES.pistolMagazine:THUMB_POSES.magazine):thumbReference(grip(.70,'reload'));
    const thumb=mixThumb(carriedThumb,heldThumb,contact);
    // Keep base opposition while opening the segments, avoiding a sideways
    // sweep through a seated piece. The arm owns travel away from the object.
    thumb.flexion=mix(thumb.flexion,loose.fingers.thumb,digitTravel);
    applyThumb(grips.L,thumb);
    fingerContacts.L={profile:contact>.5?mag?.profile:wrap?'sidearm-wrap-L':fore?.profile,weight:1-digitTravel};
   }
  }
  if(drum)grips.L.indexLift=-.060*contact;
  if(handover)for(const k of Object.keys(grips)){
   const old=handover.grips[k],g=grips[k];if(!old)continue;
   const fade=k==='L'?weight*(1-hold):weight;
   for(const name of Object.keys(g.fingers))g.fingers[name]=mix(old.fingers[name],g.fingers[name],fade);
   g.thumbOpposition=mix(old.thumbOpposition||[0,0,0],g.thumbOpposition||[0,0,0],fade);
   // Thumb lateral rotation also reads amount; retain it across grip families.
   g.amount=lerp(old.amount,g.amount,fade);
   if(k==='L'){
    g.indexLift=lerp(old.indexLift||0,g.indexLift||0,fade);
    if(hold===1){
     g.style=old.style;
     fingerContacts.L={profile:longReturn?'magazine-long-L':'magazine-pistol-L',weight:1};
     continue;
    }
    const release=16*u*u*(1-u)*(1-u)*(1-hold),loose=grip(.16,'transfer');
    for(const name of Object.keys(g.fingers))g.fingers[name]=mix(g.fingers[name],loose.fingers[name],release);
    g.amount=lerp(g.amount,.16,release);g.style='transfer';
    fingerContacts.L={profile:null,weight:0,mode:'free-reach'};
   }
  }
  if(sidearm||long){
   // Interpolating two valid finger poses would cut through the guard.
   // Carry the curve parameter across interrupted and repeated switches.
   const oldPress=handover?.grips.R.indexPress;
   poseIndex(grips.R,oldPress==null?trigger:lerp(oldPress,trigger,weight));
  }
  function partPoint(role,q){return point(...partLocal(role,q));}
  function partTransform(role){
   if(role!=='magazine'||!magazine.rotation[2])return{origin:partPoint(role,[0,0,0]),rx:-pitch,yaw,roll};
   const x=direction(localRotate(role,[1,0,0])),y=direction(localRotate(role,[0,1,0])),z=direction(localRotate(role,[0,0,1]));
   return{origin:partPoint(role,[0,0,0]),roll:Math.asin(clamp(x[1],-1,1)),rx:Math.atan2(-z[1],y[1]),yaw:Math.atan2(-x[2],x[0])};
  }
  if(sighting){
   sighting.rear=point(...SIDEARM_SIGHT.rear);sighting.front=point(...SIDEARM_SIGHT.front);
   const delta=sub(sighting.eye,sighting.rear),along=D.dot(delta,sighting.axis);
   sighting.error=Math.hypot(...sub(delta,sighting.axis.map(v=>v*along)));
   sighting.behind=-along;
  }
  let brace=long?{weight:braceWeight,target:shoulderTarget,stock:point(...stock),error:Math.hypot(...sub(point(...stock),shoulderTarget))}:null;
  if(rifleDock){
   const local=[direction([1,0,0]),direction([0,1,0]),direction([0,0,1])].map(v=>D.dot(sub(rifleDock.target,origin),v));
   const contact=point(clamp(local[0],-dock.halfX,dock.halfX),clamp(local[1],dock.minY,dock.maxY),-.2385);
   brace={weight:braceWeight,target:rifleDock.target,stock:contact,error:Math.hypot(...sub(contact,rifleDock.target)),reference:rifleDock.reference,legacy:brace};
  }
  const reloadStage=!reload?'':t<.24?'Buscar agarre':t<.57?'Extraer':t<.82?'Insertar':t<.90?'Asentar':'Recuperar apoyo';
  return{displayItem:handover&&u<.5?handover.item:w.id,handoff:handover?{progress:u,from:handover.item,to:w.id,freeHand:hold===1?null:'L'}:null,lookPitch,localContacts:contacts,point,direction,partPoint,partTransform,yaw,pitch,roll,origin,hands,palmContacts,grips,fingerContacts,magazine,reloadContact:contact,reload,reloadStage,aim,kick,ready,family,inertia,brace,braceWeight,fitDistance,neckDrop,sighting,coordination,rifleDock,
   phase:handover?'Cambiar equipo':reload?'Recargar':optic?(aim>.5?'Observar':'Transportar'):kick>.12?(melee?'Golpear':thrown?'Lanzar':'Recuperar'):aim>.5?'Apuntar':'Guardia baja',
   muzzle:point(0,.012,w.length||.3),supportLocal:support?.p.slice()||null};
 }
 D.WeaponHandling=Object.freeze({profile,step,beginEquip,mount,shotOrigin,present,captureSwitch,actor,palmLandmark,contactFitStats});
})(DC);
