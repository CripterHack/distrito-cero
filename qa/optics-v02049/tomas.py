"""Prismáticos en la escena de SPEC-002, con el jugador de primer plano."""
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

MATRIX = captura.MATRIX
PROFILES = {'nomada': 0, 'aurora': 1}
AIMS = (1, .904, .75, .5, .25, 0)
# Centro relativo, orientación horizontal, distancia y desnivel de cámara.
FRONT = ((-.026, 1.458, .139), -.69, 1.13, .028)
VIEWS = {
    'perfil': ((-.081, 1.52, .151), -1.58, .924, .018),
    'cuclillas': ((-.052, 1.24, .207), -1.33, 1.09, .015),
    'abajo': ((-.052, 1.24, .207), -1.33, 1.09, .015),
    'bajo': ((-.044, 1.071, .217), -.876, 1.145, .172),
}
SIZE = (660, 552)


def cases(presets):
    def pose(profile, view, aim, crouch=0, pitch=0):
        (x, y, z), yaw, distance, lift = view
        sample = dict(actor={'crouch': crouch}, weapon='binoculars', scene='game', aim=aim, pitch=pitch)
        return dict(look=dict(presets[profile], outfit=PROFILES[profile]),
                    time=MATRIX['time'], light='neutral', daylight=MATRIX['lights']['neutral'],
                    pose='optics', sample=sample, yaw=yaw, height=y, focusX=x, focusZ=z,
                    lift=lift, distance=distance)

    for profile in PROFILES:
        yield profile+'_perfil', pose(profile, VIEWS['perfil'], .904)
        yield profile+'_abajo', pose(profile, VIEWS['abajo'], .75, 1, -.75)
        yield profile+'_cuclillas', pose(profile, VIEWS['cuclillas'], .75, 1)
        yield profile+'_bajo', pose(profile, VIEWS['bajo'], 0, 1)
    for i, aim in enumerate(AIMS):
        yield 'paso'+str(i), pose('nomada', FRONT, aim)


def stage():
    script = captura.stage()
    for old, new in [
        ('center=[actor.x,', 'center=[actor.x+c.focusX,'),
        ('e.aiming=e.aimWeight>.5;e.pitch=0;', 'e.aiming=false;e.pitch=spec.pitch;'),
        ('selected:s.equipment.selected,', '''selected:s.equipment.selected,
         aim:s.equipment.aimWeight, pitch:s.equipment.pitch, ready:s.equipment.handling.ready,
         aiming:s.equipment.aiming,'''),
    ]:
        assert script.count(old) == 1, old
        script = script.replace(old, new)
    return script


FRAME = """c=>{
  const r=DC_APP.renderer, m=DCCharacterBenchmark.applyCase(c), e=r.equipmentStats;
  const parts=c.look.outfit ? ['hero_pants','hero_jacket'] : ['playerOutfit_jeans','playerOutfit_jacket'];
  if (!r.playerOutfitLoaded || m.actors!==1 || m.characterLOD[0]!==1 ||
      !m.storageUntouched || !m.liveSimulationUntouched || r.appearancePixels[0]!==Math.fround(c.look.build) ||
      !parts.every(p=>r.dynamic[p]?.length===16 && r.dynamic[p][15]===200) ||
      m.selected!=='binoculars' || m.aiming || m.aim!==c.sample.aim || m.pitch!==c.sample.pitch ||
      m.ready!==1 || e.selected!==m.selected || e.phase!==(m.aim>.5?'Observar':'Transportar') ||
      !r.gl.isTexture(r.handDetailTexture)) throw Error('Escena de prismáticos inesperada');
  return {png:r.canvas.toDataURL('image/png').split(',')[1], bones:Array.from(r.heroPalette),
    rig:DC.SkinRig.bones.map(([name,_,pos])=>[name,pos]), camera:m.camera, rootY:r.motionDebug.rootY,
    parts, appearance:Array.from(r.appearancePixels.subarray(0,8)), skin:r.dynamic.hero_skin.slice(),
    glError:m.glError, lod:m.characterLOD, equipment:m.equipment, pigment:DC.HandDetail.sha256};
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
        page = browser.new_page(viewport={'width': 550, 'height': 460}, device_scale_factor=1, offline=True)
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
            print(key, frame['equipment']['phase'], len(png), flush=True)
    if errors:
        raise RuntimeError(errors)
    (args.out / 'capturas.json').write_text(json.dumps(report) + '\n')


if __name__ == '__main__':
    main()
