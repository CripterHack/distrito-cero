'use strict';
const test=require('node:test'),assert=require('node:assert/strict');
const fs=require('node:fs'),vm=require('node:vm');
for(const name of ['core','world','frontier-world','police','simulation','dynamics','interactions',
 'frontier-simulation','occupancy','appearance','weapon-handling','equipment','equipment-simulation',
 'save-store','character-fit','character-motion']){
 const file=__dirname+'/../src/'+name+'.js';
 vm.runInThisContext(fs.readFileSync(file,'utf8'),{filename:file});
}

const dt=1/60;
function walkTo(s,x,z){
 const goal={x,z};
 const limit=Math.ceil((DC.distance(s.player,goal)/5+4)/dt);
 for(let i=0;i<limit && DC.distance(s.player,goal)>=1.5;i++){
  const {x:px,z:pz}=s.player;
  s.step(dt,{throttle:1,sprint:true,lookYaw:Math.atan2(x-px,z-pz)});
  assert.ok(DC.distance(s.player,{x:px,z:pz})<.25,'unexpected jump or respawn');
 }
 assert.ok(DC.distance(s.player,goal)<1.5,'could not reach '+JSON.stringify(goal));
}

test('La Frecuencia to both endings preserves pursuit, inventory and a single payout per saved branch',t=>{
 // One synthetic checkpoint outside interaction range. All motion after loading
 // uses simulation input, including the escape from Vértice to the docks.
 const file=require('../specs/004-vertical-slice/antes-de-la-terminal.json');
 assert.equal(file.format,'distrito-cero-slot');
 assert.equal(file.version,1);
 const start=file.data,terminal=DC.stories[4],dock=DC.stories[5];
 assert.equal(start.story,4);
 assert.equal(start.equipment.selected,'binoculars');
 assert.equal(start.equipment.ammo.pistol.loaded,8);
 const bytes=new Map();
 const store=()=>new DC.SaveStore({getItem:k=>bytes.get(k)??null,setItem:(k,v)=>bytes.set(k,String(v))});
 const load=id=>{
  const data=store().get(id).data;
  const sim=new DC.Simulation(new DC.World(1337));
  assert.equal(sim.restore(data),true);
  assert.equal(DC.distance(sim.player,data.player),0);
  const restored=sim.serialize();
  assert.deepEqual(restored.identity,start.identity);
  assert.deepEqual(restored.equipment,start.equipment);
  return sim;
 };
 const slot=store().create(file.name,start);
 let s=load(slot.id);
 assert.notEqual(s.getContext()?.action,'story');
 for(let i=0;i<100;i++)s.step(dt,{throttle:1,lookYaw:0});
 assert.equal(s.getContext().action,'story');
 s.interact('use');
 for(let i=0;i<180;i++)s.step(dt);
 assert.ok(s.uploading && s.upload>0 && s.upload<12);
 const partial=store().create('En curso',s.serialize(),{activate:false});
 const interrupted=load(partial.id);
 assert.equal(interrupted.story,4);
 assert.equal(interrupted.cash,start.cash);
 assert.equal(interrupted.heat,s.heat);
 assert.equal(interrupted.uploading,false);
 assert.equal(interrupted.upload,0);
 assert.equal(interrupted.ending,null);
 assert.equal(interrupted.getContext().action,'story');
 assert.equal(store().active().id,slot.id);

 // Save manually 24 ticks after the automatic save event. The timing of the
 // checkpoint affects the search. Do not change heat or NPCs to force an escape.
 for(let i=0;i<540;i++)s.step(dt);
 assert.equal(s.story,5);
 assert.equal(s.cash,start.cash+900);
 assert.ok(s.wanted>0);
 assert.equal(s.events.filter(e=>e.kind==='save').length,1);
 for(let i=0;i<24;i++)s.step(dt);
 const heat=s.heat;
 store().update(slot.id,s.serialize(),slot.revision);
 s=load(slot.id);
 assert.deepEqual(s.storyTarget(),dock);
 assert.equal(s.heat,heat);
 assert.ok(s.wanted>0 && !s.uploading);
 walkTo(s,terminal.x,-84);
 walkTo(s,dock.x,-84);
 walkTo(s,dock.x,dock.z);
 assert.equal(s.wanted,0);
 assert.equal(s.stats.escapes,1);
 assert.equal(s.cash,start.cash+900);
 assert.equal(s.getContext().action,'story');
 t.diagnostic('Approach and escape: '+s.stats.distance.toFixed(2)+' m, '+s.time.toFixed(2)+' simulation seconds, heat '+heat.toFixed(2)+' to '+s.heat);
 const before=store().create('Antes de decidir',s.serialize());
 const outcomes=[];
 for(const [choice,ending,reward] of [[0,'publicado',2400],[1,'vendido',5000]]){
  const branch=store().duplicate(before.id,ending);
  const run=load(branch.id);
  run.interact('use');
  const dialog=run.events.find(e=>e.kind==='dialog');
  assert.match(dialog.choices[choice],choice===0?/Publicar/:/Vender/);
  run.confirmStory(choice);
  run.confirmStory(1-choice);
  assert.equal(run.events.filter(e=>e.kind==='save').length,1);
  store().update(branch.id,run.serialize(),branch.revision);
  outcomes.push({id:branch.id,ending,reward});
 }
 for(const {id,ending,reward} of outcomes){
  const completed=load(id);
  assert.equal(completed.story,6);
  assert.equal(completed.ending,ending);
  assert.equal(completed.storyTarget(),null);
  assert.notEqual(completed.getContext()?.action,'story');
  assert.equal(completed.cash,before.data.cash+reward);
  t.diagnostic(ending+' persisted, $'+completed.cash);
 }
 assert.deepEqual(store().get(before.id),before);
});
