'use strict';
const assert = require('node:assert/strict');
const test = require('node:test');
const fs = require('node:fs'), vm = require('node:vm');
const {D, R, scene} = require('./helpers/sidearm_sight.cjs');
D.Renderer = class {};
vm.runInThisContext(fs.readFileSync('src/realism-renderer.js', 'utf8'));

// Stitch UV and material seams by their actual decoded positions. Preserve the
// influences as well: a coincident corner with different weights opens in motion.
function surface(side) {
  const vertices=[], ids=new Map(), edges=new Map(), faces=[], splits=[];
  const skin=D.Realism.decode(D.PlayerHands.skin), nails=D.Realism.decode(D.PlayerHands.nails);
  function vertex(data, i) {
    const p=data.slice(i,i+3), key=p.join();
    const j=data.slice(i+8,i+12), w=data.slice(i+12,i+16);
    if (!ids.has(key)) {
      ids.set(key,vertices.length);
      vertices.push({p,j,w});
    } else {
      const v=vertices[ids.get(key)];
      if (j.some((x,k)=>x!==v.j[k]) || w.some((x,k)=>x!==v.w[k])) splits.push(key);
    }
    return ids.get(key);
  }
  for (const data of [skin,nails]) {
    for (let i=0; i<data.length; i+=48) {
      if (Math.sign(data[i])!==side) continue;
      const tri=[i,i+16,i+32].map(j=>vertex(data,j));
      faces.push(tri);
      for (let k=0; k<3; k++) {
        const a=tri[k], b=tri[(k+1)%3], key=a<b?a+','+b:b+','+a;
        if (!edges.has(key)) edges.set(key,{a,b,uses:0,winding:0,nails:0});
        const edge=edges.get(key);
        edge.uses++;
        edge.winding+=a<b?1:-1;
        if (data===nails) edge.nails++;
      }
    }
  }
  return {vertices,faces,splits,edges:[...edges.values()]};
}

function components(edges) {
  const graph=new Map();
  for (const {a,b} of edges) {
    if (!graph.has(a)) graph.set(a,[]);
    if (!graph.has(b)) graph.set(b,[]);
    graph.get(a).push(b);
    graph.get(b).push(a);
  }
  const groups=[];
  for (const root of graph.keys()) {
    const group=new Set([root]);
    for (const i of group) {
      for (const j of graph.get(i)) group.add(j);
      graph.delete(i);
    }
    groups.push(group);
  }
  return groups;
}

function loops(edges) {
  const degree=new Map();
  for (const {a,b} of edges) for (const i of [a,b]) degree.set(i,(degree.get(i)||0)+1);
  for (const d of degree.values()) assert.equal(d,2,'branched or open boundary');
  return components(edges);
}

const sub=(p,q)=>[p[0]-q[0],p[1]-q[1],p[2]-q[2]];
const distance=(p,q)=>Math.hypot(...sub(p,q));

function reload(sim, fraction, id) {
  const look=D.Appearance.presets.find(p=>p.id==='nomada').look;
  sim.appearance=look;
  sim.equipment=D.Equipment.initial();
  sim.equipWeapon(id);
  const e=sim.equipment;
  e.aimWeight=.2;
  e.handling.ready=1;
  e.handling.rifleAim=e.aimWeight;
  e.reloading=(1-fraction)*D.Equipment.get(id).reload;
  e.reloadId=id;
  const tracker=new D.MotionTracker(144);
  const track=actor=>tracker.update('player',actor,sim.time,false);
  const player=track(sim.player);
  const mount=D.WeaponHandling.present(sim,player);
  const actor=track(D.WeaponHandling.actor(player,mount,e));
  const neckDrop=D.CharacterFit.drop(look.neckLength);
  return D.DualQuaternion.pack(R.pose({...actor,neckDrop},sim.time).matrices);
}

for (const [side,hand] of [[-1,'L'],[1,'R']]) {
  const {vertices,edges,faces,splits}=surface(side);
  const point=i=>vertices[i].p;
  test(hand+' skin and nails use the same bones and weights on every seam',()=>{
    assert.equal(splits.length,0,'split influences near '+splits[0]);
  });

  test(hand+' hand has connected skin, five sewn nails and only a wrist opening',()=>{
    for (const face of faces) {
      const [a,b,c]=face.map(point);
      assert.ok(Math.hypot(...D.cross(sub(b,a),sub(c,a)))>1e-12,'collapsed triangle '+face);
    }
    for (const e of edges) {
      assert.ok(e.uses===1||e.uses===2,'non-manifold edge');
      if (e.uses===2) assert.equal(e.winding,0,'inconsistent winding');
    }
    assert.equal(components(edges).length,1);
    assert.equal(vertices.length-edges.length+faces.length,1,'unexpected handle or hole');
    const rim=edges.filter(e=>e.uses===1);
    assert.equal(loops(rim).length,1);
    assert.ok(rim.every(e=>!e.nails && point(e.a)[1]>.875 && point(e.b)[1]>.875));
    assert.equal(loops(edges.filter(e=>e.nails===1)).length,5);
  });

  test(hand+' long fingers remain separate and the thumb has its own web',()=>{
    // The long fingers must not fuse at the middle knuckles. The thumb
    // is shorter, so inspect it separately at the index knuckle.
    const below=y=>components(edges.filter(({a,b})=>point(a)[1]<y&&point(b)[1]<y));
    const tips=R.fingers[hand].map(f=>{
      let i=0;
      for (let j=1;j<vertices.length;j++) if (distance(point(j),f.tip)<distance(point(i),f.tip)) i=j;
      return i;
    });
    const sections=below(.774);
    const long=tips.slice(0,4).map(i=>sections.findIndex(group=>group.has(i)));
    assert.ok(!long.includes(-1),'missing fingertip');
    assert.equal(new Set(long).size,4,'long fingers fused');
    const thumb=below(.799).find(group=>group.has(tips[4]));
    assert.ok(thumb&&!tips.slice(0,4).some(i=>thumb.has(i)),'thumb fused to the palm too early');
  });

  for(const id of ['rifle','pistol'])test(id+' '+hand+' thumb web does not tear when the support hand changes grip',t=>{
    const sim=scene(id);
    const web=edges.filter(({a,b})=>[point(a),point(b)].some(p=>p[2]>.005&&p[1]>.79&&p[1]<.865));
    assert.ok(web.length);
    let worst=0, phase=0;
    for (const fraction of [.02,.17,.32,.52,.72,.945]) {
      const dq=reload(sim,fraction,id);
      const posed=vertices.map(v=>D.DualQuaternion.transform(dq,v.p,v.j,v.w));
      for (const {a,b} of web) {
        const growth=1000*(distance(posed[a],posed[b])-distance(point(a),point(b)));
        if (growth>worst) { worst=growth; phase=fraction; }
      }
    }
    t.diagnostic('maximum web edge growth '+worst.toFixed(3)+' mm at '+phase);
    assert.ok(worst<8,'thumb web stretches by '+worst+' mm');
  });
}
