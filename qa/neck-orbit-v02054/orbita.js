// Sólo para la página de QA. Una escena, un reloj y una secuencia de render continua.
() => {
  const {r, sim} = marketQA, g = r.gl
  const {w,h} = r.scene, n = r.shadowSize
  const uniform = (program, key) => g.getUniform(program, r.uniform(program, key))
  const png = () => r.canvas.toDataURL('image/png').split(',')[1]
  const bytes = a => {
    const chunks = []
    for (let i=0; i<a.length; i+=32768)
      chunks.push(String.fromCharCode(...a.subarray(i,i+32768)))
    return btoa(chunks.join(''))
  }

  // WebGL 2 no permite readPixels de profundidad directamente. Empaquetar
  // los valores de DEPTH_COMPONENT24 en RGB sin filtrado ni tramado.
  const reader = g.createProgram()
  for (const [type,source] of [
    [g.VERTEX_SHADER, '#version 300 es\nvoid main(){gl_Position=vec4(gl_VertexID==1?3.:-1.,gl_VertexID==2?3.:-1.,0.,1.);}'],
    [g.FRAGMENT_SHADER, `#version 300 es
    precision highp float;
    precision highp int;
    uniform highp sampler2D sourceDepth;
    out vec4 result;
    void main(){
      float d=texelFetch(sourceDepth,ivec2(gl_FragCoord.xy),0).r;
      uint v=uint(round(d*16777215.));
      result=vec4(float(v>>16),float((v>>8)&255u),float(v&255u),255.)/255.;
    }`]
  ]) {
    const s = g.createShader(type)
    g.shaderSource(s,source)
    g.compileShader(s)
    if (!g.getShaderParameter(s,g.COMPILE_STATUS)) throw Error(g.getShaderInfoLog(s))
    g.attachShader(reader,s)
    g.deleteShader(s)
  }
  g.linkProgram(reader)
  if (!g.getProgramParameter(reader,g.LINK_STATUS)) throw Error(g.getProgramInfoLog(reader))
  const scene = r.targetBuffer(w,h,false), shadow = r.targetBuffer(n,n,false)
  g.bindFramebuffer(g.FRAMEBUFFER,null)
  function depth(texture,target) {
    g.useProgram(reader)
    g.bindFramebuffer(g.FRAMEBUFFER,target.fb)
    g.viewport(0,0,target.w,target.h)
    g.bindTexture(g.TEXTURE_2D,texture)
    g.uniform1i(g.getUniformLocation(reader,'sourceDepth'),0)
    g.drawArrays(g.TRIANGLES,0,3)
    const a = new Uint8Array(4*target.w*target.h)
    g.readPixels(0,0,target.w,target.h,g.RGBA,g.UNSIGNED_BYTE,a)
    return a
  }

  // Comprobar los píxeles de piel contra la profundidad opaca. Reutilizar
  // las instancias ya montadas, sin cambiar el color ni la profundidad nativos.
  function skin() {
    const p = r.sceneProgram
    const prev = ['uSkinned','uChunkOffset'].map(k=>uniform(p,k))
    const blend = ['BLEND_SRC_RGB','BLEND_DST_RGB','BLEND_SRC_ALPHA','BLEND_DST_ALPHA'].map(k=>g.getParameter(g[k]))
    const previousDepth = g.getParameter(g.DEPTH_FUNC)
    g.framebufferTexture2D(g.FRAMEBUFFER,g.DEPTH_ATTACHMENT,g.TEXTURE_2D,r.scene.depthTex,0)
    g.bindTexture(g.TEXTURE_2D,r.shadowTex)
    g.activeTexture(g.TEXTURE1)
    g.bindTexture(g.TEXTURE_2D,r.reflection.tex)
    g.activeTexture(g.TEXTURE0)
    g.useProgram(p)
    g.uniform1i(r.uniform(p,'uSkinned'),2)
    g.uniform3f(r.uniform(p,'uChunkOffset'),0,0,0)
    g.enable(g.DEPTH_TEST)
    g.depthFunc(g.EQUAL)
    g.depthMask(false)
    g.enable(g.BLEND)
    g.blendFunc(g.ZERO,g.ZERO)
    g.colorMask(false,false,false,true)
    try {
      const mesh = r.meshes.hero_face
      if (r.dynamic.hero_face[15]!==200 || mesh.dynamicCount<1) throw Error('Player face must be the first instance')
      g.bindVertexArray(mesh.vao)
      g.drawArraysInstanced(g.TRIANGLES,0,mesh.count,1)
      const a = new Uint8Array(w*h*4)
      g.readPixels(0,0,w,h,g.RGBA,g.UNSIGNED_BYTE,a)
      return a
    } finally {
      g.bindVertexArray(r.emptyVAO)
      g.disable(g.BLEND)
      g.blendFuncSeparate(...blend)
      g.colorMask(true,true,true,true)
      g.depthMask(true)
      g.depthFunc(previousDepth)
      g.disable(g.DEPTH_TEST)
      g.uniform1i(r.uniform(p,'uSkinned'),prev[0])
      g.uniform3fv(r.uniform(p,'uChunkOffset'),prev[1])
      g.framebufferTexture2D(g.FRAMEBUFFER,g.DEPTH_ATTACHMENT,g.TEXTURE_2D,null,0)
      g.activeTexture(g.TEXTURE1)
      g.bindTexture(g.TEXTURE_2D,r.scene.depthTex)
      g.activeTexture(g.TEXTURE0)
    }
  }

  window.orbit = ({angle, index}) => {
    const render = r.render, draw = r.drawMeshes
    const {frame,lightTime,lightVP} = r
    let updates = 0
    r.drawMeshes = function(...args) {
      if (g.getParameter(g.DRAW_FRAMEBUFFER_BINDING)===r.shadowFB) updates++
      return draw.apply(this,args)
    }
    // El escenario de fotos reinicia la caché en cada toma. Sólo se permite
    // ese arranque en la primera. La cámara guarda la referencia a eye.
    r.render = function(...args) {
      if (index) Object.assign(r,{frame,lightTime,lightVP})
      const {eye,target} = r.camera
      eye[0] = target[0]+.93*Math.sin(angle)
      eye[2] = target[2]+.93*Math.cos(angle)
      if (sim.world.blocked(eye[0],eye[2],.1) || !sim.world.visible(eye[0],eye[2],target[0],target[2]))
        throw Error('Blocked orbit')
      return render.apply(this,args)
    }
    let row
    try {
      row = sampleOrbit({view:'neckline',who:'player'})
    } finally {
      r.render = render
      r.drawMeshes = draw
    }
    row.frame = r.frame
    row.shadowUpdates = updates
    row.origin = Array.from(r.renderOrigin)
    row.vp = Array.from(uniform(r.sceneProgram,'uVP'))
    row.pose = Array.from(r.heroPalette)
    const location = r.uniform(r.postProgram,'uContactScale')
    row.scale = g.getUniform(r.postProgram,location)
    if (!(row.scale>0) || g.getParameter(g.CURRENT_PROGRAM)!==r.postProgram ||
        g.getParameter(g.DRAW_FRAMEBUFFER_BINDING) || !r.scene.depthTex ||
        r.frame!==index+1 || updates!==Number(index%3===0)) throw Error('Unexpected render sequence')
    try {
      g.uniform1f(location,0)
      g.drawArrays(g.TRIANGLES,0,3)
      row.off = png()
    } finally {
      g.uniform1f(location,row.scale)
      g.drawArrays(g.TRIANGLES,0,3)
    }
    if (png()!==row.png) throw Error('Post pass did not restore the original')
    const dither = g.isEnabled(g.DITHER)
    try {
      g.disable(g.DITHER)
      row.shadow = bytes(depth(r.shadowTex,shadow))
      const original = depth(r.scene.depthTex,scene)
      const visible = skin()
      for (let i=0;i<visible.length;i++) {
        if (i%4!==3 && original[i]!==visible[i]) throw Error('Depth readback changed')
      }
      row.depth = bytes(visible)
    } finally {
      g.bindFramebuffer(g.FRAMEBUFFER,null)
      g.viewport(0,0,w,h)
      g.bindTexture(g.TEXTURE_2D,r.scene.tex)
      if (dither) g.enable(g.DITHER)
      g.useProgram(r.postProgram)
    }
    if (g.getError() || g.isContextLost()) throw Error('Invalid WebGL readback')
    return row
  }
}
