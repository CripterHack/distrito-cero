// Frame the game's actual Nómada visit. The diagnostic second draw hides only the selected
// actor's groom in the main colour camera; its shadow and all the other characters stay.
async data => {
  const {r, sim} = marketQA, gl = r.gl
  if (!sim.restore(data) || !(await r.playerOutfitReady)) throw Error('Missing visit or outfit')
  const p = sim.player, look = sim.appearance
  if (sim.characterName !== 'Nómada' || look.hairStyle !== 0 || p.car !== null) throw Error('Unexpected saved look')
  const origin = [p.x, p.z], actors = sim.peds.filter(n => !n.hidden && !n.visualModel && DC.Appearance.actorLook(n).hairStyle === 0)
  const citizen = actors.sort((a,b) => DC.distance(a,p) - DC.distance(b,p))[0]
  if (!citizen) throw Error('No short-haired pedestrian in the seeded population')
  r.previewStudio = false
  r.quality = 'high'
  r.previewSize = {width: 420, height: 340}
  r.resize()
  r.resetSectors()
  r.syncSectors(100)
  r.motionTracker.clear()
  let target = p, slot = null, meshes = [], inspect = false
  const originalPerson = r.renderPerson, originalAdd = r.add
  r.renderPerson = function(n, player, ...args) {
    const selected = inspect
    inspect = target === p ? !!player : n === target
    try {return originalPerson.call(this, n, player, ...args)} finally {inspect = selected}
  }
  r.add = function(list, key, ...args) {
    if (inspect && key.startsWith('groom_')) {
      meshes.push(key)
      const partSlot = args[11]
      if (slot !== null && slot !== partSlot) throw Error('Mixed cast slots')
      slot = partSlot
    }
    return originalAdd.call(this, list, key, ...args)
  }
  function frame(hide) {
    const framebuffer = gl.bindFramebuffer, rewritten = []
    const calls = new Set(), draw = gl.drawArraysInstanced
    gl.drawArraysInstanced = function(mode, first, count, instances) {
      if (gl.getParameter(gl.DRAW_FRAMEBUFFER_BINDING) === r.scene.fb) {
        const vao = gl.getParameter(gl.VERTEX_ARRAY_BINDING)
        for (const key of meshes) if (r.meshes[key].vao === vao) calls.add(key)
      }
      return draw.call(this,mode,first,count,instances)
    }
    gl.bindFramebuffer = function(which, fb) {
      const result = framebuffer.call(this, which, fb)
      if (!hide || fb !== r.scene.fb || which === gl.READ_FRAMEBUFFER || rewritten.length) return result
      const old = gl.getParameter(gl.ARRAY_BUFFER_BINDING)
      for (const name of meshes) {
        const rows = r.dynamic[name], buffer = r.meshes[name].dynamicBuffer
        gl.bindBuffer(gl.ARRAY_BUFFER, buffer)
        for (let k = 0; k < rows.length; k += 16) if (rows[k + 15] === slot) {
          rewritten.push([buffer,k+1,rows[k+1]])
          gl.bufferSubData(gl.ARRAY_BUFFER, (k+1)*4, new Float32Array([-10000]))
        }
      }
      gl.bindBuffer(gl.ARRAY_BUFFER,old)
      return result
    }
    try {
      meshes = []
      slot = null
      r.frame = 0
      r.lightTime = -1
      r.lightVP = null
      r.render(sim)
      gl.finish()
      if (calls.size !== 2 || meshes.length !== 2 || (hide && rewritten.length !== 2) || gl.getError())
        throw Error('Missing native groom draws '+JSON.stringify({meshes,slot,calls:[...calls],hidden:rewritten.length}))
      return r.canvas.toDataURL('image/png').split(',')[1]
    } finally {
      gl.bindFramebuffer = framebuffer
      gl.drawArraysInstanced = draw
      const old=gl.getParameter(gl.ARRAY_BUFFER_BINDING)
      for (const [buffer,offset,value] of rewritten) {
        gl.bindBuffer(gl.ARRAY_BUFFER, buffer)
        gl.bufferSubData(gl.ARRAY_BUFFER, offset * 4, new Float32Array([value]))
      }
      gl.bindBuffer(gl.ARRAY_BUFFER,old)
    }
  }
  function headPose() {
    const idx=(slot-200)*DC.SkinRig.paletteStride+4*16
    return Array.from(r.posePixels.slice(idx,idx+16))
  }
  window.groomMotion = ([scene, index]) => {
    let distance, angle, lift, height, fov
    if (scene === 'lod') {
      target = citizen
      // Stage one ordinary seeded citizen on the open sidewalk, with the player moving
      // outward through both real hysteresis boundaries. Keep the camera fixed in a pair.
      if (!index) Object.assign(citizen, {
        x: origin[0], z: origin[1], yaw: 0, hidden: false, phase: 0, speed: 0, moveSpeed: 0,
      })
      const playerRange = [19.18,19.22,49.42,49.48][index]
      if (!index) {
        p.x = citizen.x
        p.z = citizen.z + 5
        frame(false)
      }
      p.x = citizen.x
      p.z = citizen.z + playerRange
      distance = index < 2 ? 19.2 : 49.45
      angle = 0
      lift = .35
      height = 1.65
      fov = .67
    } else {
      target=p
      if (scene === 'walk') {
        for (let i = 0; i < 6; i++) sim.step(1 / 60, {throttle: .55, lookYaw: 0})
      }
      distance = .78
      angle = .63 + (scene === 'orbit' ? index * .012 : 0)
      lift = .57
      height = 1.69
      fov = .59
    }
    const ground=r.playerSurface(target.x,target.z).shadow-.003
    const at=[target.x,ground+height,target.z], eye=[target.x+Math.sin(angle)*distance,at[1]+lift,target.z+Math.cos(angle)*distance]
    Object.assign(r.camera,{eye,target:at,initialized:true}); r.fovOverride=fov
    const visible=frame(false), palette=headPose(), groom=meshes.slice(), actorSlot=slot
    const control=frame(true)
    if(JSON.stringify(palette)!==JSON.stringify(headPose()) || actorSlot!==slot) throw Error('Diagnostic draw changed the pose')
    const lod=Number(groom[0].split('_')[2]), expected=scene==='lod'?[0,1,1,2][index]:0
    if(lod!==expected) throw Error('Unexpected LOD '+JSON.stringify({groom,expected}))
    return {visible,control,groom,lod,head:palette,pos:[target.x,target.z],yaw:target.yaw,phase:target.walk||0,
      time:sim.time,playerRange:DC.distance(p,target),camera:{eye,at,fov},slot:actorSlot}
  }
  return {origin,look,actor:citizen.personId,variant:citizen.variant,canvas:[r.canvas.width,r.canvas.height]}
}
