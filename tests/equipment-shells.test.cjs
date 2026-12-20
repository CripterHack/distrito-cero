'use strict';
const test=require('node:test'),assert=require('node:assert/strict');
const fs=require('node:fs'),vm=require('node:vm');
for(const module of ['core','equipment','equipment-geometry'])vm.runInThisContext(fs.readFileSync('src/'+module+'.js','utf8'));
const D=globalThis.DC;
const items=['pistol','revolver','smg','rifle','sniper','shotgun'];
const geometry=Object.fromEntries(items.map(id=>[id,D.EquipmentGeometry.build(id)]));

// Probe the rendered triangles. A support has to fill the interval, not
// merely touch the same screen pixels from a particular camera angle.
function gaps(id,axis,u,v,lo,hi){
 const hits=[],i=(axis+1)%3,j=(axis+2)%3;
 for(const {data:g} of geometry[id]){
  for(let k=0;k<g.length;k+=24){
   const du=u-g[k+i],dv=v-g[k+j],ux=g[k+i+8]-g[k+i],vx=g[k+j+8]-g[k+j],uy=g[k+i+16]-g[k+i],vy=g[k+j+16]-g[k+j];
   const area=ux*vy-uy*vx;
   if(Math.abs(area)<1e-13)continue;
   const a=(du*vy-dv*uy)/area,b=(dv*ux-du*vx)/area;
   if(a<=0||b<=0||a+b>=1)continue;
   const t=k+axis;
   hits.push([g[t]*(1-a-b)+g[t+8]*a+g[t+16]*b,-Math.sign(area)]);
  }
 }
 let depth=0,tail=lo,space=0;
 for(const [t,sign] of hits.sort((a,b)=>a[0]-b[0])){
  if(!depth)space+=Math.max(0,Math.min(t,hi)-tail);
  tail=Math.max(tail,t);
  depth+=sign;
  assert.ok(depth>=0,id+' invalid winding');
 }
 assert.equal(depth,0,id+' probe hit an edge');
 return space+Math.max(0,hi-tail);
}
for(const id of items.filter(item=>item!=='sniper')){
 const sidearm=['pistol','revolver'].includes(id);
 test(id+' has continuous support under both visible sight marks',()=>{
  const front=gaps(id,1,(sidearm?.22:.42)+.00083,.00237,.021,.076);
  const rear=gaps(id,1,-.00921,.00237,.021,.072);
  assert.ok(Math.max(front,rear)<1e-6,JSON.stringify({id,front,rear}));
 });
}
for(const id of ['pistol','revolver']){
 test(id+' joins the forward housing and retains no floating side plates',()=>{
  const span=gaps(id,2,.00813,.02077,.14,.24);
  const sides=gaps(id,0,-.00435,.05121,-.029,.029);
  assert.ok(span<1e-6&&sides<1e-6,JSON.stringify({id,span,sides}));
  for(const p of geometry[id]){
   for(let i=0;i<p.data.length;i+=8){
    const [x,y,z]=p.data.subarray(i,i+3);
    if(y<0&&z>.031&&z<.13)assert.ok(Math.abs(x)<(id==='pistol'?.031:.05701),id+' detached panel');
   }
  }
 });
}
test('all six cases have faceted highlights along the upper silhouette',()=>{
 for(const id of items){
  const edges=new Set();
  for(const {data} of geometry[id]){
   for(let k=0;k<data.length;k+=8){
    const [x,y,z,nx,ny]=data.subarray(k,k+5);
    if(y>.038&&Math.abs(nx)>.2&&ny>.25&&ny<.95&&z>-.04&&z<.27)edges.add(z);
   }
  }
  assert.ok(edges.size>=4,id+' lacks distinct upper bevels');
 }
});

test('only equipment metal requests its brushed finish, also on the moving magazine',()=>{
 D.Renderer=class {};
 vm.runInThisContext(fs.readFileSync('src/equipment-renderer.js','utf8'));
 const r=Object.create(D.EquipmentRenderer.prototype),seen=new Set();
 const parts=geometry.pistol.map((part,key)=>({...part,key,count:part.data.length/24}));
 r.equipmentMeshes=new Map([['pistol',parts]]);
 r.add=(_list,key,...args)=>{
  const detail=args[11],part=parts[key];
  assert.equal(detail,part.material===3?204:0);
  seen.add(part.role);
 };
 const sim={equipment:{selected:'pistol',recoil:0}};
 r.drawEquipment(sim,{partTransform:()=>({origin:[0,0,0],yaw:0,rx:0,roll:0})});
 assert.deepEqual([...seen].sort(),['body','grip','magazine']);
});

test('every generated equipment silhouette fits the selector and detail view',()=>{
 for(const {id} of D.Equipment.catalog){
  if(['unarmed','binoculars'].includes(id))continue; // Dedicated artwork.
  const svg=D.EquipmentGeometry.icon(id),points=[];
  assert.match(svg,/viewBox="0 0 160 64"/);
  for(const match of svg.matchAll(/<rect x="([^"]+)" y="([^"]+)" width="([^"]+)" height="([^"]+)"/g)){
   const [x,y,w,h]=match.slice(1).map(Number);
   points.push([x,y],[x+w,y+h]);
  }
  for(const [,polygon] of svg.matchAll(/<polygon points="([^"]+)"/g)){
   points.push(...polygon.split(' ').map(v=>v.split(',').map(Number)));
  }
  assert.ok(points.length>0);
  for(const [x,y] of points)assert.ok(x>=2&&x<=158&&y>=2&&y<=62,id+' clipped at '+x+', '+y);
 }
});

test('both optic rings are seated on the sniper rail',()=>{
 const supports=[.00783,.18683].map(z=>gaps('sniper',1,z,.00237,.058,.118));
 assert.ok(Math.max(...supports)<1e-6,JSON.stringify({supports}));
});
