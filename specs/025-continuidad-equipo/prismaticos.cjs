/* Sample the actual actor and optical prop from the checkout under test. */
'use strict';
const {D,R,scene,eyeBind}=require(process.cwd()+'/tests/helpers/sidearm_sight.cjs');
const {createHash}=require('node:crypto');
const s=scene('binoculars');
Object.assign(s.player,{x:4,z:36,yaw:0,y:0,vy:0,vx:0,vz:0,car:null,moveSpeed:0,walk:0,sprintBlend:0,seatBlend:0,seated:false,health:100});
D.WeaponHandling.beginEquip(s).ready=1;
const sub=(a,b)=>a.map((x,i)=>x-b[i]),round=x=>Number(x.toFixed(3));
const angle=(a,b)=>Math.acos(D.clamp(D.dot(D.normalize(a),D.normalize(b)),-1,1))*180/Math.PI;
const tracker=new D.MotionTracker(4);
function frame(profile,crouch,pitch,aim){
 s.appearance={...D.Appearance.presets.find(p=>p.id===profile).look,outfit:profile==='nomada'?0:1};
 Object.assign(s.equipment,{aimWeight:aim,pitch,aiming:false});
 s.player.crouch=crouch;
 tracker.clear();
 const track=p=>tracker.update('player',p,s.time,false);
 const player=track(s.player),m=D.WeaponHandling.present(s,player);
 const actor=track(D.WeaponHandling.actor(player,m,s.equipment)),q=R.pose(actor,s.time);
 const at=(name,p)=>{const i=R.ids[name];return R.transform(q.matrices.subarray(16*i,16*i+16),p||R.bones[i][2]);};
 const result={profile,crouch,pitch,aim,pose:createHash('sha256').update(q.matrices).digest('hex')};
 for(const k of ['L','R']){
  const side=k==='L'?-1:1;
  const wrist=at('hand'+k),elbow=at('forearm'+k),centre=at('hand'+k,[side*.2637,.827,.006]);
  const pose={bendDeg:round(angle(sub(wrist,elbow),sub(centre,wrist))),elbowOverWristZmm:round(1000*(elbow[2]-wrist[2]))};
  if(aim===1&&pitch===0){
   const eye=at('head',D.CharacterFit.point([side*eyeBind[0],eyeBind[1],eyeBind[2]],m.neckDrop));
   eye[0]+=s.player.x;eye[1]+=q.rootY;eye[2]+=s.player.z;
   pose.ocularOffsetMm=sub(m.point(side*.064,0,-.082),eye).map(v=>round(1000*v));
  }
  result[k]=pose;
 }
 return result;
}
const rows=[];
for(const profile of ['nomada','aurora']){
 for(const aim of [1,.904,.75,.5,.25,0])rows.push(frame(profile,0,0,aim));
 for(const [aim,pitch] of [[1,0],[.904,0],[.75,0],[.75,-.75],[0,0]])rows.push(frame(profile,1,pitch,aim));
}
console.log(JSON.stringify(rows,null,2));
