/* QA only. Call immediately after playerCompare.frame in the base pose.
   Keep the opaque depth attachment read-only. EQUAL includes depth ties,
   so it bounds possible contributions before transparency and postprocessing. */
(function(global) {
  'use strict';
  global.urbanNeckCoverage=function(r,report) {
    const g=r.gl, program=r.sceneProgram, {w:width,h:height,depthTex}=r.scene;
    const parts=r.playerOutfitParts.filter(p=>p.name==='jacket'||p.name==='shirt');
    if (!depthTex || parts.length!==2 || parts.some(p=>r.meshes[p.key].dynamicCount!==1)) {
      throw Error('Expected a depth texture and one instance per urban garment');
    }
    const saved={};
    for (const name of [
      'CURRENT_PROGRAM','VERTEX_ARRAY_BINDING','ARRAY_BUFFER_BINDING','ACTIVE_TEXTURE',
      'TRANSFORM_FEEDBACK_BINDING','TRANSFORM_FEEDBACK_BUFFER_BINDING',
      'DRAW_FRAMEBUFFER_BINDING','READ_FRAMEBUFFER_BINDING','VIEWPORT','SCISSOR_BOX',
      'COLOR_WRITEMASK','DEPTH_WRITEMASK','DEPTH_FUNC','BLEND_EQUATION_RGB','BLEND_EQUATION_ALPHA',
      'BLEND_SRC_RGB','BLEND_DST_RGB','BLEND_SRC_ALPHA','BLEND_DST_ALPHA'
    ]) saved[name]=g.getParameter(g[name]);
    const flags=[g.BLEND,g.DEPTH_TEST,g.CULL_FACE,g.SCISSOR_TEST,g.DITHER,g.RASTERIZER_DISCARD];
    const enabled=flags.map(flag=>g.isEnabled(flag));
    const skin=g.getUniformLocation(program,'uSkinned'), chunk=g.getUniformLocation(program,'uChunkOffset');
    const oldSkin=g.getUniform(program,skin), oldChunk=g.getUniform(program,chunk);
    const textures=[];
    let target;
    try {
      // Transform feedback already includes the origin offset used by r.vp.
      const geometry=global.qaExtractWorld(r,parts);
      const faces=report.faces.map(({part,triangle})=>{
        const start=9*triangle, data=geometry[part].world;
        const world=[0,3,6].map(i=>data.slice(start+i,start+i+3));
        const pixels=world.map(q=>{
          const projected=global.DC.M4.project(r.vp,q);
          if (!projected || !projected.every(Number.isFinite)) throw Error('Invalid neck projection');
          return [(1+projected[0])*width/2,(1-projected[1])*height/2];
        });
        const [a,b,c]=pixels;
        const areaPx2=Math.abs((b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1]))/2;
        return {part,triangle,world,pixels,areaPx2};
      });

      // The post pass left the scene color and depth bound to units 0 and 1.
      for (const unit of [g.TEXTURE0,g.TEXTURE1]) {
        g.activeTexture(unit);
        textures.push(g.getParameter(g.TEXTURE_BINDING_2D));
      }
      target=r.targetBuffer(width,height,false);
      g.bindTexture(g.TEXTURE_2D,r.reflection.tex);
      g.activeTexture(g.TEXTURE0);
      g.bindTexture(g.TEXTURE_2D,r.shadowTex);
      g.framebufferTexture2D(g.FRAMEBUFFER,g.DEPTH_ATTACHMENT,g.TEXTURE_2D,depthTex,0);
      if (g.checkFramebufferStatus(g.FRAMEBUFFER)!==g.FRAMEBUFFER_COMPLETE) throw Error('Incomplete coverage target');
      g.useProgram(program);
      g.uniform1i(skin,2);
      g.uniform3f(chunk,0,0,0);
      g.viewport(0,0,width,height);
      g.disable(g.CULL_FACE);
      g.disable(g.DITHER);
      g.enable(g.SCISSOR_TEST);
      g.depthMask(false);
      g.depthFunc(g.EQUAL);
      g.colorMask(true,true,true,true);
      g.enable(g.BLEND);
      g.blendEquation(g.FUNC_ADD);
      g.blendFunc(g.ZERO,g.ZERO);

      function count(part,first,n,pixels,pad) {
        const xs=pixels.map(p=>p[0]), ys=pixels.map(p=>p[1]);
        const x=Math.max(0,Math.floor(Math.min(...xs))-pad), y=Math.max(0,Math.floor(Math.min(...ys))-pad);
        const w=Math.min(width,Math.ceil(Math.max(...xs))+pad)-x;
        const h=Math.min(height,Math.ceil(Math.max(...ys))+pad)-y;
        const result={rect:[x,y,Math.max(0,w),Math.max(0,h)],rasterized:0,equal:0};
        if (w<=0 || h<=0) return result;
        g.bindVertexArray(r.meshes[part.key].vao);
        g.scissor(x,height-y-h,w,h);
        const bytes=new Uint8Array(w*h*4);
        for (const pass of ['rasterized','equal']) {
          if (pass==='equal') g.enable(g.DEPTH_TEST); else g.disable(g.DEPTH_TEST);
          g.clearBufferfv(g.COLOR,0,[1,1,1,1]);
          g.drawArraysInstanced(g.TRIANGLES,first,n,1);
          g.readPixels(x,height-y-h,w,h,g.RGBA,g.UNSIGNED_BYTE,bytes);
          if (g.getError()!==g.NO_ERROR) throw Error('Coverage readback failed: '+part.name);
          for (let i=3;i<bytes.length;i+=4) if (bytes[i]===0) result[pass]++;
        }
        if (result.equal>result.rasterized) throw Error('Depth coverage exceeded raster coverage');
        return result;
      }
      for (const face of faces) {
        const part=parts.find(p=>p.name===face.part);
        Object.assign(face,count(part,3*face.triangle,3,face.pixels,2));
      }
      // Replay both whole garments in a common window around the seam.
      const windowPixels=faces.flatMap(face=>face.pixels);
      const controls=parts.map(p=>({part:p.name,...count(p,0,p.vertices,windowPixels,32)}));
      if (!controls.every(c=>c.equal>0)) throw Error('Missing garment in the depth control window');
      return {width,height,faces,controls};
    } finally {
      g.useProgram(program);
      g.uniform1i(skin,oldSkin);
      g.uniform3fv(chunk,oldChunk);
      g.useProgram(saved.CURRENT_PROGRAM);
      g.bindVertexArray(saved.VERTEX_ARRAY_BINDING);
      g.bindBuffer(g.ARRAY_BUFFER,saved.ARRAY_BUFFER_BINDING);
      g.bindTransformFeedback(g.TRANSFORM_FEEDBACK,saved.TRANSFORM_FEEDBACK_BINDING);
      g.bindBuffer(g.TRANSFORM_FEEDBACK_BUFFER,saved.TRANSFORM_FEEDBACK_BUFFER_BINDING);
      g.bindFramebuffer(g.DRAW_FRAMEBUFFER,saved.DRAW_FRAMEBUFFER_BINDING);
      g.bindFramebuffer(g.READ_FRAMEBUFFER,saved.READ_FRAMEBUFFER_BINDING);
      if (target) r.deleteTarget(target); // target.depthTex is null, scene owns the attachment.
      textures.forEach((tex,i)=>{ g.activeTexture(g.TEXTURE0+i); g.bindTexture(g.TEXTURE_2D,tex); });
      g.activeTexture(saved.ACTIVE_TEXTURE);
      g.viewport(...saved.VIEWPORT);
      g.scissor(...saved.SCISSOR_BOX);
      g.colorMask(...saved.COLOR_WRITEMASK);
      g.depthMask(saved.DEPTH_WRITEMASK);
      g.depthFunc(saved.DEPTH_FUNC);
      g.blendEquationSeparate(saved.BLEND_EQUATION_RGB,saved.BLEND_EQUATION_ALPHA);
      g.blendFuncSeparate(saved.BLEND_SRC_RGB,saved.BLEND_DST_RGB,saved.BLEND_SRC_ALPHA,saved.BLEND_DST_ALPHA);
      flags.forEach((flag,i)=>{ if (enabled[i]) g.enable(flag); else g.disable(flag); });
    }
  };
})(window);
