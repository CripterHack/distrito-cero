/* Use the fitted-cloth stream attached to the production VAO during the export's
   UV draw, retaining the unique per-corner UV charts used by the editable model. */
([key, normal]) => {
 const gl=DC_APP.renderer.gl, native=DC_APP.renderer.meshes[key].vao;
 const previous=gl.getParameter(gl.VERTEX_ARRAY_BINDING);
 gl.bindVertexArray(native);
 if(!gl.getVertexAttrib(11,gl.VERTEX_ATTRIB_ARRAY_ENABLED)) throw Error('Missing native cloth stream '+key);
 const buffer=gl.getVertexAttrib(11,gl.VERTEX_ATTRIB_ARRAY_BUFFER_BINDING);
 const size=gl.getVertexAttrib(11,gl.VERTEX_ATTRIB_ARRAY_SIZE);
 const type=gl.getVertexAttrib(11,gl.VERTEX_ATTRIB_ARRAY_TYPE);
 const norm=gl.getVertexAttrib(11,gl.VERTEX_ATTRIB_ARRAY_NORMALIZED);
 const stride=gl.getVertexAttrib(11,gl.VERTEX_ATTRIB_ARRAY_STRIDE);
 const offset=gl.getVertexAttribOffset(11,gl.VERTEX_ATTRIB_ARRAY_POINTER);
 gl.bindVertexArray(previous);
 const draw=gl.drawArrays;
 gl.drawArrays=function(...args){
  const bound=gl.getParameter(gl.ARRAY_BUFFER_BINDING);
  gl.bindBuffer(gl.ARRAY_BUFFER,buffer); gl.enableVertexAttribArray(11);
  gl.vertexAttribPointer(11,size,type,norm,stride,offset);
  gl.bindBuffer(gl.ARRAY_BUFFER,bound);
  return draw.apply(gl,args);
 };
 try{return readProfileColor(key,normal);} finally{gl.drawArrays=draw;}
}
