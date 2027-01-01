// Observe the normal player and the seeded resident in a real Mercado street scene.
() => {
  const { r, sim, ped, live, storage } = marketQA,
    gl = r.gl,
    p = sim.player,
    route = ped.sidewalkRoute
  const step = (input = {}) => sim.step(1 / 60, input)
  sim.interact('car')
  for (let i = 0; i < 720 && sim.access; i++) step()
  if (p.car !== null) throw Error('Player did not leave the starter car')
  // Capture the seeded resident immediately after the positive-Z leg ends.
  for (
    let i = 0;
    i < 1800 && !(route.towardEnd === false && route.wait > 2.36 && Math.cos(ped.yaw) > 0.99);
    i++
  )
    step()
  if (route.wait < 2.36 || Math.cos(ped.yaw) < 0.99)
    throw Error('Cannot reproduce the front-facing street stop')
  const side = 1.12
  Object.assign(p, {
    x: ped.x + side,
    z: ped.z,
    yaw: 0,
    y: 0,
    vy: 0,
    vx: 0,
    vz: 0,
    walk: 0,
    moveSpeed: 0,
    actualSpeed: 0,
    moving: false,
  })
  r.motionTracker.clear()
  r.motionScene = sim
  const ground = r.playerSurface(p.x, p.z).shadow - 0.003
  if (sim.world.blocked(p.x, p.z, 0.35) || Math.abs(ground - ped.groundY) > 0.008)
    throw Error('Unequal curb ' + JSON.stringify([ground, ped.groundY, p.x, p.z]))
  const programs = new Map(),
    sources = []
  const profiles = {
    standard: {},
    dark: {
      skin: 4,
      coat: 5,
      pants: 3,
      hair: 0,
      hairStyle: 6,
      eyes: 2,
      build: 0.78,
      face: 0.65,
      neck: 0.4,
      neckLength: -0.35,
    },
    fair: {
      skin: 5,
      coat: 6,
      pants: 2,
      hair: 5,
      hairStyle: 8,
      eyes: 3,
      build: -0.8,
      face: -0.6,
      neck: -0.42,
      neckLength: 0.4,
    },
  }
  function setProfile(key, outfit = 0) {
    const original = DC.Appearance.default(),
      look = Object.assign(original, profiles[key])
    if (Object.hasOwn(look, 'outfit')) look.outfit = outfit
    sim.setIdentity('Prueba', look)
    if (Object.hasOwn(look, 'outfit') && (!r.playerOutfitLoaded || sim.appearance.outfit !== outfit))
      throw Error('Outfit was not ready or persisted')
  }
  function camera(view, who) {
    const focus = who === 'player' ? p : ped
    const group = who === 'group'
    const angles = { neckOblique: 0.61, threeQuarter: 0.61, back: Math.PI, crown: 0.79, whorl: -2.77, sleeve: 1.16, knee: 0.82 }
    const theta = (group ? ped.yaw : focus.yaw) + (angles[view] || 0)
    const street = [3.36, 0.99, 0.16, 0.7]
    const neck = [0.93, 1.445, 0.025, 0.54]
    const framing = {
      street, back: street,
      urbanPair: [1.99, 1.346, 0.08, 0.595],
      neckline: neck, neckOblique: neck,
      clothes: [1.43, 1.1, 0.035, 0.72],
      lapel: [1.18, 1.25, 0.05, 0.65],
      sleeve: [1.05, 1.22 - 0.20 * (focus.crouch || 0), 0.03, 0.63],
      knee: [1.10, 0.49 - 0.10 * (focus.crouch || 0), 0.02, 0.64],
      eyes: [0.84, who === 'resident' ? 1.721 : 1.607, 0.012, 0.265],
      crown: [0.68, who === 'resident' ? 1.794 : 1.68, 0.27, 0.53],
      whorl: [0.25, 1.70, 0.63, 0.54],
    }
    const [distance, height, lift, fov] = framing[view] || [0.84, who === 'resident' ? 1.704 : 1.59, 0.012, 0.54]
    const x = group ? (p.x + ped.x) / 2 : focus.x,
      z = group ? (p.z + ped.z) / 2 : focus.z
    const target = [x, ground + height, z],
      eye = [x + Math.sin(theta) * distance, target[1] + lift, z + Math.cos(theta) * distance]
    if (sim.world.blocked(eye[0], eye[2], 0.1) || !sim.world.visible(eye[0], eye[2], x, z))
      throw Error('Obstructed camera ' + view)
    Object.assign(r.camera, { eye, target, initialized: true })
    r.fovOverride = fov
    return { eye, target, fov }
  }
  function frame({ view = 'street', who = 'group', omit, profile, outfit = 0 } = {}) {
    if (profile) setProfile(profile, outfit)
    const shot = camera(view, who),
      parts = { player: new Set(), resident: new Set() },
      visits = { player: 0, resident: 0 }
    const render = r.renderPerson,
      add = r.add,
      bind = gl.bindVertexArray,
      arrays = gl.drawArraysInstanced,
      elements = gl.drawElementsInstanced
    const fbBind = gl.bindFramebuffer,
      use = gl.useProgram
    let drawFb = gl.getParameter(gl.DRAW_FRAMEBUFFER_BINDING),
      program = gl.getParameter(gl.CURRENT_PROGRAM)
    gl.bindFramebuffer = function (which, fb) {
      const result = fbBind.call(this, which, fb)
      if (which === gl.FRAMEBUFFER || which === gl.DRAW_FRAMEBUFFER) drawFb = fb
      return result
    }
    gl.useProgram = function (pgm) {
      const value = use.call(this, pgm)
      program = pgm
      return value
    }
    const keyOf = new Map(Object.entries(r.meshes).map(([name, mesh]) => [mesh.vao, name]))
    let actor = null,
      vao = null
    const main = new Map()
    r.renderPerson = function (n, isPlayer, ...args) {
      const prev = actor
      actor = isPlayer ? 'player' : n === ped ? 'resident' : null
      try {
        if (actor) visits[actor]++
        if (!omit || actor !== omit) return render.call(this, n, isPlayer, ...args)
      } finally {
        actor = prev
      }
    }
    r.add = function (list, key, ...args) {
      if (actor && list === r.dynamic && r.meshes[key]?.crowd) {
        parts[actor].add(key)
        // Each appearance may lazily allocate a native hairstyle VAO during this render.
        keyOf.set(r.meshes[key].vao, key)
      }
      return add.call(this, list, key, ...args)
    }
    gl.bindVertexArray = function (v) {
      vao = v
      return bind.call(this, v)
    }
    function note(count) {
      const key = keyOf.get(vao)
      if (!key || !r.meshes[key].crowd || drawFb !== r.scene.fb) return
      if (!programs.has(program)) {
        if (!gl.getProgramParameter(program, gl.LINK_STATUS)) throw Error('Unlinked native program')
        programs.set(program, sources.length)
        sources.push(
          gl
            .getAttachedShaders(program)
            .map((shader) => ({
              type: gl.getShaderParameter(shader, gl.SHADER_TYPE),
              source: gl.getShaderSource(shader),
            })),
        )
      }
      main.set(key, { count, program: programs.get(program) })
    }
    gl.drawArraysInstanced = function (mode, offset, count, n) {
      note(count)
      return arrays.call(this, mode, offset, count, n)
    }
    gl.drawElementsInstanced = function (mode, count, type, offset, n) {
      note(count)
      return elements.call(this, mode, count, type, offset, n)
    }
    try {
      r.frame = 0
      r.lightTime = -1
      r.lightVP = null
      r.render(sim)
      gl.finish()
    } finally {
      r.renderPerson = render
      r.add = add
      gl.bindFramebuffer = fbBind
      gl.useProgram = use
      gl.bindVertexArray = bind
      gl.drawArraysInstanced = arrays
      gl.drawElementsInstanced = elements
    }
    if (gl.isContextLost() || gl.getError() || r.streamStats.pending)
      throw Error('Invalid or incomplete WebGL output')
    if (!(visits.player === 1 && visits.resident === 1))
      throw Error('Lost a production actor ' + JSON.stringify(visits))
    const geometry = {},
      shaderPrograms = {}
    for (const [kind, keys] of Object.entries(parts)) {
      if (omit === kind) continue
      if (!keys.size || ![...keys].every((k) => main.has(k)))
        throw Error(
          'Missing native draw ' + kind + ': ' + JSON.stringify([...keys].filter((k) => !main.has(k))),
        )
      geometry[kind] = [...keys].sort()
      shaderPrograms[kind] = [...new Set(geometry[kind].map((k) => main.get(k).program))]
    }
    if (geometry.resident && !geometry.resident.includes('marketPed0'))
      throw Error('Resident is not the authored LOD0')
    if (geometry.player?.includes('marketPed0')) throw Error('Resident mesh substituted for player')
    if (geometry.player && Object.hasOwn(sim.appearance, 'outfit')) {
      const urban = sim.appearance.outfit === 0,
        expected = ['jacket', 'shirt', 'jeans', 'shoes'].map((k) => 'playerOutfit_' + k)
      if (
        expected.some((k) => geometry.player.includes(k) !== urban) ||
        !geometry.player.includes('hero_face') ||
        !geometry.player.includes('hero_skin')
      )
        throw Error('Wardrobe draw or native identity mismatch')
    }
    if (
      live !== JSON.stringify(DC_APP.sim.serialize()) ||
      storage !== JSON.stringify([...qaCharacterStorage])
    )
      throw Error('Changed live state')
    return {
      png: r.canvas.toDataURL('image/png').split(',')[1],
      shot,
      geometry,
      shaderPrograms,
      visits,
      time: sim.time,
      player: [p.x, p.z, p.yaw, p.walk, p.moveSpeed],
      resident: [ped.x, ped.z, ped.yaw, ped.phase, ped.moveSpeed],
      look: sim.appearance,
    }
  }
  function startMotion() {
    setProfile('standard')
    // Wait through the authored stop and turn. Both actors then walk the return leg.
    for (let i = 0; i < 360 && (ped.moveSpeed < 1.2 || Math.cos(ped.yaw) > -0.99); i++) step()
    if (ped.moveSpeed < 1.2 || Math.cos(ped.yaw) > -0.99) throw Error('Resident did not begin the return leg')
    Object.assign(p, { x: ped.x + side, z: ped.z, yaw: Math.PI })
    for (let i = 0; i < 21; i++) walkTicks(1)
  }
  function walkTicks(ticks) {
    for (let i = 0; i < ticks; i++) {
      step({ throttle: 1.35 / 3.3, lookYaw: Math.PI })
      r.updateDynamic(sim)
    }
    if (ped.panic || Math.cos(ped.yaw) > -0.99 || p.z > ped.z + 0.25 || p.z < ped.z - 0.25)
      throw Error('Actors lost parallel walk')
  }
  window.playerCompare = { frame, setProfile, startMotion, walkTicks, sources }
  return {
    ground,
    player: [p.x, p.z],
    resident: [ped.x, ped.z],
    yaw: ped.yaw,
    look: sim.appearance,
    simTime: sim.time,
  }
}
