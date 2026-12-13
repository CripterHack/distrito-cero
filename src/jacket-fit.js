/* Urban jacket, canonical bind space in metres. Apply once before VBO upload. */
'use strict';
(function(D){
 function smooth(a,b,x){
  const t=Math.min(1,Math.max(0,(x-a)/(b-a)));
  return t*t*(3-2*t);
 }
 // A rounded positive part keeps the side panels curved at the contact line.
 function pressure(distance){
  const width=.032;
  if(distance<=-width)return 0;
  if(distance>=width)return distance;
  return (distance+width)**2/(4*width);
 }
 function offset(radius,y,arm){
  // The line between sleeve and ribs narrows by 10 mm towards the armpit.
  const line=.200-.010*smooth(1.075,1.305,y);
  const sleeve=arm*smooth(.945,1,y)*pressure(line+.016-radius);
  const ribs=(1-arm)*smooth(1.04,1.095,y)*pressure(radius-line+.016);
  return .62*(sleeve-ribs)*(1-smooth(1.315,1.395,y));
 }
 // CPU reference for the post-build, pre-skinning corrective in the vertex shader.
 // The sleeve moves out by up to 15 mm and the side panel yields up to 7 mm.
 function flex(p,joints,weights,build,seat){
  const [x,y,z]=p, r=Math.abs(x);
  const strength=smooth(.28,1,seat)*(.4+.6*smooth(-.25,1,build));
  const band=smooth(1.06,1.21,y)*(1-smooth(1.32,1.395,y))*smooth(.141,.18,r);
  const arm=armWeight(joints,weights);
  const shift=.015*arm*(1-smooth(.23,.32,r))-.007*(1-arm);
  return [x+Math.sign(x)*strength*band*shift,y,z];
 }
 function armWeight(joints,weights,start=0,offset=0){
  let arm=0;
  for(let j=start;j<start+4;j++){
   const joint=joints[j];
   if((joint>=5&&joint<=7)||(joint>=11&&joint<=13))arm+=weights[j+offset];
  }
  return arm;
 }
 function apply(data){
  for(let i=0;i<data.length;i+=16){
   const x=data[i],y=data[i+1],r=Math.abs(x);
   if(y<=.945||y>=1.395)continue;
   // Native upper-arm, forearm and hand joints on each side. Blended weights
   // at the shoulder fade between the two panels without changing the rig.
   const arm=armWeight(data,data,i+8,4);
   const delta=offset(r,y,arm);
   if(!delta)continue;
   const side=Math.sign(x);
   data[i]=x+side*delta;
   // Inverse transpose of the local X displacement, sampled at mesh precision.
   const h=.0001;
   const xx=1+(offset(r+h,y,arm)-offset(r-h,y,arm))/(2*h);
   const xy=side*(offset(r,y+h,arm)-offset(r,y-h,arm))/(2*h);
   const nx=data[i+3],ny=xx*data[i+4]-xy*nx,nz=xx*data[i+5];
   const length=Math.hypot(nx,ny,nz);
   data[i+3]=nx/length;data[i+4]=ny/length;data[i+5]=nz/length;
  }
 }
 D.JacketFit=Object.freeze({apply,flex});
})(DC);
