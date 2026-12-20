'use strict';
const test=require('node:test'),assert=require('node:assert/strict'),vm=require('node:vm');
const {readFileSync}=require('node:fs');
const source=name=>readFileSync('src/'+name+'.js','utf8');

test('the active identity layer keeps the title artwork and the full name of a saved game',()=>{
 const start={firstChild:{nodeValue:''},set textContent(value){this.firstChild=null;}},resume={};
 const ctx={DC:{App:class{}},document:{getElementById:id=>({start,continue:resume})[id]}};
 vm.runInNewContext(source('identity-ui'),ctx);
 const slot={name:'Una vuelta más por el Barrio del Mercado'};
 let saved=false;
 const app={readSave:()=>saved,getStore:()=>({active:()=>slot})};
 for(saved of [false,true,false]){
  ctx.DC.App.prototype.refreshContinue.call(app);
  assert.equal(resume.hidden,!saved);
  assert.equal(start.firstChild?.nodeValue.trim(),'Crear personaje');
  if(saved)assert.equal(resume.textContent,'Continuar · '+slot.name);
 }
});

test('leaving economy quality refreshes the shadow map even on the same size drawing buffer',()=>{
 const ctx={DC:{SkinRig:{bones:Array(49)}},window:{devicePixelRatio:1},innerWidth:280,innerHeight:196};
 vm.createContext(ctx);
 for(const file of ['core','renderer'])vm.runInContext(source(file),ctx);
 const r=Object.assign(Object.create(ctx.DC.Renderer.prototype),{
  gl:{isContextLost:()=>false,bindFramebuffer(){}},canvas:{width:320,height:240},
  scene:{db:{}},quality:'balanced',lightVP:{stale:true},deleteTarget(){},
  targetBuffer(w,h,depth,readable){return {w,h,depthTex:readable?{}:null};}
 });
 r.resize();
 assert.ok(r.scene.depthTex);
 assert.equal(r.lightVP,null,'the next frame needs a fresh shadow pass');
 const fresh={};r.lightVP=fresh;r.resize();
 assert.equal(r.lightVP,fresh,'an unchanged target must preserve a valid shadow');
});
