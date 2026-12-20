/* Procedural stereo sound. The mixer observes simulation time, travel and
   camera heading. It owns no gameplay data or persistent random stream. */
'use strict';
(function(D){
 const unit=x=>D.clamp(x,0,1);
 // +Z faces forward. At zero yaw the camera's screen-right axis is -X.
 function bearing(p,x,z,yaw){
  const dx=x-p.x,dz=z-p.z;
  return (-dx*Math.cos(yaw)+dz*Math.sin(yaw))/Math.max(2,Math.hypot(dx,dz));
 }
 const shots={
  pistol:[176,.15,2450],revolver:[142,.26,1710],smg:[205,.12,2950],
  shotgun:[105,.32,1170],rifle:[151,.20,2080],sniper:[128,.34,1800]
 };
 class Audio{
  constructor(){
   this.ctx=null;this.enabled=true;this.paused=false;this.music=false;this.volume=.5;
   this.voices=new Set();this.random=D.rng(7059);this.previous=null;
  }
  async start(){
   if(!this.ctx||this.ctx.state==='closed'){
    const AC=globalThis.AudioContext||globalThis.webkitAudioContext;if(!AC)return;
    try{this.ctx=new AC();this.buildGraph();}
    catch(_){
     // A failed permission or device initialization must not block play.
     const c=this.ctx;this.ctx=null;
     if(c&&c.state!=='closed')try{await c.close();}catch(_){}
     return;
    }
   }
   if(this.ctx.state==='suspended'||this.ctx.state==='interrupted'){
    try{await this.ctx.resume();}catch(_){/* Retry on a new gesture. */}
   }
  }
  buildGraph(){
   const c=this.ctx;
   this.voices.clear();this.previous=null;this.beds=[];
   this.master=c.createGain();this.master.gain.value=this.audible()?this.volume:0;
   this.master.connect(c.destination);
   this.mix=c.createDynamicsCompressor();
   this.mix.threshold.value=-14;this.mix.knee.value=9;this.mix.ratio.value=8;
   this.mix.attack.value=.003;this.mix.release.value=.18;
   this.mix.connect(this.master);
   this.radio=c.createGain();this.radio.gain.value=0;this.radio.connect(this.mix);
   // A shared noise table. Each impact and each side of the street starts
   // at a different position in the table. No new buffers in the frame loop.
   this.noise=c.createBuffer(1,c.sampleRate*4,c.sampleRate);
   const data=this.noise.getChannelData(0);
   for(let i=0;i<data.length;i++)data[i]=this.random()*2-1;
   this.engine=this.bed('sawtooth',39,170);
   this.exhaust=this.bed('triangle',20,100,-.12);
   this.tires=this.bed('noise',0,500);
   this.skid=this.bed('noise',0,2200,.08,3.2);
   this.traffic=this.bed('triangle',70,370);
   this.passBy=this.bed('noise',0,890);
   this.siren=this.bed('triangle',620,2100);
   this.charge=this.bed('sine',340,2600);
   this.rainL=this.bed('noise',0,2350,-.74);
   this.rainR=this.bed('noise',0,2720,.74);
   this.street=this.bed('noise',0,270,-.33);
   this.air=this.bed('noise',0,805,.37);
  }
  // The panner is optional on older WebKit. Keep a mono route to the bus.
  route(node,pan,bus){
   const c=this.ctx;
   if(!c.createStereoPanner){node.connect(bus);return null;}
   const p=c.createStereoPanner();p.pan.value=pan;node.connect(p);p.connect(bus);
   return p;
  }
  bed(type,hz,cut,pan=0,q=.72){
   const c=this.ctx,noise=type==='noise',src=noise?c.createBufferSource():c.createOscillator();
   if(noise){src.buffer=this.noise;src.loop=true;}
   else{src.type=type;src.frequency.value=hz;}
   const f=c.createBiquadFilter();f.type=noise?'bandpass':'lowpass';f.Q.value=q;f.frequency.value=cut;
   const g=c.createGain();g.gain.value=0;src.connect(f);f.connect(g);
   const p=this.route(g,pan,this.mix);
   if(noise)src.start(0,this.random()*3);else src.start();
   const bed={gain:g.gain,hz:src.frequency,cut:f.frequency,pan:p?.pan};
   this.beds.push(bed);return bed;
  }
  level(bed,gain,hz,cut,pan){
   const t=this.ctx.currentTime;
   bed.gain.setTargetAtTime(gain,t,.055);
   if(hz!=null)bed.hz.setTargetAtTime(hz,t,.075);
   if(cut!=null)bed.cut.setTargetAtTime(cut,t,.09);
   if(pan!=null&&bed.pan)bed.pan.setTargetAtTime(pan,t,.06);
  }
  audible(){return this.enabled&&!this.paused&&this.volume>0;}
  sync(){
   this.previous=null;
   if(!this.ctx)return;
   const t=this.ctx.currentTime,on=this.audible();
   this.master.gain.setTargetAtTime(on?this.volume:0,t,.009);
   if(!on){
    for(const bed of this.beds)bed.gain.setTargetAtTime(0,t,.01);
    for(const src of this.voices)src.stop(t+.04);
   }
  }
  pause(value){if(this.paused!==value){this.paused=value;this.sync();}}
  mute(value){this.enabled=!value;this.sync();}
  setVolume(value){this.volume=Number.isFinite(value)?unit(value):0;this.sync();}

  // Use the audio clock for both attack and decay, including delayed layers.
  // Each short voice owns and releases its private nodes.
  voice(type,hz,end,length,gain,delay,pan,bus){
   if(!this.ctx||!this.audible()||this.voices.size>=48||gain<=0)return;
   const c=this.ctx,t=c.currentTime+delay,noise=type==='noise';
   const src=noise?c.createBufferSource():c.createOscillator(),g=c.createGain();
   let f;
   if(noise){
    src.buffer=this.noise;f=c.createBiquadFilter();f.type='bandpass';f.frequency.value=hz;f.Q.value=.82;
    src.connect(f);f.connect(g);
   }else{
    src.type=type;src.frequency.setValueAtTime(hz,t);
    if(end)src.frequency.exponentialRampToValueAtTime(end,t+length*.72);
    src.connect(g);
   }
   const p=this.route(g,pan,bus||this.mix);
   g.gain.setValueAtTime(0,t);g.gain.linearRampToValueAtTime(gain,t+.003);
   g.gain.exponentialRampToValueAtTime(.0001,t+length);
   this.voices.add(src);
   src.onended=()=>{src.disconnect();f?.disconnect();g.disconnect();p?.disconnect();this.voices.delete(src);};
   if(noise)src.start(t,this.random()*2);else src.start(t);
   src.stop(t+length+.008);
  }
  tone(hz,length=.12,gain=.06,type='sine',end,delay=0,pan=0,bus){
   this.voice(type,hz,end,length,gain,delay,pan,bus);
  }
  burst(hz,length,gain,delay=0,pan=0,bus){
   this.voice('noise',hz,null,length,gain,delay,pan,bus);
  }
  latch(pitch,level,pan){
   this.burst(pitch*6,.055,level,0,pan);
   this.tone(pitch,.075,level*.26,'triangle',pitch*.79,.012,pan);
   this.burst(pitch*3,.078,level*.65,.029,pan);
  }
  shot(item){
   const [pitch,tail,edge]=shots[item]||shots.pistol,variation=.96+this.random()*.08;
   this.burst(edge*variation,.081,1.12);
   this.tone(pitch*variation,tail,.5,'triangle',50);
   this.burst(540,tail*1.35,.91,.009);
   this.burst(1570,tail*1.8,.32,.047,-.57);
   this.burst(790,tail*2.1,.26,.093,.61);
  }
  effect(name,sim,yaw=0){
   if(!this.ctx||!this.audible())return;
   const item=sim?.equipment?.selected;
   switch(name){
    case 'horn':
     this.tone(349,.5,.14,'triangle',343);this.tone(437,.45,.12,'triangle',433);
     this.burst(1340,.24,.12);break;
    case 'door':
     if(sim?.access){this.latch(331,.32,-.24);break;}
     this.burst(340,.24,.55);this.tone(119,.23,.25,'triangle',47);
     this.burst(2030,.082,.28,.033,.15);break;
    case 'reward':
     this.tone(523,.28,.08);this.tone(784,.44,.065,'sine',null,.095,.16);
     this.tone(988,.5,.03,'sine',null,.19,-.18);break;
    case 'crash':
     this.burst(435,.44,.96);this.tone(98,.37,.38,'triangle',32);
     this.burst(3230,.24,.51,.014,-.29);this.burst(1380,.38,.43,.09,.31);break;
    case 'equip':this.burst(740,.145,.3);this.latch(450,.24,.25);break;
    case 'reload':this.latch(item==='revolver'?630:360,.31,.14);break;
    case 'reloadDone':this.latch(540,.41,.2);this.tone(184,.11,.1,'triangle',93);break;
    case 'dry':this.latch(640,.38,.08);break;
    case 'shot':this.shot(item);break;
    case 'gauss':
     this.tone(1310,.54,.24,'triangle',49);this.burst(3300,.37,.77);
     this.tone(102,.37,.36,'sine',33);this.burst(760,.74,.45,.058,-.55);break;
    case 'emp':
     this.tone(840,.87,.2,'sine',56);this.tone(805,.77,.11,'sine',48,.03,-.4);
     this.burst(1600,.94,.43,.05,.27);break;
    case 'swing':
    case 'throw':
     this.burst(670,.24,.42,0,-.49);this.burst(item==='blade'?2960:1280,.16,.26,.057,.48);break;
    case 'launch':
     this.tone(136,.36,.32,'triangle',29);this.burst(390,.55,1.1);this.burst(1730,.51,.51,.051,.2);break;
    case 'explosion':{
     const effects=sim?.weaponEffects;
     let blast;
     for(let i=(effects?.length||0)-1;i>=0;i--){
      if(effects[i].kind==='blast'){blast=effects[i].point;break;}
     }
     const x=blast?.[0],z=blast?.[2],p=sim?.player;
     const dist=blast?Math.hypot(x-p.x,z-p.z):0;
     const pan=blast?bearing(p,x,z,yaw):0,v=1/(1+dist*.041),delay=Math.min(.65,dist/343);
     this.burst(1210,.51,1.4*v,delay,pan);this.tone(88,.83,.48*v,'sine',24,delay,pan);
     this.burst(293,1.36,1.25*v,delay+.031,pan*.71);this.burst(875,1.21,.43*v,delay+.145,-pan*.42);break;
    }
   }
  }
  footstep(sim,side,landing,rain){
   const p=sim.player,f=D.NaturalMotion?.foot(p,side?'R':'L'),c=Math.cos(p.yaw),s=Math.sin(p.yaw);
   const x=f?p.x+f.x*c+f.z*s:p.x,z=f?p.z-f.x*s+f.z*c:p.z;
   const material=D.streetMaterial?.(sim.world,x,z);
   const soft=material===4,road=material===2,pan=landing?0:side?-.16:.16;
   const weight=(landing?1.65:.53+.47*unit(p.moveSpeed/5))*(1-(p.crouch||0)*.43);
   const pitch=.91+.18*this.random();
   this.tone((soft?84:119)*pitch,.126,.18*weight,'sine',43,0,pan);
   this.burst((soft?620:road?1490:2380)*pitch,soft?.22:.095,.48*weight,0,pan);
   this.burst((soft?2530:860)*pitch,.146,.27*weight,.043,pan);
   if(rain>0)this.burst(3690*pitch,.21,.31*weight*rain,.016,pan);
  }
  // Read the current animation phase. Changing equipment or losing input
  // cannot leave a timer that plays an insertion after reload cancellation.
  movement(sim,prev,rain){
   const p=sim.player,e=sim.equipment;
   if(p.car==null&&!sim.access&&!p.transition&&!(p.dodge>0)&&p.grounded){
    const step=Math.floor(p.walk/Math.PI);
    if(!prev.grounded&&p.landing>0)this.footstep(sim,0,true,rain);
    else if(prev.grounded&&p.moveSpeed>.18&&step>Math.floor(prev.walk/Math.PI))this.footstep(sim,step%2,false,rain);
   }
   if(e?.reloading>0&&e.reloadId===prev.reloadId){
    const duration=D.Equipment?.get(e.reloadId)?.reload;
    if(!duration)return;
    const crossed=t=>prev.left>duration*(1-t)&&e.reloading<=duration*(1-t);
    if(crossed(.24)){this.burst(1040,.29,.36,0,-.25);this.latch(320,.18,-.18);}
    if(crossed(.57))this.latch(e.reloadId==='revolver'?797:490,.25,-.2);
    if(crossed(.82)){this.tone(165,.127,.14,'triangle',63);this.latch(375,.38,-.06);}
   }
  }
  drive(car,speed,accel,rain,time){
   const powered=car&&!(car.empUntil>time);
   // A speed-based gear approximation for sound only. Smooth the rev drop
   // on changes and keep tire noise independent of the engine during EMP.
   const gear=speed<9?0:speed<17?1:speed<27?2:3;
   const hz=34+[10,6.2,4.3,3.2][gear]*speed+unit(accel/8)*10+Math.sin(time*4)*.7;
   const load=unit(.22+speed/70+accel/19);
   this.level(this.engine,powered?.078+load*.082:0,hz,125+hz*1.4+load*340);
   this.level(this.exhaust,powered?.065+load*.07:0,hz*.503,90+hz);
   this.level(this.tires,unit(speed/27)*(.13+rain*.14),null,430+speed*21+rain*1230);
   const lock=car?.brake?unit((speed-4)/13):0,slip=unit(Math.abs(car?.steerAngle||0)*speed*.14-.44);
   this.level(this.skid,Math.max(lock,slip)*(.3-rain*.11),null,1420+speed*43);
  }
  streetMix(sim,car,yaw,rain){
   const p=sim.player,time=sim.time;
   let patrol,pass,cops=100,near=54;
   for(const v of sim.cars){
    if(v===car||v.empUntil>time)continue;
    const d=D.distance(v,p);
    if(sim.wanted&&v.police&&!v.stolen&&d<cops){patrol=v;cops=d;}
    if(!v.parked&&Math.abs(v.speed)>1&&d<near){pass=v;near=d;}
   }
   const pan=pass?bearing(p,pass.x,pass.z,yaw):0;
   const radial=pass?pass.speed*((p.x-pass.x)*Math.sin(pass.yaw)+(p.z-pass.z)*Math.cos(pass.yaw))/Math.max(near,1):0;
   const speed=pass?Math.abs(pass.speed):0,weight=(car?.56:1)*(1-near/54)**2;
   this.level(this.traffic,.055*weight,(47+speed*3.2)*343/(343-D.clamp(radial,-55,55)),330+speed*21,pan);
   this.level(this.passBy,(.06+.005*speed+.06*rain)*weight,null,470+speed*49,pan);
   this.level(this.siren,.083*(1-cops/100),693+Math.sin(time*4.5)*213,null,patrol?bearing(p,patrol.x,patrol.z,yaw):0);
   const grass=D.streetMaterial?.(sim.world,p.x,p.z)===4;
   this.level(this.street,(grass?.021:.054)*(car?.4:1),null,221+Math.sin(time*.27)*41);
   this.level(this.air,(grass?.065:.024)*(car?.4:1),null,690+Math.sin(time*.53)*170);
   const cut=car?890:2530;
   this.level(this.rainL,.083*rain,null,cut+Math.sin(time*1.2)*137);
   this.level(this.rainR,.081*rain,null,cut+Math.cos(time*1.1)*172);
   this.level(this.charge,.052*(sim.equipment?.charge||0),327+860*(sim.equipment?.charge||0));
  }
  playRadio(beat){
   const bass=[65.41,55,77.78,58.27][Math.floor(beat/8)%4],i=beat%8;
   if(i===0||i===5)this.tone(125,.31,.16,'sine',42,0,0,this.radio);
   if(i%2===0)this.tone(bass*(i===6?1.5:1),.52,.073,'triangle',null,.018,.09,this.radio);
   if(i%4===2)this.burst(1670,.21,.31,.015,-.08,this.radio);
   if(i%2)this.burst(6400,.114,.094,0,.36,this.radio);
   if(i===1||i===6)for(const [j,k]of [2,2.4,3.5].entries())this.tone(bass*k,.87,.038,'sine',null,j*.014,j*.43-.43,this.radio);
  }
  update(sim,paused,rain=0,yaw=sim.player.yaw){
   this.pause(paused);
   if(!this.ctx||!this.audible())return;
   const p=sim.player,car=p.car==null?null:sim.actor(),speed=car?Math.abs(car.speed):0;
   const prev=this.previous,t=sim.time,dt=prev?t-prev.t:0,wet=unit(rain);
   const continuous=prev&&prev.sim===sim&&dt>=0&&dt<=.3&&Math.hypot(p.x-prev.x,p.z-prev.z)<15;
   const accel=continuous&&dt>0&&prev.car===car?(speed-prev.speed)/dt:0;
   this.drive(car,speed,accel,wet,t);this.streetMix(sim,car,yaw,wet);
   this.radio.gain.setTargetAtTime(this.music?1:0,this.ctx.currentTime,.025);
   const beat=Math.floor(t*3.2);
   let nextDrop=continuous?prev.nextDrop:t+.14;
   if(wet>0&&t>=nextDrop){
    // Wider, brighter splashes outdoors. Shorter roof taps while seated.
    const pan=this.random()*1.8-.9;
    this.burst((car?830:2530)*(1+this.random()),car?.071:.114,wet*(.06+.11*this.random()),0,pan);
    nextDrop=t+(.096+this.random()*.18)/Math.max(.25,wet);
   }
   if(continuous){
    if(prev.car===car)this.movement(sim,prev,wet);
    if(beat!==prev.beat&&this.music)this.playRadio(beat);
   }
   this.previous={sim,car,t,speed,beat,nextDrop,x:p.x,z:p.z,walk:p.walk,grounded:p.grounded,
    reloadId:sim.equipment?.reloadId,left:sim.equipment?.reloading};
  }
 }
 D.Audio=Audio;
})(DC);
