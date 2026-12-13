'use strict';
const {test}=require('node:test'),assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm');
for(const name of ['core','hero-asset','hair-geometry'])
 vm.runInThisContext(fs.readFileSync('src/'+name+'.js','utf8'));

function vertices(name){
 const raw=Buffer.from(DC.HeroAsset.parts.find(p=>p.name===name).data,'base64'),vertices=[];
 for(let i=0;i<raw.length;i+=24)vertices.push([0,2,4].map(k=>raw.readInt16LE(i+k)/1e4));
 return vertices;
}

function faceDepth(faces,x,y){
 let front=-Infinity;
 for(const [a,b,c] of faces){
  const ux=b[0]-a[0],uy=b[1]-a[1],vx=c[0]-a[0],vy=c[1]-a[1],det=ux*vy-uy*vx;
  if(Math.abs(det)<1e-12)continue;
  const u=((x-a[0])*vy-(y-a[1])*vx)/det,v=(ux*(y-a[1])-uy*(x-a[0]))/det;
  if(u>=-1e-6&&v>=-1e-6&&u+v<=1.000001)front=Math.max(front,a[2]+u*(b[2]-a[2])+v*(c[2]-a[2]));
 }
 return front;
}

test('both brow arches sit within two millimetres of the actual forehead along their entire span',()=>{
 const all=vertices('face'),faces=[];
 for(let i=0;i<all.length;i+=3){const tri=all.slice(i,i+3);if(tri.some(p=>p[2]>.065)&&tri.some(p=>p[1]>1.676)&&tri.some(p=>p[1]<1.702))faces.push(tri);}
 const old=Float32Array.from(vertices('hair').flatMap(p=>[...p,0,0,1,0,0,4,0,0,0,1,0,0,0]));
 const data=DC.HairGeometry.brows(old),occupied=new Set();
 assert.ok(data.length&&data.length/48<=110);
 for(let i=0;i<data.length;i+=48){
  const [a,b,c]=[0,16,32].map(k=>data.slice(i+k,i+k+3));
  for(const [w0,w1] of [[1,0],[0,1],[0,0],[1/3,1/3],[.5,.5],[.5,0],[0,.5]]){
   const p=a.map((x,j)=>x*w0+b[j]*w1+c[j]*(1-w0-w1));
   const clearance=p[2]-faceDepth(faces,p[0],p[1]);
   assert.ok(clearance>.00008&&clearance<.002,'brow clearance in metres '+clearance);
   occupied.add(Math.sign(p[0])*Math.floor(Math.abs(p[0])*1000/3));
  }
 }
 for(const side of [-1,1])for(let bin=4;bin<19;bin++)assert.ok(occupied.has(side*bin));
});

function lockEndpoints(style,lod){
 const data=DC.HairGeometry.build(style,lod).find(p=>p.name==='locks').data,points=new Set();
 for(let i=0;i<data.length;i+=16)if(data[i+6]===.5&&(data[i+7]===0||data[i+7]===1))
  points.add(data[i+7]+'/'+Array.from(data.slice(i,i+3),v=>v.toFixed(6)).join(','));
 return points;
}

test('the visible tips and roots of layered, swept and tied styles survive each LOD transition',()=>{
 for(const style of [0,2,4,5,6,7,8,9,10]){
  let higher=lockEndpoints(style,0);
  for(const lod of [1,2]){const lower=lockEndpoints(style,lod);
   for(const point of lower)assert.ok(higher.has(point),'changed strand endpoint '+[style,lod,point].join(' '));
   assert.ok(lower.size<higher.size);higher=lower;
  }
 }
});

test('both loose lengths cover the back and sides continuously inside the outer locks',()=>{
 for(const [style,hem] of [[6,1.595],[10,1.524]])for(let lod=0;lod<3;lod++){
  const root=DC.HairGeometry.build(style,lod)[0].data,sections=new Set();
  for(let i=0;i<root.length;i+=16)if(root[i+1]<hem){
   const angle=Math.atan2(root[i],root[i+2]+.012);
   sections.add(Math.floor((angle+Math.PI)*4/Math.PI));
  }
  for(const bin of [0,1,2,5,6,7])assert.ok(sections.has(bin),[style,lod,bin]);
 }
});

test('the shared brow map separates fibres at the root and tapers towards the temple',()=>{
 const {width,height,pixels}=DC.HairGeometry.browMap();
 assert.equal(pixels.length,width*height*2);
 function statistics(left,right,lower,upper){
  let samples=0,covered=0;const pigment=[];
  for(let y=Math.floor(height*lower);y<height*upper;y++)for(let x=Math.floor(width*left);x<width*right;x++){
   const i=2*(y*width+x);samples++;
   if(pixels[i+1]>=112){covered++;pigment.push(pixels[i]);}
  }
  return {coverage:covered/samples,colours:new Set(pigment).size};
 }
 const root=statistics(.02,.13,.15,.85),body=statistics(.22,.68,.25,.75),tip=statistics(.90,.99,.15,.85);
 assert.ok(root.coverage>.15&&root.coverage<body.coverage);
 assert.ok(body.coverage>.65&&body.colours>=32);
 assert.ok(tip.coverage>.10&&tip.coverage<body.coverage);
 assert.ok(statistics(0,1,0,.03).coverage<.12&&statistics(0,1,.97,1).coverage<.12);
});

test('the scalp closes at a single crown point for every layered cut',()=>{
 for(const style of [0,2,4,5,6,7,8,9,10])for(const lod of [0,1,2]){
  const root=DC.HairGeometry.build(style,lod)[0].data,apex=new Set();
  for(let i=0;i<root.length;i+=16)if(root[i+7]===0){
   apex.add(Array.from(root.subarray(i,i+3)).join(','));
  }
  assert.equal(apex.size,1,'split crown height '+[style,lod]);
 }
});

function crownLocks(style,lod){
 const locks=DC.HairGeometry.build(style,lod).find(p=>p.name==='locks').data;
 const guides=[];let current;
 for(let i=0;i<locks.length;i+=48){
  const points=[i,i+16,i+32];
  if(!current || current.tip&&points.some(j=>locks[j+7]===0)){
   current={width:0};guides.push(current);
  }
  for(const j of points){
   if(locks[j+6]===.5){
    if(locks[j+7]===0)current.root=Array.from(locks.subarray(j,j+3));
    if(locks[j+7]===1)current.tip=Array.from(locks.subarray(j,j+3));
   }
   for(const k of points)if(locks[k+7]===locks[j+7]&&locks[k+6]>locks[j+6]){
    const chord=Math.hypot(locks[k]-locks[j],locks[k+1]-locks[j+1],locks[k+2]-locks[j+2]);
    current.width=Math.max(current.width,chord/(locks[k+6]-locks[j+6]));
   }
  }
 }
 return guides;
}

test('portrait cuts have fine separated locks within the existing crown triangle budgets',()=>{
 for(const style of [0,2,4,5]){
  const limits=[11952,4056,960];
  for(let lod=0;lod<3;lod++){
   const parts=DC.HairGeometry.build(style,lod),guides=crownLocks(style,lod);
   assert.equal(parts.map(p=>p.name).join(','),'root,locks');
   assert.ok(guides.length>=[320,145,42][lod],'sparse crown '+[style,lod,guides.length]);
   assert.ok(Math.max(...guides.map(g=>g.width))<.004,'broad crown strips '+[style,lod]);
   assert.ok(parts.reduce((n,p)=>n+p.data.length/48,0)<=limits[lod]);
  }
 }
});

test('slicked-back crown paths continue over the top toward the nape',()=>{
 // Keep the upper forehead and crown. Guides beside the gathering point at the nape turn inward.
 const guides=crownLocks(2,0).filter(g=>g.root[1]>1.735&&Math.abs(g.root[0])<.060&&g.root[2]>-.060);
 assert.ok(guides.length>24);
 const back=guides.filter(g=>g.root[2]-g.tip[2]>.012);
 assert.ok(back.length/guides.length>.95,'short or folded guides at the crown');
});

test('crown guides narrow into clipped hair at the temple and nape of the short cuts',()=>{
 for(const style of [0,2,4]){
  const data=DC.HairGeometry.build(style,0)[1].data;
  const widths=[];
  for(let i=0;i<data.length;i+=48){
   for(const j of [i,i+16,i+32])for(const k of [i,i+16,i+32]){
    if(data[k+7]!==data[j+7]||data[k+6]<=data[j+6])continue;
    const x=(data[k]+data[j])/2,z=(data[k+2]+data[j+2])/2+.012;
    const y=(data[k+1]+data[j+1])/2-1.68,r=Math.hypot(x,z),phi=Math.atan2(x,z);
    if(z/r>.35 || Math.atan2(r,y)<DC.HairGeometry.edge(phi,style)-.10)continue;
    const chord=Math.hypot(data[k]-data[j],data[k+1]-data[j+1],data[k+2]-data[j+2]);
    widths.push(chord/(data[k+6]-data[j+6]));
   }
  }
  assert.ok(widths.length>=36,'insufficient samples at the hairline');
  if(style===4)assert.ok(Math.max(...widths)>.002,'textured cut keeps its fuller edge');
  else assert.ok(Math.max(...widths)<.0003,'long lock visible in the shaved edge');
 }
});

test('short crown guides stop at the frontal hairline, separate from the swept fringe',()=>{
 for(const style of [5,8])for(const lod of [0,1,2]){
  // The asymmetric cut adds a distinct forelock group after the short guides.
  const short=crownLocks(style,lod).slice(0,[360,156,60][lod]);
  const overhang=short.map(({tip:[x,y,z]})=>{
   const phi=Math.atan2(x,z+.012);
   return Math.atan2(Math.hypot(x,z+.012),y-1.68)-DC.HairGeometry.edge(phi,style);
  });
  assert.ok(Math.max(...overhang)<=0,'short guides overhang by '+Math.max(...overhang)+' radians on '+[style,lod]);
 }
});
