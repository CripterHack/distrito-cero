"""Planos de cintura en el estudio WebGL del juego, con la escena de SPEC-002."""
import argparse
import base64
import hashlib
import json
import struct
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tests'))
from character_benchmark import FIX
from qa_support import launch_options

MATRIX = json.loads((ROOT / 'tests/benchmarks/characters.json').read_text())
PROFILES = {'nomada': 0, 'aurora': 1}
SEQUENCE = [f'silla{i}' for i in range(6)]
POSES = ['run', 'walk', 'crouch', 'silla5']
# Giro horizontal, altura del objetivo, avance, distancia y elevación del ojo en metros.
CAMERAS = {
    'silla': (.18, .85, .13, 1.13, .55),
    'run': (-.2, .76, .08, 1.2, .07),
    'walk': (.53, .8, .07, 1.18, .15),
    'crouch': (-.3, .62, .10, 1.13, .15),
    'dorso': (3.4, .89, -.07, 1.02, .05),
}


def cases(presets):
    for profile, outfit in PROFILES.items():
        for build in [1, -1]:
            look = dict(presets[profile], outfit=outfit, build=build)
            for pose in POSES + (['dorso', *SEQUENCE[:-1]] if build == 1 else []):
                view = 'silla' if pose in SEQUENCE else pose
                yaw, height, focusZ, distance, lift = CAMERAS[view]
                if pose in POSES[:-1]:
                    actor = MATRIX['poses'][pose]['actor']
                else:
                    blend = 1 if pose == 'dorso' else SEQUENCE.index(pose) / (len(SEQUENCE) - 1)
                    actor = dict(seated=blend > 0, seatBlend=blend)
                yield f'{profile}_{build}_{pose}', dict(
                    look=look, time=MATRIX['time'], light='neutral', daylight=MATRIX['lights']['neutral'],
                    pose=pose, sample=dict(actor=actor, scene='studio'), yaw=yaw, height=height,
                    focusZ=focusZ, lift=lift, distance=distance)


def stage():
    script = (ROOT / 'tools/qa/character_stage.js').read_text()
    for old, new in [
        ("c.pose==='crouch'?.74:.93,actor.z", 'c.height,actor.z+c.focusZ'),
        ("c.pose==='seated'||c.pose==='entry'?4.2:3.3", 'c.distance'),
        ('center[1]+.10', 'center[1]+c.lift'),
    ]:
        if script.count(old) != 1:
            raise ValueError(f'Cámara de SPEC-002 incompatible con {old}')
        script = script.replace(old, new)
    return script


FRAME = """c=>{
  const r=DC_APP.renderer, m=DCCharacterBenchmark.applyCase(c);
  const parts=c.look.outfit ? ['hero_pants','hero_jacket'] : ['playerOutfit_jeans','playerOutfit_jacket'];
  if (!r.playerOutfitLoaded || m.actors!==1 || m.characterLOD[0]!==1 ||
      !m.storageUntouched || !m.liveSimulationUntouched || r.appearancePixels[0]!==c.look.build ||
      !parts.every(p=>r.dynamic[p]?.length===16 && r.dynamic[p][15]===200))
    throw Error(JSON.stringify([m.actors,m.characterLOD,parts.map(p=>[p,r.dynamic[p]]),r.appearancePixels[0]]));
  return {png:r.canvas.toDataURL('image/png').split(',')[1],bones:Array.from(r.heroPalette),
          camera:m.camera,rootY:r.motionDebug.rootY,parts};
}"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('html', type=Path)
    parser.add_argument('out', type=Path)
    args = parser.parse_args()
    out = args.out.resolve()
    if not out.is_relative_to(ROOT / 'artifacts') or out == ROOT / 'artifacts':
        parser.error('Utiliza una subcarpeta de artifacts.')
    out.mkdir(parents=True, exist_ok=False)
    raw = args.html.read_bytes()
    report = dict(html=hashlib.sha256(raw).hexdigest(), frames={})
    errors = []
    with sync_playwright() as pw, pw.chromium.launch(**launch_options()) as browser:
        page = browser.new_page(viewport={'width': 610, 'height': 520}, device_scale_factor=1)
        page.on('pageerror', lambda e: errors.append(str(e)))
        page.on('console', lambda m: errors.append(m.text) if m.type == 'error' else None)
        page.on('request', lambda r: errors.append(r.url) if r.url.startswith(('http:', 'https:')) else None)
        page.set_content(raw.decode().replace('<script>', '<script>' + FIX, 1), timeout=180000)
        page.wait_for_function('!!window.DC_APP', timeout=180000, polling=50)
        page.evaluate("""async()=>{
          DC_APP.stopFrame();qaStopFrames();window.requestAnimationFrame=()=>0;
          const r=DC_APP.renderer;
          await r.humanReady;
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
            if errors or list(struct.unpack('>II', png[16:24])) != report['env']['drawingBuffer']:
                raise RuntimeError((key, errors))
            frame['palette'] = hashlib.sha256(struct.pack('<784f', *frame.pop('bones'))).hexdigest()
            frame['png'] = hashlib.sha256(png).hexdigest()
            report['frames'][key] = dict(case=case, **frame)
            (out / (key + '.png')).write_bytes(png)
            print(key, len(png), flush=True)
    if errors:
        raise RuntimeError(errors)
    (out / 'capturas.json').write_text(json.dumps(report, indent=2) + '\n')


if __name__ == '__main__':
    main()
