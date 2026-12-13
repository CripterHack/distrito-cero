// Bound every face triangle between samples in the bind pose.
// The unposed result depends on build/neck only via .055*build + .09*neck,
// on face via a monotone cubic spanning [-1,1], and on neckLength via drop.
// Use double precision here. The WebGL test separately checks shader precision.
'use strict';
const assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm');
const ctx=vm.createContext({DC:{Renderer:class {},Simulation:class {}},atob});
for(const name of ['core','character-fit','character-motion','skin-rig','hero-asset','realism-renderer','appearance'])
 vm.runInContext(fs.readFileSync('src/'+name+'.js','utf8'),ctx);
const {Appearance:A,Realism:R,HeroAsset,CharacterFit:F}=ctx.DC;
const data=R.decode(HeroAsset.parts.find(p=>p.name==='face'));
R.fitFace(data);
// Refuse a vacuous pass if the asset, support or cervical map changes.
assert.equal(data.length,9672*3*16);
assert.equal(A.faceRegions.length,8);
for(const [cx,cy,cz,rx,ry,rz,ox,oy,oz,dx] of A.faceRegions){
 assert.ok(rx>0&&ry>0&&rz>0&&cy-ry>=1511&&cy+ry<=1655);
 assert.ok(cx>=rx||(ox===0&&dx===0));
}
assert.ok(F.drop(-1)<F.high-F.low-.008 && F.drop(1)>=0);
assert.equal(F.low,1.447);assert.equal(F.high,1.550);
const axes=[0,1,2],sub=(a,b)=>a.map((x,i)=>x-b[i]);
const cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]];
const dot=(a,b)=>a.reduce((s,v,i)=>s+v*b[i],0);
const points=new Map();
function point(index){
 const p=Array.from(data.subarray(index,index+3)),key=p.join(',');
 if(points.has(key))return points.get(key);
 // For a cervical scale t, the source point is affine in t. Each
 // squared radial weight max(0,1-|q|²)² has Hessian norm <= 8.
 // Linear interpolation over length h errs by <= h²/8 times the
 // maximum second derivative. Bound each component independently.
 const [x,y,z]=p,err=[0,0,0];
 if(y>1.446&&y<1.615&&(z<.092||y<1.549)){
  for(const [cx,cy,cz,rx,ry,rz,ox,oy,oz,dx,dy,dz] of A.faceRegions){
   const sx=145*Math.abs(x),sz=145*Math.abs(z+.01);
   if(Math.abs(Math.abs(x)*1000-cx)>rx+sx||Math.abs(y*1000-cy)>ry||Math.abs(z*1000-cz)>rz+sz)continue;
   const q2=(sx/rx)**2+(sz/rz)**2;
   for(const i of axes)err[i]+=.001*q2*(Math.abs([ox,oy,oz][i])+Math.abs([dx,dy,dz][i]));
  }
 }
 const cache=new Map();
 function ends(t){
  if(!cache.has(t))cache.set(t,[-1,1].map(f=>A.shapePoint(p,40,t,f,t)));
  return cache.get(t);
 }
 const v={p,err,ends};
 points.set(key,v);return v;
}
// a = (amount + 1)/2. For any fixed t, interpolation between the two
// face endpoints is exact in a. Bilinear extrema are attained at corners.
function bounds(v,t0,t1,a0,a1){
 const lo=[],hi=[],l=v.ends(t0),h=v.ends(t1);
 for(const i of axes){
  const a=l[0][i],b=h[0][i],c=l[1][i]-a,d=h[1][i]-b;
  const e=v.err[i]*(t1-t0)**2+1e-12;
  lo.push(Math.min(a+a0*c,a+a1*c,b+a0*d,b+a1*d)-e);
  hi.push(Math.max(a+a0*c,a+a1*c,b+a0*d,b+a1*d)+e);
 }
 return [lo,hi];
}
function positive(boxes,ref,drop){
 // The drop map is increasing in y. For fixed t and face only y varies
 // with drop, so the oriented area is affine in drop and both ends suffice.
 const [[al,ah],[bl,bh],[cl,ch]]=boxes.map(pair=>pair.map(p=>F.point(p,drop)));
 const u=sub(bl,ah),U=sub(bh,al),v=sub(cl,ah),V=sub(ch,al);
 let min=0;
 for(let i=0;i<3;i++){
  const j=(i+1)%3,k=(i+2)%3;
  const a=ref[i]>=0?j:k,b=ref[i]>=0?k:j;
  const lower=Math.min(u[a]*v[b],u[a]*V[b],U[a]*v[b],U[a]*V[b]);
  const upper=Math.max(u[b]*v[a],u[b]*V[a],U[b]*v[a],U[b]*V[a]);
  min+=Math.abs(ref[i])*(lower-upper);
 }
 return min>1e-6*dot(ref,ref);
}
let visited=0,depth=0;
function check(tri,ref,t0,t1,a0,a1,n){
 visited++;depth=Math.max(depth,n);
 const box=tri.map(v=>bounds(v,t0,t1,a0,a1));
 if(positive(box,ref,F.drop(-1))&&positive(box,ref,F.drop(1)))return;
 if(n>=32)assert.fail(JSON.stringify({p:tri.map(v=>v.p),t0,t1,a0,a1}));
 const dt=(t1-t0)*Math.max(...tri.map(v=>Math.hypot(...sub(v.ends(-1)[0],v.ends(1)[0]))));
 const da=2*(a1-a0)*Math.max(...tri.map(v=>Math.hypot(...sub(...v.ends(0)))));
 if(dt>da){
  const mid=(t0+t1)/2;
  check(tri,ref,t0,mid,a0,a1,n+1);check(tri,ref,mid,t1,a0,a1,n+1);
 }else{
  const mid=(a0+a1)/2;
  check(tri,ref,t0,t1,a0,mid,n+1);check(tri,ref,t0,t1,mid,a1,n+1);
 }
}
for(let i=0;i<data.length;i+=48){
 const tri=axes.map(j=>point(i+j*16));
 // Use the same fitted neutral surface as the WebGL comparison.
 const [a,b,c]=tri.map(v=>F.point(A.shapePoint(v.p,40,0,0,0),F.drop(0)));
 const ref=cross(sub(b,a),sub(c,a));
 check(tri,ref,-1,1,0,1,0);
}
console.log({triangles:data.length/48,visited,depth});
