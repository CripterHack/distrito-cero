/* Run this file from each checkout. The instrumentation stays on v0.20.50. */
'use strict';
const {D,scene,sample}=require('../../tests/helpers/optics-contact.cjs');
const digits=['thumb','index','middle','ring','little'];
const max=(summary,key,n,at)=>{
 if(!summary[key]||n>summary[key].value)summary[key]={value:n,at};
};
const s=scene('binoculars'),cycles=[];
const initialPose={...s.player};
for(const crouch of [0,1])for(const pitch of [-.75,0,.75]){
 Object.assign(s.player,initialPose,{x:4,z:36,y:0,yaw:0,crouch});
 Object.assign(s.equipment,{pitch,aimWeight:0});
 D.WeaponHandling.beginEquip(s).ready=1;
 s.time=1.25;
 const cycle={crouch,pitch,frames:0,hands:0,handsInside:0,overFront:0,pads:0,near:0,inside:0,far:0,
  minGapMm:Infinity,minTipMm:Infinity,byTip:{}};
 for(let tick=1;tick<=150;tick++){
  s.time+=1/60;
  s.equipmentStep(1/60,{aim:tick<=75});
  cycle.frames++;
  const hands=sample(s);
  for(const [side,h] of Object.entries(hands)){
   const at={tick,side,aim:s.equipment.aimWeight};
   cycle.hands++;
   cycle.handsInside+=Number(h.inside>0);
   cycle.overFront+=Number(h.front>130);
   cycle.minGapMm=Math.min(cycle.minGapMm,h.min);
   max(cycle,'maxFrontMm',h.front,at);
   for(const name of digits){
    const gap=h.tips[name];
    if(!Number.isFinite(gap))throw Error('Missing distal samples for '+name);
    cycle.pads++;
    cycle[gap<0?'inside':gap<2?'near':'far']++;
    cycle.minTipMm=Math.min(cycle.minTipMm,gap);
    max(cycle.byTip,name,gap,at);
   }
  }
 }
 cycles.push(cycle);
}
const report={version:JSON.parse(require('node:fs').readFileSync('version.json')).version,cycles};
console.log(JSON.stringify(report,(_,v)=>typeof v==='number'?Number(v.toFixed(5)):v,2));
