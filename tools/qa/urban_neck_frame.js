// Private WebGL page only. The original shader, lighting, palette and draw order stay in place.
({ view, daylight, mode }) => {
  const { r } = marketQA, gl = r.gl
  const pair = view === 'urbanPair'
  const uniforms = (p, name) => gl.getUniform(p, r.uniform(p, name))
  const png = () => r.canvas.toDataURL('image/png').split(',')[1]
  const originalDraw = gl.drawArraysInstanced
  const clothes = new Set(['jacket', 'shirt'].map(name => r.meshes['playerOutfit_' + name].vao))
  const visited = new Set()

  // Bind a tangent normal of exactly (0, 0, 1) only for the two player garment draws.
  // The resident also samples texture unit 13, so the previous binding must be restored.
  function flatNormal() {
    const tex = gl.createTexture(), original = gl.getParameter(gl.TEXTURE_BINDING_2D)
    gl.bindTexture(gl.TEXTURE_2D, tex)
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA16F, 1, 1, 0, gl.RGBA, gl.FLOAT, new Float32Array([.5,.5,1,1]))
    for (const key of [gl.TEXTURE_MIN_FILTER, gl.TEXTURE_MAG_FILTER])
      gl.texParameteri(gl.TEXTURE_2D, key, gl.NEAREST)
    gl.bindTexture(gl.TEXTURE_2D, original)
    gl.drawArraysInstanced = function (...args) {
      const vao = gl.getParameter(gl.VERTEX_ARRAY_BINDING)
      if (!clothes.has(vao) || gl.getParameter(gl.DRAW_FRAMEBUFFER_BINDING) !== r.scene.fb)
        return originalDraw.apply(gl, args)
      if (visited.has(vao) || gl.getParameter(gl.CURRENT_PROGRAM) !== r.sceneProgram ||
          uniforms(r.sceneProgram, 'uPlayerCoatNormal') !== 13) throw Error('Unexpected garment draw')
      visited.add(vao)
      const unit = gl.getParameter(gl.ACTIVE_TEXTURE)
      gl.activeTexture(gl.TEXTURE13)
      const map = gl.getParameter(gl.TEXTURE_BINDING_2D)
      try {
        if (map !== r.playerOutfitTextures[1]) throw Error('Missing normal atlas')
        gl.bindTexture(gl.TEXTURE_2D, tex)
        return originalDraw.apply(gl, args)
      } finally {
        gl.bindTexture(gl.TEXTURE_2D, map)
        gl.activeTexture(unit)
      }
    }
    return tex
  }

  // Replay only the final triangle, using the same color and depth textures.
  function withoutContacts(frame) {
    if (gl.getParameter(gl.CURRENT_PROGRAM) !== r.postProgram ||
        gl.getParameter(gl.DRAW_FRAMEBUFFER_BINDING) || !r.scene.depthTex)
      throw Error('Expected the production post pass')
    const location = r.uniform(r.postProgram, 'uContactScale')
    const scale = gl.getUniform(r.postProgram, location)
    if (!(scale > 0)) throw Error('Missing contact shading')
    frame.contactScale = scale
    try {
      gl.uniform1f(location, 0)
      gl.drawArrays(gl.TRIANGLES, 0, 3)
      frame.noContact = png()
    } finally {
      gl.uniform1f(location, scale)
      gl.drawArrays(gl.TRIANGLES, 0, 3)
    }
    if (png() !== frame.png) throw Error('Contact replay changed the reference')
  }

  r.motionTracker.clear()
  r.daylight = daylight
  let neutral
  try {
    neckProbe.set(mode === 'normal' ? 'base' : mode)
    if (mode === 'normal') neutral = flatNormal()
    const frame = sampleNeck({ view, who: pair ? 'group' : 'player' })
    if (neutral && visited.size !== 2) throw Error('Missing garment normal control')
    frame.vp = Array.from(uniforms(r.sceneProgram, 'uVP'))
    frame.pose = Array.from(r.heroPalette)
    if (mode === 'base') {
      withoutContacts(frame)
      frame.coverage = urbanNeckCoverage(r, neckProbe.report)
    }
    if (gl.getError() || gl.isContextLost()) throw Error('Invalid neck capture')
    return frame
  } finally {
    gl.drawArraysInstanced = originalDraw
    if (neutral) gl.deleteTexture(neutral)
    neckProbe.set('base')
  }
}
