/* Fit the authored garments in bind space, once per mesh upload. */
'use strict';
(function(D){
 function smooth(a,b,x){
  const t=Math.max(0,Math.min(1,(x-a)/(b-a)));
  return t*t*(3-2*t);
 }
 // Spread the thigh rotation along the front of the hip, then blend the
 // opposing strides across the inseam. All lengths are bind-space metres.
 function jeans(data,urban){
  const hip=.94,top=Math.atan((1.015-hip)/.095),span=top-Math.atan((.77-hip)/.095);
  vertex: for(let i=0;i<data.length;i+=16){
   const x=data[i],y=data[i+1],z=data[i+2];
   if(urban ? y<=.68||y>=1||z<=-.10 : y<=.775||y>=1.013||z<=.005)continue;
   let left=0,right=0,other=0,fixed=0;
   for(let j=i+8;j<i+12;j++){
    const bone=data[j],weight=data[j+4];
    if(bone===8)left+=weight;
    else if(bone===14)right+=weight;
    else if(bone!==0&&weight){
     // Leave other panels untouched. A fourth slot on the urban
     // trousers may retain the original shin or spine influence.
     if(!urban||fixed)continue vertex;
     other=bone;fixed=weight;
    }
   }
   const total=left+right;
   if(!total)continue;
   let front,seam,radius,target;
   if(urban){
    // The loose cut projects farther forward. Use the actual depth over
    // the fly, with a 95 mm minimum radius at the sides. Invert the
    // quaternion blend for the rig's 1.40 rad seated hip flexion.
    const angle=Math.atan2(y-hip,Math.max(.095,z));
    const u=Math.max(0,Math.min(1,(.48-angle)/1.75));
    const a=Math.sin(.7*u),b=Math.sin(.7*(1-u));
    target=Math.min(1-fixed,a/(a+b));
    const fade=1-smooth(.965,1,y);
    front=fade*smooth(.68,.785,y)*smooth(.005,.085,z);
    seam=fade*smooth(.75,.825,y)*smooth(-.10,-.045,z);
    radius=.06+.04*smooth(.04,.122,z);
   }else{
    // The fitted shell follows a 95 mm arc. Only return excess thigh
    // influence to the pelvis, preserving the rigid waist and back panels.
    target=Math.min(total,(top-Math.atan((y-hip)/.095))/span);
    const fade=1-smooth(.985,1.013,y);
    front=fade*smooth(.77,.85,y)*smooth(.01,.065,z);
    // Stretch the front blend by 2 mm. A short transition pulls one side
    // of the inseam through the other when the thighs swing apart.
    seam=.85*fade*smooth(.79,.86,y)*smooth(.005,.042,z);
    radius=.05;
   }
   let thighs=total+front*(target-total);
   if(urban&&x<-.17){
    // Two points on the narrow left hip panel lag behind the thigh as
    // the knee rises. Borrow up to 15% from the pelvis inside a 21 mm patch.
    const follow=1-smooth(.012,.021,Math.hypot(x+.187,y-.9095,z-.0045));
    thighs+=follow*Math.min(.15,1-fixed-thighs);
   }else if(urban&&x>.17){
    // The long triangle below the right pocket buckles as the knee rises.
    // Let its upper edge follow the thigh and ease the pull at the lower end.
    const pocket=smooth(.902,.923,y)*(1-smooth(.954,.975,y))*(1-smooth(.002,.011,Math.abs(z-.025)));
    const leg=smooth(.816,.836,y)*(1-smooth(.877,.901,y))*(1-smooth(.007,.017,Math.abs(z-.006)));
    thighs+=pocket*Math.min(.25-.06*smooth(.924,.953,y),1-fixed-thighs);
    thighs-=leg*Math.min(.065+.025*smooth(.838,.876,y),thighs);
   }
   const share=right/total+seam*(smooth(-radius,radius,x)-right/total);
   if(thighs===total&&share===right/total)continue;
   // The shader uses the first joint as the reference hemisphere.
   const rightFirst=share>.5;
   data[i+8]=rightFirst?14:8;data[i+9]=rightFirst?8:14;
   data[i+10]=0;data[i+11]=other;
   data[i+12]=thighs*(rightFirst?share:1-share);
   data[i+13]=thighs*(rightFirst?1-share:share);
   data[i+14]=Math.max(0,1-fixed-thighs);data[i+15]=fixed;
  }
  return data;
 }
 // Keep the stronger influence first as the DQ reference at every UV split.
 function blendJoint(data,i,upper,amount){
  const first=amount>=.5;
  data[i+8]=first?upper:upper+1;data[i+9]=first?upper+1:upper;
  data[i+12]=first?amount:1-amount;data[i+13]=1-data[i+12];
 }
 // The rigid inner tube poked through the ankle in long strides. Match the
 // shin profile of the outer fabric, preserving the row inside the shoe.
 function lining(data){
  for(let i=0;i<data.length;i+=16){
   const y=data[i+1],foot=data[i]<0?10:16;
   if(y<=.095||y>=.165||data[i+8]!==foot||data[i+12]!==1)continue;
   blendJoint(data,i,foot-1,smooth(.09,.20,y));
  }
  return data;
 }
 // The fitted knee used to put the whole bend into a 16 cm strip.
 // Spread it over 16 cm on either side of the .495 m hinge, with zero
 // slope where the fabric meets the rigid thigh and shin panels.
 function knees(data){
  for(let i=0;i<data.length;i+=16){
   const y=data[i+1];
   if(y<=.335||y>=.655)continue;
   // At the right front seam a 0.075 mm² triangle has two corners only
   // 1.1 mm apart. Sample the lower corner 0.7 mm higher to keep it
   // facing out even on the near pedestrian mesh without cloth relief.
   const x=data[i],seam=x>0&&Math.hypot(x-.1525,y-.5139,data[i+2]-.0446)<.0003;
   const thigh=x<0?8:14,amount=smooth(.335,.655,seam?y+.0007:y);
   blendJoint(data,i,thigh,amount);
  }
  return data;
 }
 // The fitted cuff used to follow the palm almost rigidly. Spread the
 // wrist rotation over the lower sleeve so its wall clears the forearm.
 // Keep the same two bones, with the dominant influence first for DQ.
 function cuffWeights(data){
  for(let i=0;i<data.length;i+=16){
   const x=data[i],y=data[i+1];
   // The cuff trim shares a material with the trousers. Some hip
   // vertices are just as far from the centre as the sleeve.
   const hand=x<0?7:13,a=data[i+8],b=data[i+9];
   if(y>=.960||!((a===hand&&b===hand-1)||(b===hand&&a===hand-1)))continue;
   const weight=1-smooth(.830,.970,y);
   data[i+8]=weight>=.5?hand:hand-1;
   data[i+9]=weight>=.5?hand-1:hand;
   data[i+12]=Math.max(weight,1-weight);
   data[i+13]=1-data[i+12];
  }
 }
 // The fitted jacket is closed at Y=.963. Its hem sits on the waistband
 // (top Y=1.025). Stop below the pocket piping and leave sleeves untouched.
 function hem(data,part){
  if(part==='jacket'||part==='pants')cuffWeights(data);
  for(let i=0;i<data.length;i+=16){
   const x=data[i],y=data[i+1],z=data[i+2],r=Math.abs(x);
   if(y<.96||y>=1.084||r>.18)continue;
   // The two strips of zipper tape are packed with the trousers. The
   // teeth are a separate metal part. All three follow the jacket fabric.
   if(part==='pants'&&!(r>.0026&&r<.0065&&y>.979&&z>.09))continue;
   const t=Math.max(0,(y-.963)/.121),f=1-t*t*(3-2*t);
   const sx=1+.135*f,sz=1+.085*f,lift=.046;
   data[i]=x*sx;data[i+1]=y+lift*f;data[i+2]=z*sz;
   // Inverse transpose of the taper, including the vertical compression.
   const slope=-6*t*(1-t)/.121;
   const nx=data[i+3]/sx,nz=data[i+5]/sz;
   const ny=(data[i+4]-slope*(.135*x*nx+.085*z*nz))/(1+lift*slope);
   const len=Math.hypot(nx,ny,nz);
   data[i+3]=nx/len;data[i+4]=ny/len;data[i+5]=nz/len;
  }
 }
 D.GarmentFit=Object.freeze({jeans,knees,lining,hem});
})(DC);
