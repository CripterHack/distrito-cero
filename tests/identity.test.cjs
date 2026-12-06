'use strict';
const {test}=require('node:test'),a=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm');
for(const n of ['core','world','frontier-world','police','simulation','dynamics','interactions','frontier-simulation','occupancy','appearance','save-store']){const f=__dirname+'/../src/'+n+'.js';if(fs.existsSync(f))vm.runInThisContext(fs.readFileSync(f,'utf8'));}
const memory=()=>{const data=new Map();return{getItem:k=>data.get(k)??null,setItem:(k,v)=>data.set(k,String(v)),removeItem:k=>data.delete(k),data}};
const state=()=>new DC.Simulation(new DC.World()).serialize();
const store=()=>new DC.SaveStore(memory());
test('appearance has four distinct editable presets, without runtime dependencies',()=>{a.equal(DC.Appearance.presets.length,4);a.equal(new Set(DC.Appearance.presets.map(x=>JSON.stringify(x.look))).size,4);});
test('appearance is bounded and rejects nonfinite shapes, unknown colors and future schemas',()=>{const A=DC.Appearance;a.ok(A.valid(A.default()));for(const q of [{...A.default(),build:NaN},{...A.default(),face:Infinity},{...A.default(),skin:99},{...A.default(),version:20},{...A.default(),hairStyle:-1}])a.equal(A.valid(q),false);});
test('appearance copies do not share mutable state',()=>{const x=DC.Appearance.default(),y=DC.Appearance.default();x.skin=4;a.notEqual(x.skin,y.skin);});
test('appearance and name survive the full game save and restore',()=>{const s=new DC.Simulation(new DC.World());s.setIdentity('Río',DC.Appearance.presets[2].look);s.cash=4210;const t=new DC.Simulation(new DC.World());a.equal(t.restore(s.serialize()),true);a.deepEqual(t.appearance,s.appearance);a.equal(t.characterName,'Río');a.equal(t.cash,4210);});
test('legacy saves adopt a default appearance without removing other progress',()=>{const s=state();delete s.identity;s.story=4;const t=new DC.Simulation(new DC.World());a.ok(t.restore(s));a.equal(t.story,4);a.ok(DC.Appearance.valid(t.appearance));});
test('invalid identity cannot partly restore progress or world seed',()=>{const s=new DC.Simulation(new DC.World()),before=s.serialize(),bad=state();bad.identity={version:1,name:'x',look:{version:999}};bad.horizon.seed=501;bad.cash=700;a.equal(s.restore(bad),false);a.equal(s.world.seed,before.horizon.seed);a.equal(s.cash,before.cash);});
test('two named slots keep progress and appearance independent',()=>{const b=store(),x=state(),y=state();x.cash=201;y.cash=900;y.identity.look=DC.Appearance.presets[1].look;const one=b.create('Ciudad',x),two=b.create('Campo',y);a.notEqual(one.id,two.id);a.equal(b.get(one.id).data.cash,201);a.equal(b.get(two.id).data.cash,900);a.notDeepEqual(b.get(one.id).data.identity.look,b.get(two.id).data.identity.look);});
test('identical display names never identify a slot',()=>{const b=store(),x=b.create('Mi partida',state()),y=b.create('Mi partida',state());a.notEqual(x.id,y.id);a.equal(b.list().length,2);});
test('slot update touches only its id and requires a current revision',()=>{const b=store(),x=b.create('A',state()),y=b.create('B',state()),prior=b.get(y.id);const data=state();data.cash=315;const r=b.update(x.id,data,x.revision);a.equal(r.revision,x.revision+1);a.deepEqual(b.get(y.id),prior);a.throws(()=>b.update(x.id,state(),x.revision),/modificada|conflicto/i);});
test('rename changes only metadata and updates revision',()=>{const b=store(),x=b.create('A',state());const y=b.rename(x.id,'Ruta rural',x.revision);a.equal(y.name,'Ruta rural');a.deepEqual(y.data,x.data);a.equal(y.revision,2);});
test('duplicate copies an isolated snapshot and deleting it preserves the original',()=>{const b=store(),x=b.create('A',state()),y=b.duplicate(x.id,'Otra ruta');const z=b.get(y.id);z.data.cash=123;b.update(z.id,z.data,z.revision);a.notEqual(b.get(x.id).data.cash,123);b.remove(y.id,2);a.equal(b.list().length,1);});
test('malformed imports cannot append or change the catalogue',()=>{const b=store();b.create('A',state());const before=b.raw();a.throws(()=>b.create('B',{version:1,player:{x:NaN}}));a.equal(b.raw(),before);});
test('quota failure leaves all previous data intact',()=>{const m=memory(),b=new DC.SaveStore(m);b.create('A',state());const before=b.raw();m.setItem=()=>{throw new Error('QuotaExceededError')};a.throws(()=>b.create('B',state()),/espacio|almacenamiento/i);a.equal(b.raw(),before);});
test('unreadable catalogue is not silently replaced',()=>{const m=memory();m.setItem(DC.SaveStore.KEY,'broken');const b=new DC.SaveStore(m);a.throws(()=>b.list(),/dañado|inválid/i);a.throws(()=>b.create('B',state()));a.equal(m.getItem(DC.SaveStore.KEY),'broken');});
test('read denial and write denial are explicit failures',()=>{const b=new DC.SaveStore({getItem(){throw new Error('SecurityError')},setItem(){throw new Error('SecurityError')}});a.throws(()=>b.list(),/almacenamiento/i);});
test('legacy migration is non-destructive and idempotent',()=>{const m=memory(),s=state();delete s.identity;m.setItem(DC.SaveStore.LEGACY,JSON.stringify(s));const b=new DC.SaveStore(m);a.ok(b.migrateLegacy());a.equal(b.list().length,1);b.migrateLegacy();a.equal(b.list().length,1);a.equal(JSON.parse(m.getItem(DC.SaveStore.LEGACY)).cash,s.cash);});
test('migration tombstone prevents resurrection after user deletes last migrated slot',()=>{const m=memory();m.setItem(DC.SaveStore.LEGACY,JSON.stringify(state()));const b=new DC.SaveStore(m);b.migrateLegacy();const x=b.list()[0];b.remove(x.id,x.revision);b.migrateLegacy();a.equal(b.list().length,0);});
test('twelve slot limit does not overwrite an existing slot',()=>{const b=store();for(let i=0;i<12;i++)b.create('P'+i,state());const before=b.raw();a.throws(()=>b.create('extra',state()),/12/);a.equal(b.raw(),before);});
test('names normalize whitespace, limit length, preserve accents and reject empty',()=>{const b=store(),x=b.create('  Río   norte  ',state());a.equal(x.name,'Río norte');a.throws(()=>b.rename(x.id,' ',x.revision));a.equal(b.create('x'.repeat(120),state()).name.length,48);});
test('validated JSON snapshot cannot change through caller references',()=>{const b=store(),s=state(),r=b.create('A',s);s.cash=3;r.data.cash=4;a.notEqual(b.get(r.id).data.cash,3);a.notEqual(b.get(r.id).data.cash,4);});

test('bulk restore preserves all named snapshots with new ids',()=>{const b=store();b.create('A',state());const t=state();t.identity.name='Noa';t.horizon.seed=918;t.cash=555;b.create('B',t);const bundle=b.exportAll(),c=store();c.createMany(bundle.slots);a.deepEqual(c.exportAll().slots.map(x=>[x.name,x.data.cash,x.data.identity.name,x.data.horizon.seed]).sort(),bundle.slots.map(x=>[x.name,x.data.cash,x.data.identity.name,x.data.horizon.seed]).sort());a.ok(c.list().every(x=>!b.get(x.id)));});
test('one bad snapshot rejects entire bulk import before write',()=>{const b=store();b.create('A',state());const bytes=b.raw();a.throws(()=>b.createMany([{name:'B',data:state()},{name:'C',data:{version:9}}]));a.equal(b.raw(),bytes);});
test('bulk quota rejection cannot evict saved slots',()=>{const b=store();for(let i=0;i<11;i++)b.create('N'+i,state());const bytes=b.raw();a.throws(()=>b.createMany([{name:'B',data:state()},{name:'C',data:state()}]),/12/);a.equal(b.raw(),bytes);});
test('volume morph keeps fingertip bones, soles, and height unchanged',()=>{for(const build of[-1,0,1])for(const mat of[22,41,34])for(const p of[[.24,.73,.03],[-.12,.015,.16]])a.deepEqual(DC.Appearance.shapePoint(p,mat,build,1),p);for(const mat of[31,32,40])for(const p of[[.15,1.1,.14],[-.1,1.6,.06],[.13,.45,.1]])a.equal(DC.Appearance.shapePoint(p,mat,1,1)[1],p[1]);});
test('shape controls produce finite bounded changes distinct from material tint',()=>{const A=DC.Appearance;for(let i=0;i<100;i++){const p=[Math.sin(i)*.3,(i%20)*.1,Math.cos(i)*.18];for(const mat of[31,32,40]){const q=A.shapePoint(p,mat,1,1);a.ok(q.every(Number.isFinite));a.ok(Math.hypot(...q.map((v,j)=>v-p[j]))<.12);}}a.notDeepEqual(A.shapePoint([.12,1.1,.1],31,-1,0),A.shapePoint([.12,1.1,.1],31,1,0));});
test('actor profile does not replace saved player identity with NPC tint',()=>{const s=new DC.Simulation(new DC.World());s.setIdentity('Yo',DC.Appearance.presets[2].look);a.deepEqual(DC.Appearance.actorLook({variant:923,skin:[0,0,0]},true,s),s.appearance);a.notDeepEqual(DC.Appearance.actorLook({variant:1}),DC.Appearance.actorLook({variant:3}));});

test('older v1 looks gain the urban cut without replacing their colors, shape or progress',()=>{
 const look={...DC.Appearance.presets[2].look,coat:5,pants:3,neckLength:.82,hairStyle:8};
 delete look.outfit;
 const saved=state();saved.cash=735;saved.identity={version:1,name:'Alba',look};
 const imported=store().create('Histórica',saved).data;
 a.equal(imported.identity.version,1);
 a.equal(imported.cash,735);
 a.deepEqual(imported.identity.look,{...look,outfit:0});
 a.equal(DC.Appearance.default().outfit,0);
 a.equal(Object.hasOwn(look,'outfit'),false);
});

test('both outfit cuts survive a v1 round trip and malformed values cannot change a slot',()=>{
 const b=store(),saved=state();
 for(const outfit of [0,1]){
  saved.identity.look.outfit=outfit;
  a.equal(b.create('Corte '+outfit,saved).data.identity.look.outfit,outfit);
 }
 const raw=b.raw();
 for(const outfit of [-1,2,.5,'0',null,true]){
  a.equal(DC.Appearance.valid({...DC.Appearance.default(),outfit}),false);
  saved.identity.look.outfit=outfit;
  a.throws(()=>b.create('Inválida',saved));
  a.equal(b.raw(),raw);
 }
});
