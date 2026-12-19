'use strict';
// Run this file from either checkout. Only the game and its helpers are loaded
// from the working directory. Every trajectory uses a fresh in-game selection.
const {D,R,scene}=require(process.cwd()+'/tests/helpers/sidearm_sight.cjs');
const {createHash}=require('node:crypto');
const {readFileSync}=require('node:fs');
const s=scene('pistol');
const mm=(a,b)=>1000*Math.hypot(...a.map((x,i)=>x-b[i]));
const round=v=>Number(v.toFixed(4));
function read(){
 const m=D.WeaponHandling.present(s),actor=D.WeaponHandling.actor(s.player,m,s.equipment);
 const q=R.pose(actor,s.time);
 const palms=['L','R'].map(k=>{
  const p=R.palmPoint(q,actor,k);
  return [p.x,p.y,p.z];
 });
 return {m,palms,part:m.partPoint('magazine',m.magazine.pivot),socket:m.partPoint('magazine',m.magazine.surface)};
}
function evaluate(id){
 let paths=0,frames=0,samples=0,unsupported=0,gap=0,palm=0,part=0,first=0,case17;
 for(const [crouch,aimWeight,pitch] of [[0,.2,0],[1,0,0],[0,1,.75],[1,1,-.75]]){
  for(const phase of [.35,.52,.72])for(const reverse of [null,9,17,24]){
   s.time=1.25;
   s.player.crouch=crouch;
   s.equipment=D.Equipment.initial();
   s.equipWeapon('pistol');
   const e=s.equipment;
   Object.assign(e,{aimWeight,pitch});
   e.handling.ready=1;
   e.ammo.pistol.loaded-=3;
   const ammo=JSON.stringify(e.ammo);
   if(!s.reloadWeapon())throw Error('Could not begin reload');
   e.reloading*=1-phase;
   function select(item,previous){
    if(!s.equipWeapon(item))throw Error('Could not select '+item);
    const next=read();
    first=Math.max(first,mm(next.part,previous.part),...next.palms.map((p,i)=>mm(p,previous.palms[i])));
    return next;
   }
   let previous=select(id,read());
   for(let i=1;i<=56+(reverse??0);i++){
    if(i-1===reverse)previous=select('pistol',previous);
    s.time+=1/60;
    s.equipmentStep(1/60,{});
    const next=read(),{m}=next;
    frames++;
    palm=Math.max(palm,...next.palms.map((p,j)=>mm(p,previous.palms[j])));
    if(m.displayItem===previous.m.displayItem)part=Math.max(part,mm(next.part,previous.part));
    const extension=1000*Math.hypot(...m.magazine.offset);
    if(m.displayItem==='pistol'&&extension>.01){
     const d=mm(next.palms[0],next.socket);
     samples++;
     if(d>=12)unsupported++;
     gap=Math.max(gap,d);
     if(i===17&&reverse===null&&phase===.52&&aimWeight===.2)case17={extension:round(extension),gap:round(d)};
    }
    if(JSON.stringify(e.ammo)!==ammo)throw Error('Ammo changed in transit');
    previous=next;
   }
   paths++;
  }
 }
 return {id,paths,frames,samples,unsupported,gap:round(gap),palm:round(palm),part:round(part),first:round(first),case17};
}
const handling=createHash('sha256').update(readFileSync('src/weapon-handling.js')).digest('hex');
console.log(JSON.stringify({handling,results:['rifle','smg','shotgun','revolver'].map(evaluate)},null,2));
