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
 // Relax a single ring of neighbours over the armhole. The imported panels
 // have folds even at rest. A simultaneous pass across UV splits keeps the
 // original seam, shading normals and shoulder silhouette.
 function sleeves(data){
  // At steering lock the narrow elbow blend rolls the inner sleeve over
  // itself. Spread the bend around the joint at Y=1.135 over 12 cm below and 11.5 cm above.
  for(let i=0;i<data.length;i+=16){
   const y=data[i+1];
   if(y<=1.015||y>=1.25)continue;
   const upper=data[i]<0?5:11,forearm=upper+1;
   let total=0;
   for(let j=i+8;j<i+12;j++)if(data[j]===upper||data[j]===forearm)total+=data[j+4];
   if(total<.99999)continue;
   const radius=y<1.135?.12:.115;
   const weight=smooth(1.135-radius,1.135+radius,y);
   data[i+8]=weight>=.5?upper:forearm;data[i+9]=weight>=.5?forearm:upper;
   data[i+10]=data[i+11]=0;
   data[i+12]=Math.max(weight,1-weight);data[i+13]=1-data[i+12];
   data[i+14]=data[i+15]=0;
  }
  const points=new Map();
  function vertex(i){
   const x=data[i],y=data[i+1],z=data[i+2],id=x+','+y+','+z;
   let p=points.get(id);
   if(!p){
    const r=Math.abs(x);
    const shoulder=smooth(1.225,1.287,y)*(1-smooth(1.46,1.498,y))*
               smooth(.134,.165,r)*(1-smooth(.272,.311,r));
    // Ease the short crease at the inner elbow without rounding off the
    // outside. Measure the bone weights above before moving the cloth.
    const elbow=armWeight(data,data,i+8,4)*smooth(1.12,1.16,y)*(1-smooth(1.19,1.225,y))*smooth(.01,.042,z)*
                smooth(.18,.206,r)*(1-smooth(.24,.265,r));
    p={x,y,z,band:.5*shoulder+.08*elbow,corners:[],neighbours:new Set()};
    points.set(id,p);
   }
   p.corners.push(i);
   return p;
  }
  for(let i=0;i<data.length;i+=48){
   if(Math.max(data[i+1],data[i+17],data[i+33])<=1.12)continue;
   if(Math.max(Math.abs(data[i]),Math.abs(data[i+16]),Math.abs(data[i+32]))<=.134)continue;
   const face=[vertex(i),vertex(i+16),vertex(i+32)];
   for(const p of face)if(p.band)for(const q of face)if(q!==p)p.neighbours.add(q);
  }
  for(const p of points.values()){
   if(!p.band||!p.neighbours.size)continue;
   let dx=0,dy=0,dz=0;
   for(const q of p.neighbours){dx+=q.x-p.x;dy+=q.y-p.y;dz+=q.z-p.z;}
   const scale=Math.min(p.band/p.neighbours.size,.0075/Math.max(1e-8,Math.hypot(dx,dy,dz)));
   for(const i of p.corners){
    data[i]=p.x+scale*dx;data[i+1]=p.y+scale*dy;data[i+2]=p.z+scale*dz;
   }
  }
 }
 D.JacketFit=Object.freeze({apply,sleeves,flex});
})(DC);
