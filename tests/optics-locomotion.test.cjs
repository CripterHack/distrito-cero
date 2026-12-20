'use strict';
const assert=require('node:assert/strict');
const test=require('node:test');
const {route,cases}=require('../specs/027-movimiento-prismaticos/marcha.cjs');

test('binocular grip stays in reach without a sudden elbow or hand sweep when walking and turning',()=>{
 // Check the full arm motion at 60 Hz. Sample skin around the initial lift,
 // the first steps of release and the stop. The full sweep is in SPEC 027.
 const ticks=[31,32,33,106,107,108,139];
 const failures=[];
 for(const c of cases){
  const {skin,maxima,raised}=route(c,t=>ticks.includes(t));
  assert.equal(skin.tips,10*ticks.length);
  assert.equal(skin.inside,0,JSON.stringify({c,skin}));
  assert.equal(skin.near,skin.tips,JSON.stringify({c,skin}));
  for(const side of ['L','R']){
   const {missMm,depthMm}=raised[side];
   if(!(missMm<5&&depthMm>10&&depthMm<60))failures.push({...c,tick:105,side,missMm,depthMm});
  }
  const limits={elbowStepMm:45,handStepDeg:10,handRotationDeg:10,wristBendDeg:80,palmErrorMm:12,segmentErrorMm:.01};
  for(const [name,limit] of Object.entries(limits)){
   if(maxima[name].value>=limit)failures.push({...c,name,limit,...maxima[name]});
  }
 }
 assert.deepEqual(failures,[]);
});
