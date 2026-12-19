/* Urban jacket, canonical bind space in metres. Apply once before VBO upload. */
'use strict';
(function(D){
 function smooth(a,b,x){
  const t=Math.min(1,Math.max(0,(x-a)/(b-a)));
  return t*t*(3-2*t);
 }
 // A rounded positive part keeps the side panels curved at the contact line.
 function pressure(distance,width=.032){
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
   const radius=y<1.135 ? .12 : .115;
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
 // The imported panels use 0.1 mm coordinates and byte weights. Match
 // stitches in bind space so UV splits and triangle order do not matter.
 function stitch(data,i,x,y,z){
  return Math.abs(data[i]-x)<.00005&&Math.abs(data[i+1]-y)<.00005&&Math.abs(data[i+2]-z)<.00005;
 }
 // The jacket and shirt meet along three stitches only 0.3 mm apart.
 // Remove one quantization step of neck weight at the middle stitch.
 function frontSeam(data){
  for(let i=0;i<data.length;i+=16){
   if(!stitch(data,i,.0392,1.4473,.1047))continue;
   data[i+12]=229/255;
   data[i+13]=26/255;
  }
 }
 function collar(data){
  frontSeam(data);
  for(let i=0;i<data.length;i+=16){
   if(data[i+1]<1.5)continue;
   // Spread the neck/chest transition over the two lips of the lapel.
   // The clavicle retains its nine units of influence on both sides.
   if(stitch(data,i,.0995,1.5005,.0594)){
    data[i+12]=136/255;data[i+13]=110/255;
   }else if(stitch(data,i,.1003,1.5016,.0588)){
    data[i+12]=138/255;data[i+13]=108/255;
   }else if(stitch(data,i,.1077,1.5464,.0072)){
    // Tuck the tip of the lining inside the long right collar panel.
    data[i]-=.0032;
   }else if(stitch(data,i,.0362,1.5294,-.0943)){
    // Ease the back fold away from the lining during head turns.
    data[i+1]-=.002;
    data[i+2]-=.0046;
   }else if(stitch(data,i,-.0958,1.5667,-.0426)){
    // Keep the left lip apart from its lining without smoothing across it.
    data[i]+=.0002;data[i+2]+=.0001;
   }
  }
 }
 // The narrow diagonal on the back left of the collar can fold through
 // the shoulder when the arm rises. Spread the seam in XZ, without
 // altering neck height or the balance of head and clavicle influences.
 function refitBackCollar(data,i,v){
  if(v[0]>=0||v[1]<1.54)return false;
  if(stitch(data,i,-.1266,1.5446,-.0265)){
   v[0]+=.0002;v[2]+=.0022;
  }else if(stitch(data,i,-.1311,1.5420,-.0282)){
   v[0]-=.0008;v[2]-=.0008;
  }else if(stitch(data,i,-.1219,1.5490,-.0341)){
   v[0]+=.0006;v[2]-=.0014;
  }else return false;
  return true;
 }
 // Round the sleeve heads and ease the raised edge at the back of the collar.
 // Bind-space neighbours are shared across UV seams, never across garments.
 function shoulders(data){
  collar(data);
  const points=new Map(),faces=[];
  function vertex(i){
   const x=data[i],y=data[i+1],z=data[i+2],key=x+','+y+','+z;
   let p=points.get(key);
   if(!p){
    const clavicle=x<0?17:18,arm=x<0?5:11;
    const weight=bone=>{
     let w=0;
     for(let j=i+8;j<i+12;j++)if(data[j]===bone)w+=data[j+4];
     return w;
    };
    const c=weight(2),s=weight(clavicle),b=weight(arm);
    const band=smooth(.141,.19,Math.abs(x))*smooth(1.38,1.415,y);
    p={i,band,clavicle,arm,skin:c+s+b>.99999,values:[x,y,z,c,s,b],
       neighbours:new Set(),copies:[],normal:[0,0,0]};
    points.set(key,p);
   }
   p.copies.push(i);
   return p;
  }
  for(let i=0;i<data.length;i+=48){
   const top=Math.max(data[i+1],data[i+17],data[i+33]);
   if(top<=1.35)continue;
   if(top<=1.537&&Math.max(Math.abs(data[i]),Math.abs(data[i+16]),Math.abs(data[i+32]))<=.141)continue;
   const face=[vertex(i),vertex(i+16),vertex(i+32)];
   faces.push(face);
   for(const p of face)if(p.band)for(const q of face)if(p!==q)p.neighbours.add(q);
  }
  // Use the same neighbourhood for the surface and the three local influences.
  // Short edges carry more weight, so a long triangle cannot pull across a fold.
  for(let pass=0;pass<2;pass++){
   for(const p of points.values()){
    if(!p.band||!p.neighbours.size)continue;
    const a=p.values,next=[0,0,0,0,0,0];
    let total=0;
    for(const q of p.neighbours){
     const b=q.values,w=1/Math.max(.003,Math.hypot(b[0]-a[0],b[1]-a[1],b[2]-a[2]));
     for(let k=0;k<6;k++)next[k]+=b[k]*w;
     total+=w;
    }
    for(let k=0;k<6;k++)next[k]=a[k]+(next[k]/total-a[k])*p.band*(k<3 ? .7 : .6);
    const dist=Math.hypot(next[0]-data[p.i],next[1]-data[p.i+1],next[2]-data[p.i+2]);
    if(dist>.011)for(let k=0;k<3;k++)next[k]=data[p.i+k]+(next[k]-data[p.i+k])*.011/dist;
    p.next=next;
   }
   for(const p of points.values())if(p.next)p.values=p.next;
  }
  for(const p of points.values()){
   const v=p.values,y=data[p.i+1];
   v[0]-=Math.sign(v[0])*.33*smooth(1.35,1.42,y)*pressure(Math.abs(v[0])-.278,.012);
   p.refit=refitBackCollar(data,p.i,v);
   p.collar=Math.min(1,Math.max(0,(v[1]-1.537)/.033));
   v[1]-=.012*smooth(1.537,1.57,v[1]);
   if(!p.band&&!p.collar&&v[0]===data[p.i])continue;
   const joints=[2,p.clavicle,p.arm],order=[0,1,2].sort((a,b)=>v[3+b]-v[3+a]);
   const total=v[3]+v[4]+v[5];
   for(const i of p.copies){
    data[i]=v[0];data[i+1]=v[1];data[i+2]=v[2];
    if(!p.band||!p.skin)continue;
    for(let k=0;k<3;k++){
     data[i+8+k]=joints[order[k]];
     data[i+12+k]=v[3+order[k]]/total;
    }
    data[i+11]=data[i+15]=0;
   }
  }
  // Refit shading normals to the rounded fabric, retaining the original
  // shading at the panel boundary and the collar's distinct inner surface.
  for(const face of faces){
   const [a,b,c]=face.map(p=>p.values);
   const x=b[0]-a[0],y=b[1]-a[1],z=b[2]-a[2],u=c[0]-a[0],v=c[1]-a[1],w=c[2]-a[2];
   for(const p of face){
    p.normal[0]+=y*w-z*v;p.normal[1]+=z*u-x*w;p.normal[2]+=x*v-y*u;
   }
  }
  for(const p of points.values()){
   const n=p.normal,len=Math.hypot(...n);
   const t=p.collar;
   const k=len>1e-12 ? .75*(p.refit?1:p.band) : 0;
   if(!k&&!t)continue;
   for(const i of p.copies){
    const x=data[i+3],y=data[i+4],z=data[i+5];
    const ny=y/(1-.012*6*t*(1-t)/.033);
    const scale=k/Math.max(len,1e-12);
    const nx=(1-k)*x+n[0]*scale,ay=(1-k)*ny+n[1]*scale,nz=(1-k)*z+n[2]*scale;
    const size=Math.hypot(nx,ay,nz);
    data[i+3]=nx/size;data[i+4]=ay/size;data[i+5]=nz/size;
   }
  }
 }
 // The wrist has three existing loops. Keep the inner return buried in
 // the hand, roll the hem over the joint and ease it into the forearm.
 function cuffs(data){
  const points=new Map();
  function vertex(i){
   const x=data[i],y=data[i+1],z=data[i+2],id=x+','+y+','+z;
   if(!points.has(id)){
    const hand=x<0?7:13;
    // The donor's hand weights distinguish the return and the lip. The
    // third loop is their outer neighbour, even where the UV chart splits.
    const ring=data[i+8]===hand?(data[i+12]===1?0:1):3;
    const dx=Math.abs(x)-.2637;
    // The inner loop already follows an 11 × 17 mm ellipse centred at Z = -1 mm.
    const angle=ring===0?Math.atan2((z+.001)/.017,dx/.011):Math.atan2(z,dx);
    points.set(id,{x,y,z,hand,ring,angle,near:new Set(),copies:[]});
   }
   const p=points.get(id);
   p.copies.push(i);
   return p;
  }
  for(let i=0;i<data.length;i+=48){
   if(Math.min(data[i+1],data[i+17],data[i+33])>.91)continue;
   const face=[vertex(i),vertex(i+16),vertex(i+32)];
   for(const p of face)for(const q of face)if(q!==p)p.near.add(q);
  }
  for(const p of points.values())if(p.ring===1){
   for(const q of p.near)if(q.ring===3)q.ring=2;
  }
  // Relax spacing along each loop, with signed angles across the -π seam.
  for(let k=0;k<3;k++){
   for(const p of points.values()){
    if(p.ring===3)continue;
    p.next=p.angle;
    for(const q of p.near)if(q.ring===p.ring){
     const d=q.angle-p.angle;
     p.next+=.25*Math.atan2(Math.sin(d),Math.cos(d));
    }
   }
   for(const p of points.values())if(p.ring<3)p.angle=p.next;
  }
  // Ellipse radii, height, hand weight, outward normal component.
  const profile=[
   [.011,.017,.884,1,.03],
   [.027,.033,.887,.62,.62],
   [.031,.036,.893,.49,1],
   [.036,.040,.908,.35,1]
  ];
  for(let i=0;i<data.length;i+=16){
   const y=data[i+1];
   if(y<=.91||y>=.939)continue;
   // Spread the last third of the bend over the next 31 mm of sleeve.
   const h=.35*(.939-y)/.031;
   data[i+9]=data[i+8]+1;
   data[i+12]=1-h;data[i+13]=h;
  }
  for(const p of points.values()){
   if(p.y>.91)continue;
   const [rx,rz,y,h,out]=profile[p.ring];
   const side=Math.sign(p.x),c=side*Math.cos(p.angle),s=Math.sin(p.angle);
   const back=p.ring===3 ? .38 : 0;
   const x=(1-back)*(side*.2637+rx*c)+back*p.x,z=(1-back)*rz*s+back*p.z;
   const nx=c*rz,nz=s*rx,scale=out/Math.hypot(nx,nz);
   for(const i of p.copies){
    data[i]=x;data[i+1]=y;data[i+2]=z;
    data[i+3]=nx*scale;data[i+4]=-Math.sqrt(1-out*out);data[i+5]=nz*scale;
    data[i+8]=h>=.5?p.hand:p.hand-1;
    data[i+9]=h===1?0:h>=.5?p.hand-1:p.hand;
    data[i+12]=Math.max(h,1-h);data[i+13]=1-data[i+12];
   }
  }
 }

 function fit(data){
  apply(data);
  sleeves(data);
  shoulders(data);
  cuffs(data);
  return data;
 }
 // Pose-space cloth correction, in metres. This is the CPU reference for
 // authoring and QA. The game evaluates the same field in the vertex shader.
 const dot=(a,b)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2];
 const unit=v=>{const d=Math.max(1e-8,Math.hypot(...v));return v.map(x=>x/d);};
 function pose(matrices,build){
  const transform=(bone,x,y,z,w=1)=>{
   const i=16*bone;
   return [0,1,2].map(j=>matrices[i+j]*x+matrices[i+4+j]*y+matrices[i+8+j]*z+matrices[i+12+j]*w);
  };
  const across=transform(2,1,0,0,0),forward=transform(2,0,0,1,0);
  const twist=dot(across,transform(1,0,0,1,0));
  const arms=[-1,1].map(side=>{
   const joint=side<0?5:11;
   const elbow=transform(joint,side*.2538,1.135,0);
   const wrist=transform(joint+1,side*.2637,.885,0);
   const local=v=>v.map((n,i)=>n-matrices[2*16+12+i]);
   // A tucked elbow with the hand crossing in front of the chest. Both
   // sides fade independently, including when the arm opens at the wheel.
   const reach=smooth(.035,.08,dot(forward,local(elbow)))*
     (1-smooth(.254,.31,Math.abs(dot(across,local(elbow)))))*
     (1-smooth(.165,.265,Math.abs(dot(across,local(wrist)))));
   const up=unit(transform(joint,-side*.0423,.30,0,0));
   const out=unit(transform(joint+1,side*.0099,-.25,0,0));
   // A lowered forearm sweeps past the full front of a wider jacket.
   const carry=.008*smooth(.35,1,build)*smooth(0,.3,-dot(out,transform(2,0,1,0,0)));
   return {elbow,reach,carry,turn:.012*smooth(.12,.21,side*twist)*smooth(.35,1,build),
    bend:smooth(.08,.32,dot(up,out)),axis:unit(up.map((v,i)=>v-out[i])),
    inside:unit(up.map((v,i)=>v+out[i]))};
  });
  // Even the narrowest sleeve needs space when the arm folds forward.
  const ease=.3*(1+build)*(1+build)-.2;
  return {arms,across,forward,build,ease};
 }
 function motion(controls,point,bind,joints,weights){
  const [x,y,z]=bind,r=Math.abs(x),side=Math.sign(x);
  if(y<=.91||y>=1.47)return point;
  const {arms,across,forward,build,ease}=controls;
  const {elbow,reach,carry,turn,bend,axis,inside}=arms[x<0?0:1];
  if(!turn&&!reach)return point;
  if(r<=.115){
   // The outer lip of the right placket folds onto its backing on narrow
   // builds. Let the front yield locally without moving the shared stitches.
   if(x<=0||build>=-.5||!reach)return point;
   const d=((x-.070)/.008)**2+((y-1.116)/.04)**2+((z-.184)/.016)**2;
   if(d>=1)return point;
   const tuck=.0006*reach*smooth(.5,1,-build)*(1-d)**2;
   return [0,1,2].map(i=>point[i]-tuck*forward[i]);
  }
  const arm=armWeight(joints,weights),ribs=(1-arm)*smooth(.115,.18,r);
  const twist=turn*arm*smooth(.92,1.015,y)*(1-smooth(1.19,1.32,y));
  // Linear sleeve taper keeps the long triangles near the cuff in order.
  const lift=reach*Math.min(1,(y-.91)/.12)*(1-smooth(1.275,1.47,y));
  const lateral=side*(twist+lift*((.031+.013*ease)*arm-(.015+.007*ease)*ribs));
  const front=lift*((.020+.013*ease+carry)*arm-(.012+.006*ease)*ribs*smooth(-.07,.05,z));
  // Spread the inside of a flexed elbow along its angle bisector's normal.
  const h=y-1.135;
  const fold=reach*.14*h*(1-smooth(.075,.20,Math.abs(h)))*smooth(.2,.7,arm)*bend*
    smooth(0,.08,dot(point.map((v,i)=>v-elbow[i]),inside));
  return [0,1,2].map(i=>point[i]+lateral*across[i]+front*forward[i]+fold*axis[i]);
 }
 D.JacketFit=Object.freeze({pose,motion,fit,apply,sleeves,shoulders,frontSeam,flex});
})(DC);
