"""Compara los efectos de la pistola y la primera obstrucción en el juego WebGL."""
import argparse
import base64
from hashlib import sha256
import json
from pathlib import Path
import struct
import sys

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'qa/garment-motion-v02041'))
import captura

# Las caras de los dos paneles quedan una antes y otra después de la salida de simulación.
CASES = {'calle': 0, 'cerca': .58, 'bloqueo': .35}

PREPARE = """
  const before = s.equipment.ammo.pistol.loaded;
  const measured = {flashes:[], segments:[], muzzles:[]};
  const panel = c.panel && {x:s.player.x, z:s.player.z+c.panel+.0175, w:.37, d:.035, h:2.2};
  const {drawEquipment, segment, add, renderReactive} = r;
  const nearby = s.world.nearby;
  if (panel) s.world.nearby = function(...args) {return [...nearby.apply(this,args),panel];};
  s.weaponEffects.length = s.weaponMarks.length = s.dynamics.particles.length = 0;
  s.weaponRng = D.rng(17821);
  if (!s.fireWeapon(D.Equipment.get('pistol'))) throw Error('Fallo al iniciar el disparo');
  const shot = s.weaponEffects.find(f=>f.kind==='trace');
  if (!shot) throw Error('Falta traza de simulación');
  measured.shot = {from:shot.from.slice(), to:shot.to.slice(), mark:s.weaponMarks.at(-1)?.point||null,
    before, after:s.equipment.ammo.pistol.loaded, aim:s.equipment.aimWeight, ready:s.equipment.handling.ready};
  const frozen = JSON.stringify([s.equipment,s.weaponEffects,s.weaponMarks]);
  r.drawEquipment = function(sim,m,e) {
    measured.lift = this.playerSurfaceFrame.lift;
    measured.muzzles.push([m.muzzle[0],m.muzzle[1]+measured.lift,m.muzzle[2]]);
    return drawEquipment.call(this,sim,m,e);
  };
  r.add = function(...args) {
    const [instances,mesh,,,,,,,color,,emission] = args;
    const result = add.apply(this,args);
    if (mesh==='sphere' && emission===2 && color[0]===1 && color[1]===.63 && color[2]===.23)
      measured.flashes.push(instances[mesh].slice(-16,-13));
    return result;
  };
  r.segment = function(...args) {
    const [from,to] = args;
    const length = this.dynamic.body.length;
    const result = segment.apply(this,args);
    if (to.every((p,i)=>Math.abs(p-shot.to[i])<1e-8)) {
      const midpoint = this.dynamic.body.slice(length,length+3);
      if (midpoint.length!==3 || midpoint.some((v,i)=>Math.abs(v-(from[i]+to[i])/2)>1e-8))
        throw Error('El centro del segmento instanciado se ha desplazado');
      measured.segments.push({from:from.slice(),to:to.slice()});
    }
    return result;
  };
  r.renderReactive = function(sim) {
    if (panel) this.add(this.dynamic,'body',panel.x,panel.h/2,panel.z,panel.w,panel.h,panel.d,[.29,.25,.19],3);
    return renderReactive.call(this,sim);
  };
  try {r.render(s);r.gl.finish();} finally {
    Object.assign(r,{drawEquipment,segment,add,renderReactive});s.world.nearby=nearby;
  }
  if (JSON.stringify([s.equipment,s.weaponEffects,s.weaponMarks])!==frozen)
    throw Error('Cambió el estado de disparo al dibujar');
"""


def stage():
    script = captura.stage()
    for old, new in [('r.render(s);r.gl.finish();', PREPARE),
                     ('return {glError,finitePalette,actors:', 'return {measured,glError,finitePalette,actors:')]:
        if script.count(old) != 1:
            raise ValueError('Escena de SPEC-002 incompatible')
        script = script.replace(old, new)
    return script


FRAME = """c=>{
 const r=DC_APP.renderer,m=DCCharacterBenchmark.applyCase(c);
 if (!r.playerOutfitLoaded || m.actors!==1 || m.characterLOD[0]!==1 ||
     !m.storageUntouched || !m.liveSimulationUntouched || m.selected!=='pistol' ||
     m.equipment.selected!=='pistol') throw Error('Escena de pistola inesperada');
 return {png:r.canvas.toDataURL('image/png').split(',')[1],camera:m.camera,glError:m.glError,
   palette:Array.from(r.heroPalette),...m.measured};
}"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('html', type=Path)
    parser.add_argument('out', type=Path)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=False)
    raw = args.html.read_bytes()
    report = dict(html=sha256(raw).hexdigest(), frames={})
    errors = []
    with sync_playwright() as pw, pw.chromium.launch(**captura.launch_options()) as browser:
        page = browser.new_page(viewport={'width': 630, 'height': 336}, device_scale_factor=1, offline=True)
        page.on('pageerror', lambda e: errors.append(str(e)))
        page.on('console', lambda m: errors.append(m.text) if m.type == 'error' else None)
        page.on('request', lambda r: errors.append(r.url) if r.url.startswith(('http:', 'https:')) else None)
        page.set_content(raw.decode().replace('<script>', '<script>' + captura.FIX, 1), timeout=360000)
        page.wait_for_function('!!window.DC_APP', timeout=360000, polling=50)
        page.evaluate("""async()=>{
          DC_APP.stopFrame();qaStopFrames();window.requestAnimationFrame=()=>0;
          const r=DC_APP.renderer;await r.humanReady;
          if(!(await r.playerOutfitReady))throw Error('Atuendo urbano no disponible');
          r.quality='high';
        }""")
        page.add_script_tag(content=stage())
        report['env'] = dict(browser=browser.version, **page.evaluate('DCCharacterBenchmark.init()'))
        report['version'] = page.locator('meta[name="application-version"]').get_attribute('content')
        print(report['version'], report['env'], flush=True)
        look = page.evaluate("DC.Appearance.presets.find(p=>p.id==='nomada').look")
        for key, depth in CASES.items():
            case = dict(look=look, time=captura.MATRIX['time'], light='neutral',
                        daylight=captura.MATRIX['lights']['neutral'], pose='shot', panel=depth,
                        sample=dict(actor={}, weapon='pistol', scene='game', aim=0),
                        yaw=-1.56, height=1.24, focusZ=.49, lift=.014, distance=.745)
            frame = page.evaluate(FRAME, case)
            png = base64.b64decode(frame.pop('png'))
            if errors or list(struct.unpack('>II', png[16:24])) != report['env']['drawingBuffer']:
                raise RuntimeError((key, errors))
            frame['palette'] = sha256(struct.pack('<784f', *frame['palette'])).hexdigest()
            frame['png'] = sha256(png).hexdigest()
            report['frames'][key] = dict(case=case, **frame)
            (args.out / (key + '.png')).write_bytes(png)
            print(key, frame, flush=True)
    if errors:
        raise RuntimeError(errors)
    (args.out / 'capturas.json').write_text(json.dumps(report, indent=2) + '\n')


if __name__ == '__main__':
    main()
