'use strict';
const assert = require('node:assert/strict');
const {test} = require('node:test');
const cuts = require('./player_jeans_geometry.cjs');

function normal(points,[i,j,k]) {
  const a=points[i], b=points[j], c=points[k];
  const u=b.map((x,n)=>x-a[n]), v=c.map((x,n)=>x-a[n]);
  return [u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0]];
}

for (const {cut,positions,triangles,shape} of cuts) {
  test(cut+' jeans retain the side and winding of the centre seam at all 201 build settings',()=>{
    assert.ok(triangles.length>100 && positions.some(([x])=>x>0 && x<.006));
    const reference=triangles.map(t=>normal(positions,t));
    for (let step=-100; step<=100; step++) {
      const points=shape(step/100);
      // A disabled or unmapped material would trivially preserve all triangles.
      if (Math.abs(step)===100)
        assert.ok(points.some(([x],i)=>Math.abs(x-positions[i][0])>.002),'build must change the garment');
      for (let i=0;i<points.length;i++) {
        if (Math.sign(points[i][0])!==Math.sign(positions[i][0]))
          assert.fail('Crossed the midline at build '+step+' near '+positions[i]);
      }
      for (let i=0;i<triangles.length;i++) {
        const n=normal(points,triangles[i]),r=reference[i];
        if (!(n[0]*r[0]+n[1]*r[1]+n[2]*r[2]>0))
          assert.fail('Reversed triangle '+i+' at build '+step);
      }
    }
  });
}
