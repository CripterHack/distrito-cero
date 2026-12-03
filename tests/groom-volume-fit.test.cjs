'use strict';
const {test}=require('node:test'),assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm');
for(const name of ['core','hair-geometry'])vm.runInThisContext(fs.readFileSync('src/'+name+'.js','utf8'));

function radialGap(x,y,z){
 const radius=Math.hypot(x,y-1.68,z+.012);
 const scalp=DC.HairGeometry.scalp(Math.atan2(x,z+.012),Math.acos((y-1.68)/radius));
 return radius-Math.hypot(scalp[0],scalp[1]-1.68,scalp[2]+.012);
}

test('compressing and expanding the crown preserve the scalp and the tapered hairline',()=>{
 for(const style of [0,2,4,5,6,7,8,9,10])for(const lod of [0,1,2]){
  const {data}=DC.HairGeometry.build(style,lod)[0],morph=DC.HairGeometry.volumeMorph(data);
  assert.equal(morph.length,data.length/4);
  let motionAtCrown=0;
  for(let i=0;i<data.length;i+=16){
   const [x,y,z]=data.subarray(i,i+3),gap=radialGap(x,y,z),delta=morph[i/4]*.014/127;
   // Radial displacement leaves the source scalp point on the same ray.
   assert.ok(delta>=0 && delta<=Math.max(0,gap-.00045)+.000001, 'scalp penetration '+[style,lod,gap,delta]);
   if(data[i+7]>.996 && ![6,10].includes(style))assert.ok(delta<.00023,'fixed hairline '+[style,lod,delta]);
   if(y>1.77)motionAtCrown=Math.max(motionAtCrown,delta);
  }
  assert.ok(motionAtCrown>.004,'volume control at the crown '+[style,lod]);
 }
});

test('the packed gradient follows the fitted scalp in the side part and the swept crown',()=>{
 function displacement(p){
  const free=Math.max(0,radialGap(...p)-.00045);
  return .014*(1-Math.exp(-.55*free/.014));
 }
 for(const style of [2,8]){
  const data=DC.HairGeometry.build(style,0)[0].data,morph=DC.HairGeometry.volumeMorph(data);
  let checked=0;
  for(let i=0;i<data.length;i+=16*31){
   const p=Array.from(data.subarray(i,i+3)),r=Math.hypot(p[0],p[1]-1.68,p[2]+.012);
   if(radialGap(...p)<.003 || Math.hypot(p[0],p[2]+.012)<.02)continue;
   // Along this ray the anatomical head radius is constant. Its derivative
   // checks the denominator of the inverse-transpose normal transform.
   const axis=[p[0]/r,(p[1]-1.68)/r,(p[2]+.012)/r];
   const plus=p.map((x,k)=>x+.0001*axis[k]),minus=p.map((x,k)=>x-.0001*axis[k]);
   const slope=(displacement(plus)-displacement(minus))/.0002;
   const packed=axis.reduce((n,value,k)=>n+value*morph[i/4+1+k]/127,0);
   assert.ok(Math.abs(slope-packed)<.007,'radial derivative '+[style,slope,packed]);checked++;
  }
  assert.ok(checked>80);
 }
});
