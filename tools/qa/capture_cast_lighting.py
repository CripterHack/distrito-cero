"""Compare two production street actors under native daylight, a controlled low key, and night."""

import argparse
import base64
import hashlib
import json
from pathlib import Path

import numpy as np
from PIL import Image

from capture_market_pedestrian import SETUP, launch_options, load_page, sync_playwright

SCRIPT = Path(__file__).with_name("player_comparison_stage.js")
LIGHTS = ("day", "raking", "night")
VIEWS = {
    "pair": {"view": "street", "who": "group"},
    "player": {"view": "front", "who": "player"},
    "resident": {"view": "front", "who": "resident"},
    "neck": {"view": "neckline", "who": "player"},
}
SET_LIGHT = """(mode) => {
  const { r } = marketQA
  // The normal street path sets the sun each frame; use the native light and shadow paths
  // with a controlled 12-degree key only in the designated raking-light fixture.
  if (!window.castLight) {
    const grazing = DC.normalize([1, Math.hypot(1, 0.12) * Math.tan((12 * Math.PI) / 180), 0.12]),
      state = { mode, normal: r.sun }
    Object.defineProperty(r, 'sun', {
      configurable: true,
      get() {
        return state.mode === 'raking' ? grazing : state.normal
      },
      set(value) {
        state.normal = value
      },
    })
    window.castLight = state
  }
  castLight.mode = mode
  r.daylight = mode === 'night' ? 0.055 : 0.83
  r.lightTime = -1
  r.lightVP = null
}"""
SAMPLE = """(options) => {
  const { r } = marketQA,
    gl = r.gl,
    program = r.sceneProgram,
    { omit, ...pose } = options
  let frame
  if (!omit) frame = playerCompare.frame(pose)
  else {
    // Keep both actors in the shadow pass and leave contact decals intact. Hide only the
    // indicated palette slot's skinned instances while drawing the main color framebuffer.
    const bind = gl.bindFramebuffer,
      patched = []
    function write(hidden) {
      const old = gl.getParameter(gl.ARRAY_BUFFER_BINDING)
      for (const entry of patched) {
        gl.bindBuffer(gl.ARRAY_BUFFER, entry.buffer)
        gl.bufferSubData(gl.ARRAY_BUFFER, entry.offset, new Float32Array([hidden ? -10000 : entry.y]))
      }
      gl.bindBuffer(gl.ARRAY_BUFFER, old)
    }
    gl.bindFramebuffer = function (target, fb) {
      const result = bind.call(this, target, fb)
      if (fb !== r.scene.fb || target === gl.READ_FRAMEBUFFER || patched.length) return result
      const resident = r.dynamic.marketPed0
      if (resident.length !== 16) throw Error('Expected one native resident instance')
      const slot = omit === 'resident' ? resident[15] : 200
      for (const [name, mesh] of Object.entries(r.meshes)) {
        if (!mesh.crowd || (omit === 'playerHair' && !name.startsWith('groom_'))) continue
        if (omit === 'tailored' && name !== 'hero_jacket' && name !== 'hero_pants') continue
        const instances = r.dynamic[name]
        for (let i = 0; i < instances.length; i += 16)
          if (instances[i + 15] === slot)
            patched.push({ buffer: mesh.dynamicBuffer, offset: (i + 1) * 4, y: instances[i + 1] })
      }
      write(true)
      return result
    }
    try {
      frame = playerCompare.frame(pose)
    } finally {
      gl.bindFramebuffer = bind
      write(false)
    }
    if (omit === 'tailored' ? patched.length !== 2 :
        patched.length < (omit === 'resident' ? 1 : omit === 'playerHair' ? 2 : 5))
      throw Error('Incomplete actor color control')
    frame.colorControl = { hidden: omit, instances: patched.length }
  }
  const uniform = (key) => gl.getUniform(program, gl.getUniformLocation(program, key))
  if (castLight.programIndex === undefined) {
    const sources = gl.getAttachedShaders(program).map((s) => gl.getShaderSource(s))
    castLight.programIndex = playerCompare.sources.findIndex((group) =>
      sources.every((src) => group.some((s) => s.source === src)),
    )
  }
  if (!Object.values(frame.shaderPrograms).every((ids) => ids.includes(castLight.programIndex)))
    throw Error('Measured lighting program did not draw this actor')
  const actual = Array.from(uniform('uSun')),
    day = uniform('uDaylight')
  const lamps = Array.from({ length: 12 }, (_, i) => Array.from(uniform('uLights[' + i + ']'))).flat()
  if (lamps.some((v, i) => Math.abs(v - r.lights[i]) > 0.0001)) throw Error('Uploaded street lamps differ')
  if (
    Math.abs(day - r.daylight) > 0.0001 ||
    actual.some((v, i) => Math.abs(v - r.sun[i]) > 0.00001) ||
    uniform('uStudio') !== 0 ||
    uniform('uShadows') !== 1
  )
    throw Error('Street lighting was not applied to the native scene shader')
  const vp = Array.from(uniform('uLightVP'))
  if (vp.some((v, i) => Math.abs(v - r.lightVP[i]) > 0.00001))
    throw Error('Shadow matrix differs from scene lighting')
  if (gl.getError() !== gl.NO_ERROR) throw Error('Native light uniform lookup or color control failed')
  return { ...frame, light: { sun: actual, day, eye: Array.from(uniform('uEye')), lamps, shadowVP: vp } }
}"""


def pixels(path):
    with Image.open(path) as im:
        return np.asarray(im.convert("RGB"))


def capture(html, out, neck_only=False):
    out.mkdir(parents=True, exist_ok=True)
    data = html.read_bytes()
    result = {
        "htmlSha256": hashlib.sha256(data).hexdigest(),
        "frames": {},
        "drawSets": {},
        "visible": {},
    }
    errors = []
    with sync_playwright() as pw, pw.chromium.launch(**launch_options()) as browser:
        p = load_page(browser, data.decode(), errors)
        result["environment"] = p.evaluate(SETUP)
        result["environment"].pop("clips")
        if not p.evaluate(
            "async()=>{const r=DC_APP.renderer;await r.playerOutfitReady;return !!r.playerOutfitLoaded}"
        ):
            raise RuntimeError("Embedded player outfit did not load")
        result["version"] = p.locator('meta[name="application-version"]').get_attribute("content")
        result["stage"] = p.evaluate(SCRIPT.read_text())
        result["chromium"] = browser.version
        p.evaluate("()=>playerCompare.setProfile('dark')")

        def shot(name, **opts):
            record = p.evaluate(SAMPLE, opts)
            png = base64.b64decode(record.pop("png"))
            (out / (name + ".png")).write_bytes(png)
            draw = record.pop("geometry")
            key = next((k for k, v in result["drawSets"].items() if v == draw), None)
            if key is None:
                key = f"cast{len(result['drawSets'])}"
                result["drawSets"][key] = draw
            result["frames"][name] = {
                **record,
                "geometry": key,
                "pngSha256": hashlib.sha256(png).hexdigest(),
            }
            print(name, flush=True)

        selected_views = {"neck": VIEWS["neck"]} if neck_only else VIEWS
        for light in LIGHTS:
            p.evaluate(SET_LIGHT, light)
            for view, options in selected_views.items():
                shot(f"{light}-{view}", **options)
            if neck_only:
                continue
            for actor in ("player", "resident"):
                name = f"{light}-without-{actor}"
                shot(name, view="street", who="group", omit=actor)
                present = pixels(out / f"{light}-pair.png").astype(int)
                absent = pixels(out / f"{name}.png").astype(int)
                mask = np.max(np.abs(present - absent), axis=2) > 6
                y, x = np.nonzero(mask)
                if len(x) < 8000:
                    raise AssertionError((name, len(x)))
                result["visible"][name] = {
                    "pixels": len(x),
                    "bounds": [int(x.min()), int(y.min()), int(x.max() + 1), int(y.max() + 1)],
                }

        if not neck_only:
            p.evaluate(SET_LIGHT, "day")
            p.evaluate("()=>{playerCompare.startMotion();playerCompare.setProfile('dark')}")
            for i in range(19):
                if i:
                    p.evaluate("()=>playerCompare.walkTicks(4)")
                shot(f"walk-{i:02}", view="street", who="group")
        result["linkedPrograms"] = [
            [
                {"stage": s["type"], "sha256": hashlib.sha256(s["source"].encode()).hexdigest()}
                for s in program
            ]
            for program in p.evaluate("()=>playerCompare.sources")
        ]
        if errors:
            raise RuntimeError(errors)
    (out / "report.json").write_text(json.dumps(result, separators=(",", ":")) + "\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--html", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument(
        "--neck-only", action="store_true", help="Capture only the three registered wardrobe closeups"
    )
    args = parser.parse_args()
    capture(args.html, args.output, args.neck_only)
