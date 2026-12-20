'use strict';
// Measure both builds with the same reader, resolving game modules from cwd.
const {D,scene,read,eyes,cycle}=require('../../tests/helpers/optics-motion.cjs');
const {readFileSync}=require('node:fs');
const s=scene('binoculars'),samples=[],cycles=[];
for(const neckLength of [-1,0,1])for(const crouch of [0,1])for(const pitch of [-.75,-.3,0,.3,.75]){
 s.appearance.neckLength=neckLength;
 Object.assign(s.player,{x:9,z:27,crouch,yaw:crouch?1.32:-.7});
 Object.assign(s.equipment,{pitch,aimWeight:1});
 D.WeaponHandling.beginEquip(s).ready=1;
 const eyes=read(s).map(({miss,depth,bend})=>({miss,depth,bend}));
 samples.push({neckLength,crouch,pitch,eyes});
}
s.appearance.neckLength=0;
for(const crouch of [0,1])for(const pitch of [-.75,0,.75])cycles.push(cycle(s,crouch,pitch));
const report={version:JSON.parse(readFileSync('version.json')).version,eyes,samples,cycles};
console.log(JSON.stringify(report,(key,v)=>{
 if(typeof v!=='number')return v;
 if(!Number.isFinite(v))throw Error('Invalid measurement: '+key);
 return Number(v.toFixed(6));
},2));
