'use strict';
const test=require('node:test'),assert=require('node:assert/strict');
const {cancel}=require('../specs/028-recarga-cargadores/marcha.cjs');

test('a walking reload keeps the left pads on the returning magazine and clears the incoming pistol',()=>{
 // Target the initial switch, the middle and end of the return, then the
 // arrival of the pistol. SPEC 028 measures every step of all 22 walks.
 const ticks=[0,1,12,23,27,28,35,48,52];
 const {start,jumpMm,returning,outgoing,incoming}=cancel('rifle',0,'pistol',t=>ticks.includes(t));
 assert.ok(jumpMm<.1);
 assert.ok(returning.length>=3&&incoming.length>=3);
 assert.equal(outgoing.length+incoming.length,ticks.length);
 for(const frame of [start,...outgoing]){
  assert.ok(frame.anchor<.1,JSON.stringify(frame));
  assert.ok(Object.values(frame.pads).every(d=>d>=0&&d<1.5),JSON.stringify(frame));
 }
 assert.ok(returning.every(r=>r.attached));
 for(const frame of [start,...outgoing,...incoming])assert.ok(frame.closest>=0,JSON.stringify(frame));
});
