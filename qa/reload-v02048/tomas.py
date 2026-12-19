"""Fotogramas WebGL de la recarga de pistola en la escena de SPEC-002."""
import argparse
import base64
import json
import struct
import sys
from hashlib import sha256
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'qa/garment-motion-v02041'))
import captura

MATRIX = captura.MATRIX
PROFILES = {'nomada': 0, 'aurora': 1}
PHASES = (8, 20, 32, 42, 52, 68, 79, 91)
# Centro respecto al actor (m), ángulo horizontal (rad), distancia horizontal y elevación (m).
VIEWS = {
    'frente': ((-.018, 1.115, .14), -.34, 1.28, .044),
    'perfil': ((-.070, 1.083, .135), -1.49, 1.07, .016),
    'alto': ((-.04, 1.159, .347), -1.14, .827, -.042),
    'cuclillas': ((-.064, .875, .13), -1.18, 1.21, .067),
}
SIZE = (732, 624)


def cases(presets):
    for view in [*VIEWS, *[f'fase{phase}' for phase in PHASES if phase != 52]]:
        for profile, outfit in PROFILES.items():
            look = dict(presets[profile], outfit=outfit)
            phase = int(view[4:]) if view.startswith('fase') else 52
            name = 'frente' if view.startswith('fase') else view
            (x, y, z), yaw, distance, lift = VIEWS[name]
            sample = dict(actor={'crouch': int(view == 'cuclillas')}, weapon='pistol', scene='game',
                          aim=1 if view == 'alto' else .2, reload=phase/100)
            yield f'{profile}_{view}', dict(
                look=look, time=MATRIX['time'], light='neutral', daylight=MATRIX['lights']['neutral'],
                pose='reload', sample=sample, yaw=yaw, height=y, focusX=x, focusZ=z,
                lift=lift, distance=distance)


def setup():
    # La misma cámara de SPEC-002 desplazada al plano de la cintura.
    script = captura.stage()
    for old, new in [
        ('center=[actor.x,', 'center=[actor.x+c.focusX,'),
        ('selected:s.equipment.selected,', '''selected:s.equipment.selected,
         aimWeight:s.equipment.aimWeight, reloadId:s.equipment.reloadId,
         progress:1-s.equipment.reloading/D.Equipment.get('pistol').reload,'''),
    ]:
        assert script.count(old) == 1
        script = script.replace(old, new)
    return script


FRAME = """c=>{
  const r=DC_APP.renderer, m=DCCharacterBenchmark.applyCase(c), e=r.equipmentStats;
  const parts=c.look.outfit ? ['hero_pants','hero_jacket'] : ['playerOutfit_jeans','playerOutfit_jacket'];
  if (!r.playerOutfitLoaded || m.actors!==1 || m.characterLOD[0]!==1 ||
      !m.storageUntouched || !m.liveSimulationUntouched || r.appearancePixels[0]!==Math.fround(c.look.build) ||
      !parts.every(p=>r.dynamic[p]?.length===16 && r.dynamic[p][15]===200) ||
      m.selected!=='pistol' || m.reloadId!=='pistol' || e.selected!=='pistol' || e.phase!=='Recargar' ||
      Math.abs(m.progress-c.sample.reload)>1e-9 || m.aimWeight!==c.sample.aim ||
      !r.gl.isTexture(r.handDetailTexture)) throw Error('Escena de recarga inesperada');
  return {png:r.canvas.toDataURL('image/png').split(',')[1],bones:Array.from(r.heroPalette),
    names:DC.SkinRig.bones.map(b=>b[0]),camera:m.camera,rootY:r.motionDebug.rootY,parts,
    appearance:Array.from(r.appearancePixels.subarray(0,8)),skin:r.dynamic.hero_skin.slice(),
    glError:m.glError, lod:m.characterLOD, stage:e.reloadStage, progress:m.progress,
    equipment:m.equipment, pigment:DC.HandDetail.sha256};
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
        page = browser.new_page(viewport={'width': 610, 'height': 520}, device_scale_factor=1, offline=True)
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
        page.add_script_tag(content=setup())
        report['env'] = dict(browser=browser.version, **page.evaluate('DCCharacterBenchmark.init()'))
        report['version'] = page.locator('meta[name="application-version"]').get_attribute('content')
        print(report['version'], report['env'], flush=True)
        presets = page.evaluate('Object.fromEntries(DC.Appearance.presets.map(p=>[p.id,p.look]))')
        for key, case in cases(presets):
            frame = page.evaluate(FRAME, case)
            png = base64.b64decode(frame.pop('png'))
            if errors or struct.unpack('>II', png[16:24]) != SIZE:
                raise RuntimeError((key, errors))
            frame['palette'] = sha256(struct.pack('<784f', *frame['bones'])).hexdigest()
            frame['png'] = sha256(png).hexdigest()
            report['frames'][key] = dict(case=case, **frame)
            (args.out / (key + '.png')).write_bytes(png)
            print(key, frame['stage'], len(png), flush=True)
    if errors:
        raise RuntimeError(errors)
    (args.out / 'capturas.json').write_text(json.dumps(report) + '\n')


if __name__ == '__main__':
    main()
