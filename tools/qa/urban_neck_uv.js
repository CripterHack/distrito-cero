/* Browser QA only. Run between controlled frames in a private page.
   The two urban meshes use drawArrays, with one 16-float record per corner.
   Always call set('base') in a finally block before leaving the comparison. */
(function(global) {
  'use strict';
  const stride=16, faceSize=3*stride;
  const expected={
    jacket:{material:54, count:5165, faces:[4089,4243,4245,4578,5132], excluded:[1961]},
    shirt:{material:55, count:870, faces:[419,450,801], excluded:[]}
  };

  function determinant([a,b,c]) {
    return (b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1]);
  }

  // Displace just one coordinate of a repeated corner by one uint16 step.
  // Prefer the largest positive determinant (the lining projects onto X,-Z).
  // Keep the same level-zero texel. Filtering and derivatives can still change.
  function separate(uv,size) {
    let best, area=0;
    for (const [i,p] of uv.entries()) {
      if (!uv.some((q,j)=>i!==j && p[0]===q[0] && p[1]===q[1])) continue;
      for (const axis of [0,1]) for (const step of [-1,1]) {
        const candidate=Math.fround(p[axis]+step/65535);
        if (Math.floor(candidate*size)!==Math.floor(p[axis]*size)) continue;
        const trial=uv.map(row=>row.slice());
        trial[i][axis]=candidate;
        const det=determinant(trial);
        if (det>area) { best=trial; area=det; }
      }
    }
    if (!best) throw Error('Cannot separate the repeated UV inside its texel');
    return best;
  }

  function inspect(part,base,report) {
    const faces=[], excluded=[];
    for (let offset=0; offset<base.length; offset+=faceSize) {
      const corners=[offset,offset+stride,offset+2*stride];
      const uv=corners.map(i=>[base[i+6],base[i+7]]);
      if (determinant(uv)!==0) continue;
      const positions=corners.map(i=>[base[i],base[i+1],base[i+2]]);
      const [a,b,c]=positions;
      const u=b.map((x,j)=>x-a[j]), v=c.map((x,j)=>x-a[j]);
      const areaM2=Math.hypot(u[1]*v[2]-u[2]*v[1], u[2]*v[0]-u[0]*v[2], u[0]*v[1]-u[1]*v[0])/2;
      const face={part,triangle:offset/faceSize,positions,uv,areaM2};
      (areaM2===0 ? excluded : faces).push(face);
    }
    // The rear source sliver has zero 3D area too. Do not edit it or silently
    // retarget the comparison when the emitter or triangle order changes.
    for (const [key,rows] of Object.entries({faces,excluded})) {
      if (rows.map(row=>row.triangle).join(',')!==expected[part][key].join(',')) {
        throw Error('Unexpected '+part+' UV inventory: '+key);
      }
    }
    const uv=base.slice(), omit=base.slice();
    for (const face of faces) {
      const at=faceSize*face.triangle;
      face.correctedUV=separate(face.uv,report.textureSize);
      face.correctedUV.forEach((pair,j)=>uv.set(pair,at+j*stride+6));
      // Copy all attributes, including joint weights. The three corners must
      // coincide even after the real vertex shader poses the player.
      for (const j of [1,2]) omit.copyWithin(at+j*stride,at,at+stride);
    }
    report.faces.push(...faces);
    report.excluded.push(...excluded);
    return {offsets:faces.map(f=>f.triangle*faceSize),base,uv,omit};
  }

  global.urbanNeckUV=function(r) {
    const gl=r.gl, textureSize=global.DC.PlayerOutfitMaps.size;
    if (!r.playerOutfitLoaded || textureSize!==1024) throw Error('Urban outfit maps not ready');
    const report={textureSize,faces:[],excluded:[]};
    function bound(fn) {
      const previous=gl.getParameter(gl.ARRAY_BUFFER_BINDING);
      try { return fn(); }
      finally { gl.bindBuffer(gl.ARRAY_BUFFER,previous); }
    }
    const plans=bound(()=>Object.entries(expected).map(([part,spec])=>{
      const key='playerOutfit_'+part, mesh=r.meshes[key];
      if (!mesh?.skinned || mesh.count!==3*spec.count ||
          !r.playerUrbanParts.some(p=>p.key===key && p.material===spec.material)) {
        throw Error('Unexpected urban mesh: '+part);
      }
      const base=new Float32Array(mesh.count*stride);
      gl.bindBuffer(gl.ARRAY_BUFFER,mesh.vbo);
      if (gl.getBufferParameter(gl.ARRAY_BUFFER,gl.BUFFER_SIZE)!==base.byteLength) {
        throw Error('Unexpected buffer size: '+part);
      }
      gl.getBufferSubData(gl.ARRAY_BUFFER,0,base);
      if (gl.getError()!==gl.NO_ERROR || !base.every(Number.isFinite)) throw Error('Invalid buffer: '+part);
      return {key,vbo:mesh.vbo,readback:new Uint32Array(base.length),...inspect(part,base,report)};
    }));

    function write(mode) {
      for (const plan of plans) {
        const data=plan[mode];
        gl.bindBuffer(gl.ARRAY_BUFFER,plan.vbo);
        for (const at of plan.offsets) {
          gl.bufferSubData(gl.ARRAY_BUFFER,at*4,data.subarray(at,at+faceSize));
        }
        gl.getBufferSubData(gl.ARRAY_BUFFER,0,plan.readback);
        const words=new Uint32Array(data.buffer);
        if (gl.getError()!==gl.NO_ERROR || !plan.readback.every((word,i)=>word===words[i])) {
          throw Error('VBO readback mismatch: '+plan.key+' '+mode);
        }
      }
    }
    function set(mode) {
      if (!['base','uv','omit'].includes(mode)) throw Error('Unknown UV comparison mode');
      if (gl.isContextLost() || plans.some(p=>r.meshes[p.key]?.vbo!==p.vbo)) {
        throw Error('Urban meshes changed during the comparison');
      }
      return bound(()=>{
        try { write(mode); }
        catch (error) {
          if (mode!=='base') write('base');
          throw error;
        }
        return mode;
      });
    }
    return {report,set};
  };
})(window);
