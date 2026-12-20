'use strict';
const {test}=require('node:test'),assert=require('node:assert/strict');
const fs=require('node:fs'),path=require('node:path'),vm=require('node:vm');
const context=vm.createContext({DC:{Renderer:class{},Simulation:class{}}});
for(const name of ['core','reactive-renderer'])
 vm.runInContext(fs.readFileSync(path.join(__dirname,'../src',name+'.js'),'utf8'),context);
function emission(daylight,flags={}){
 const prop={type:'lamp',x:0,y:0,z:0,yaw:0,color:[.1,.2,.3],...flags};
 const sim={time:10,player:{x:0,z:0},dynamics:{hash:{query:()=>[prop]},particles:[],marks:[]}};
 const lenses=[];
 const renderer={daylight,meshes:{},dynamic:{},camera:{eye:[0,0,0]},
  add(_list,key,x,y,z,w,h,d,color,mat,power){if(key==='box'&&w===.45)lenses.push(power);}};
 context.DC.Renderer.prototype.renderReactive.call(renderer,sim);
 assert.equal(lenses.length,1);return lenses[0];
}
test('street lamps track the daylight attenuation used for the light they cast',()=>{
 for(const warm of [true,false])for(const [day,value] of [[0,6],[.18,6],[.33,5.0625],[.48,3],[.63,.9375],[.78,0],[1,0]]){
  assert.ok(Math.abs(emission(day,{warm})-value)<1e-9);
  assert.equal(emission(day,{warm,broken:true}),0);
  assert.equal(emission(day,{warm,empUntil:12}),0);
 }
});
