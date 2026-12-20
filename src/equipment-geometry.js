/* Original, shared equipment meshes. Metric fictional silhouettes, never a fabrication model. */
'use strict';
(function(D){
 const steel=[.13,.18,.21],dark=[.035,.052,.060],grip=[.030,.038,.041],silver=[.43,.51,.55],cyan=[.14,.72,1],amber=[.8,.46,.12];
 const specs={};
 for(const w of D.Equipment.catalog){const parts=[];const box=(p,s,c=steel,m=3,role='body')=>parts.push({kind:'box',p,s,c,m,role});const tube=(p,r,len,c=steel,m=3,inner=0)=>parts.push({kind:'tube',p,r,len,c,m,inner});
  // Closed, chamfered shrouds. Each cross-section defines forward station,
  // half-width, lower and upper edge, and corner cut in the local frame.
  const shell=(c,...rings)=>parts.push({kind:'shell',c,m:3,rings});
  if(w.kind==='none'){specs[w.id]=parts;continue;}
  if(w.kind==='optics'){
   // Offset the eyecups inboard of the barrels. Leave the outside of
   // each barrel available for the two hands on the shared rig.
   box([0,-.008,.025],[.18,.025,.07],dark);
   const glass=[.035,.22,.27];
   for(const side of [-1,1]){
    const x=side*.064,eye=side*.03365;
    tube([x,0,.05],.050,.15,dark,4);
    tube([x,0,.117],.052,.018,silver);
    tube([x,0,.128],.043,.004,glass,6);
    tube([eye,0,-.0595],.0175,.075,grip,4);
    tube([eye,0,-.078],.020,.006,silver);
    tube([eye,0,-.101],.018,.022,grip,4,.0135);
    tube([eye,0,-.098],.0136,.002,glass,6);
   }
   tube([0,.028,.017],.017,.035,silver);
  }else if(w.id==='baton'){
   tube([0,0,.21],.025,.52,dark,3);tube([0,0,-.08],.031,.16,grip,4);tube([0,0,.003],.040,.019,silver);for(let j=0;j<6;j++)tube([0,0,-.13+j*.022],.033,.006,steel,4);
  }else if(w.id==='blade'){
   box([0,-.004,-.085],[.045,.047,.16],grip,4);box([0,0,.007],[.10,.030,.016],silver);parts.push({kind:'blade',c:silver,m:3});
  }else if(w.id==='grenade'){
   tube([0,0,.01],.059,.14,[.14,.19,.12],4);tube([0,0,.085],.03,.022,steel);box([0,.035,.03],[.017,.035,.14],silver);for(let z=-.04;z<.07;z+=.025)tube([0,0,z],.062,.003,dark);
  }else{
   const sidearm=['pistol','revolver'].includes(w.id),tech=['emp','gauss'].includes(w.id),len=w.length;
   box([0,0,.08],[sidearm?.061:tech?.15:.10,sidearm?.07:.115,sidearm?.23:.31],tech?dark:steel);
   parts.push({kind:'grip',p:[0,-.11,-.016],s:[.060,.17,.080],c:grip,m:4,role:'grip'});box([0,-.055,.052],[.026,.065,.024],silver);box([0,-.086,.066],[.059,.019,.11],dark);
   if(w.id==='pistol')box([0,-.18,-.016],[.056,.08,.072],dark,3,'magazine');
   if(!sidearm){box([0,-.135,.12],[.058,.18,.095],dark,3,['smg','rifle','sniper','gauss','emp'].includes(w.id)?'magazine':'body');if(['rifle','smg','shotgun','sniper'].includes(w.id)){const lift=w.id==='sniper'?.0595:0;box([0,-.050+lift,-.15],[.048,.052,.15],grip,4);box([0,-.0745+lift,-.2295],[.052,.079,.018],dark);}else{box([0,-.012,-.14],[.064,.097,.14],grip,4);box([0,-.012,-.222],[.068,.14,.033],dark);}}
   const barrelStart=sidearm?.21:.26,barrelLength=len-barrelStart;
   if(w.id==='launcher'){
    tube([0,.06,.16],.105,.98,dark,4,.067);tube([0,.06,.68],.11,.035,silver,3,.067);box([.11,.065,.07],[.04,.047,.15],[.07,.25,.20]);
   }else if(w.id==='gauss'){
    box([0,.012,.36],[.145,.115,.50],steel);for(const x of[-.074,.074])box([x,.012,.52],[.024,.09,.64],silver);
    for(let j=0;j<7;j++){tube([0,.012,.24+j*.080],.11,.032,steel,3,.054);tube([0,.012,.26+j*.080],.088,.012,cyan,0,.059);}
    box([0,.078,.10],[.10,.015,.105],cyan,0);tube([0,.012,.83],.07,.045,dark,3,.043);
   }else if(w.id==='emp'){
    tube([0,.035,.21],.122,.23,steel,3,.065);tube([0,.035,.35],.13,.038,silver,3,.055);tube([0,.035,.34],.057,.05,cyan,0);
    for(const x of[-.135,.135])box([x,.038,.21],[.025,.13,.23],dark);box([0,.117,.08],[.085,.016,.09],cyan,0);
   }else{
    tube([0,.014,barrelStart+barrelLength/2],sidearm?.018:.019,barrelLength,steel,3,.008);tube([0,.014,len-.012],.028,.042,dark,3,.010);
    // Leave the shared index arc clear underneath the cosmetic drum.
    if(w.id==='revolver')tube([0,0,.08],.057,.09,silver);
    // The silhouettes meet the existing sight marks above the calibrated
    // hand contacts. Reuse the same material groups for the whole frame.
    if(sidearm){
     if(w.id==='pistol'){
      shell(dark,[-.039,.027,.018,.044,.005],[-.025,.034,.009,.056,.009],
       [.184,.034,.009,.056,.009],[.237,.031,.009,.051,.007],[.251,.025,.012,.038,.005]);
      shell(steel,[.163,.029,-.024,.019,.005],[.201,.030,-.024,.020,.006],[.249,.025,-.008,.020,.005]);
      for(const side of [-1,1]){
       // Narrow polished bands interrupt the darker planes of the slide.
       box([side*.034,.018,.082],[.0018,.004,.123],steel);
       for(let i=0;i<5;i++)box([side*.034,.034,-.019+i*.009],[.002,.023,.004],steel);
       box([side*.034,.038,.114],[.0014,.006,.059],silver);
      }
     }else{
      // A raised spine leaves the flanks of the drum clear for the support hand.
      shell(dark,[-.04,.023,.020,.048,.004],[-.023,.032,.018,.061,.008],
       [.015,.032,.018,.061,.007],[.042,.022,.033,.064,.005],[.119,.022,.033,.064,.005],
       [.147,.029,.017,.061,.006],[.191,.029,.017,.053,.006],[.237,.019,.024,.048,.005]);
      shell(steel,[.152,.028,-.028,.033,.008],[.193,.028,-.028,.035,.009],
       [.226,.028,-.018,.035,.008],[.302,.024,-.018,.035,.006],[.327,.020,.002,.034,.004]);
      for(const side of [-1,1]){
       box([side*.024,.049,.080],[.005,.005,.083],steel);
       box([side*.027,.005,.252],[.002,.008,.038],dark);
      }
      tube([0,.014,.312],.026,.009,silver,3,.018);
     }
     // A recessed highlight at the rear references the original dark silhouette.
     box([0,.063,-.017],[.023,.004,.002],silver);
    }else{
     const compact=w.id==='smg',pump=w.id==='shotgun';
     shell(dark,[-.044,.044,.029,.051,.007],[-.019,.051,.020,.061,.009],
      [.158,.051,.020,.061,.009],[.215,.047,.020,.060,.009],[.252,.041,.016,.053,.008]);
     // The top fairing overlaps the foregrip, barrel and the original sight blade.
     shell(steel,[.223,.037,.014,.046,.007],[.263,.041,.019,.054,.009],
      [.378,.038,.014,.054,.008],[.417,.027,.009,.051,.007],[.437,.022,.009,.049,.005]);
     for(const side of [-1,1]){
      box([side*.051,.037,.067],[.002,.016,.085],steel);
      for(let i=0;i<(compact?3:pump?2:5);i++)box([side*.051,.038,.116+i*.010],[.003,.018,.005],steel);
      box([side*.024,.053,.320],[.008,.005,.121],dark);
     }
     if(pump){
      tube([0,.014,.513],.023,.169,steel,3,.019);
      tube([0,.014,.608],.024,.035,dark,3,.019);
     }else if(!compact){
      tube([0,.014,.488],.026,.118,dark,3,.019);
      for(const z of [.459,.477,.495])tube([0,.014,z],.029,.008,steel,3,.026);
     }
     if(w.id==='sniper'){
      for(const z of [.007,.186]){
       box([0,.0835,z],[.037,.049,.026],steel);
       tube([0,.133,z],.041,.027,steel,3,.035);
      }
     }
    }
    if(w.id==='shotgun')tube([0,-.045,.31],.034,.22,grip,4);
    if(w.id==='smg'||w.id==='rifle'||w.id==='sniper'){box([0,.060,.15],[.047,.012,.28],dark);for(let j=0;j<7;j++)box([0,.067,.045+j*.03],[.048,.005,.010],steel);}
    if(w.id==='sniper'){tube([0,.133,.12],.036,.28,dark);tube([0,.133,.275],.047,.054,silver,3,.029);tube([0,.133,.30],.028,.004,[.04,.2,.24],6);box([0,.085,.07],[.046,.075,.026],steel);}
    else{box([0,.062,sidearm?.22:.42],[.012,.035,.023],dark);box([0,.061,-.01],[.045,.025,.013],dark);}
    if(!sidearm)box([0,-.005,.31],[.09,.08,.20],grip,4);
   }
   for(const x of[-1,1]){if(!sidearm)box([x*(tech?.077:.053),-.006,.06],[.006,.031,.055],silver);for(let j=0;j<3;j++)box([x*.032,-.075-j*.033,-.016],[.006,.007,.064],steel,4);}
  }
  specs[w.id]=parts;
 }
 function build(id){const buckets=new Map(),out=[];
  for(const p of specs[id]||[]){const key=(p.role||'body')+':'+p.m+':'+p.c.join(),v=buckets.get(key)||{name:'part'+buckets.size,role:p.role||'body',material:p.m,color:p.c,data:[]};buckets.set(key,v);
   const tri=(a,b,c,na,nb,nc)=>{const n=na||D.normalize(D.cross(b.map((v,i)=>v-a[i]),c.map((v,i)=>v-a[i])));for(const [q,norm]of[[a,n],[b,nb||n],[c,nc||n]])v.data.push(...q,...norm,q[2],q[1]);};
   if(p.kind==='box'){const [x,y,z]=p.p,[a,b,c]=p.s.map(v=>v*.5),pts=[[-a,-b,-c],[a,-b,-c],[a,b,-c],[-a,b,-c],[-a,-b,c],[a,-b,c],[a,b,c],[-a,b,c]].map(q=>[q[0]+x,q[1]+y,q[2]+z]);for(const f of[[0,3,2,1],[4,5,6,7],[0,4,7,3],[1,2,6,5],[3,7,6,2],[0,1,5,4]]){tri(pts[f[0]],pts[f[1]],pts[f[2]]);tri(pts[f[0]],pts[f[2]],pts[f[3]]);}}
   if(p.kind==='shell'){
    let lower;
    for(const [z,x,lo,hi,b] of p.rings){
     const rim=[[-x+b,lo],[x-b,lo],[x,lo+b],[x,hi-b],[x-b,hi],[-x+b,hi],[-x,hi-b],[-x,lo+b]].map(([a,h])=>[a,h,z]);
     for(let i=0;i<8;i++){
      const j=(i+1)%8;
      if(lower){
       tri(lower[i],lower[j],rim[j]);
       tri(lower[i],rim[j],rim[i]);
      }else tri([0,(lo+hi)/2,z],rim[j],rim[i]);
      if(z===p.rings[p.rings.length-1][0])tri([0,(lo+hi)/2,z],rim[i],rim[j]);
     }
     lower=rim;
    }
   }
   if(p.kind==='grip'){
    const N=20,[x,y,z]=p.p,[rx,h,rz]=[p.s[0]/2,p.s[1],p.s[2]/2],ring=[[-.5,.78],[-.44,.96],[0,1],[.44,.96],[.5,.78]];
    const pt=(j,i)=>{const a=i*2*Math.PI/N,[v,r]=ring[j];return[x+rx*r*Math.cos(a),y+v*h,z+rz*r*Math.sin(a)];};
    const normal=(j,i)=>{const a=i*2*Math.PI/N,lo=Math.max(0,j-1),hi=Math.min(ring.length-1,j+1),slope=(ring[hi][1]-ring[lo][1])/((ring[hi][0]-ring[lo][0])*h);return D.normalize([Math.cos(a)/rx,-slope,Math.sin(a)/rz]);};
    for(let j=0;j<ring.length-1;j++)for(let i=0;i<N;i++){const A=pt(j,i),B=pt(j,i+1),C=pt(j+1,i+1),F=pt(j+1,i),na=normal(j,i),nb=normal(j,i+1),nc=normal(j+1,i+1),nf=normal(j+1,i);tri(A,F,C,na,nf,nc);tri(A,C,B,na,nc,nb);}
    for(let i=0;i<N;i++){tri([x,y-h/2,z],pt(0,i),pt(0,i+1),[0,-1,0],[0,-1,0],[0,-1,0]);tri([x,y+h/2,z],pt(ring.length-1,i+1),pt(ring.length-1,i),[0,1,0],[0,1,0],[0,1,0]);}
   }
   if(p.kind==='blade'){const a=[-.026,0,.015],b=[.026,0,.015],c=[.016,0,.22],tip=[-.017,0,.32],t=[0,.006,.15],u=[0,-.006,.15];for(const [s,e]of[[a,b],[b,c],[c,tip],[tip,a]]){tri(s,e,t);tri(e,s,u);}}
   if(p.kind==='tube'){const [x,y,z]=p.p,lo=z-p.len*.5,hi=z+p.len*.5,N=16,r=p.r,ri=p.inner||0;for(let i=0;i<N;i++){const a=i*2*Math.PI/N,b=(i+1)*2*Math.PI/N,pt=(ang,rad,zz)=>[x+Math.cos(ang)*rad,y+Math.sin(ang)*rad,zz],A=pt(a,r,lo),B=pt(b,r,lo),C=pt(b,r,hi),F=pt(a,r,hi),na=[Math.cos(a),Math.sin(a),0],nb=[Math.cos(b),Math.sin(b),0];tri(A,B,C,na,nb,nb);tri(A,C,F,na,nb,na);
     if(ri){const aa=pt(a,ri,lo),bb=pt(b,ri,lo),cc=pt(b,ri,hi),ff=pt(a,ri,hi);tri(bb,aa,ff);tri(bb,ff,cc);tri(F,C,cc);tri(F,cc,ff);tri(B,A,aa);tri(B,aa,bb);}else{tri([x,y,hi],F,C);tri([x,y,lo],B,A);}}}
  }
  for(const p of buckets.values())out.push({...p,data:new Float32Array(p.data)});return out;
 }
 function icon(id){if(id==='unarmed')return'<svg viewBox="0 0 160 64" aria-hidden="true"><path d="M57 51V28c0-6 7-6 7 0V14c0-5 7-5 7 0v13V10c0-5 7-5 7 0v17V13c0-5 7-5 7 0v20l7-7c5-4 10 1 6 6L83 51Z" fill="currentColor"/></svg>';
  if(id==='binoculars')return'<svg viewBox="0 0 160 64" aria-hidden="true"><g fill="none" stroke="currentColor" stroke-width="4"><circle cx="57" cy="37" r="19"/><circle cx="103" cy="37" r="19"/><circle cx="57" cy="37" r="12"/><circle cx="103" cy="37" r="12"/><path d="m39 31 6-20h22l6 20m12 0 7-20h22l7 20M74 25h12"/></g></svg>';
  // Fit both axes. A width-only scale clips the bottom of the short grips.
  const profiles=(specs[id]||[]).map(s=>{
   if(s.kind==='shell')return s.rings.map(r=>[r[0],r[3]]).concat(s.rings.slice().reverse().map(r=>[r[0],r[2]]));
   if(s.kind==='blade')return [[.01,.006],[.22,.006],[.32,0],[.01,-.006]];
   const halfZ=s.kind==='tube'?s.len/2:s.s[2]/2,halfY=s.kind==='tube'?s.r:s.s[1]/2;
   return [[s.p[2]-halfZ,s.p[1]+halfY],[s.p[2]+halfZ,s.p[1]-halfY]];
  });
  const points=profiles.flat(),forward=points.map(p=>p[0]),height=points.map(p=>p[1]);
  const rear=Math.min(...forward),front=Math.max(...forward),bottom=Math.min(...height),top=Math.max(...height);
  const scale=Math.min(140/(front-rear),56/(top-bottom));
  const x=z=>80+(z-(front+rear)/2)*scale,y=h=>32-(h-(bottom+top)/2)*scale;
  const shapes=profiles.map((profile,i)=>{
   if(profile.length>2)return `<polygon points="${profile.map(([z,h])=>[x(z),y(h)]).join(' ')}"/>`;
   const [[a,b],[c,d]]=profile;
   return `<rect x="${x(a)}" y="${y(b)}" width="${(c-a)*scale}" height="${(b-d)*scale}" rx="${specs[id][i].kind==='tube'?2:1}"/>`;
  }).join('');
  return `<svg viewBox="0 0 160 64" aria-hidden="true"><g fill="currentColor">${shapes}</g></svg>`;
 }
 D.EquipmentGeometry=Object.freeze({build,icon});
})(DC);
