"""Capturas de los prismáticos en SPEC-002 y del descenso con el controlador de equipo."""
import argparse
import base64
from hashlib import sha256
import json
from pathlib import Path
import struct
import sys

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'qa/optics-v02049'))
import tomas

TICKS = (0, 1, 2, 3, 4, 5, 7, 9, 12, 16, 22, 30)
# Centro relativo, giro alrededor del actor, distancia y elevación de cámara.
CLOSE = ((-.025, 1.553, .224), -.82, .705, .178)
PROFILE = ((-.066, 1.264, .221), -1.52, .924, .06)
MEDIUM = ((-.02, 1.421, .14), -.69, 1.235, .161)


def cases(presets):
    def pose(name, view, aim, crouch=0, pitch=0, tick=None):
        (x, y, z), yaw, distance, lift = view
        sample = dict(actor={'crouch': crouch}, weapon='binoculars', scene='game',
                      aim=aim, pitch=pitch, tick=tick)
        return dict(look=dict(presets[name], outfit=tomas.PROFILES[name]),
                    time=tomas.MATRIX['time'], light='neutral', daylight=tomas.MATRIX['lights']['neutral'],
                    pose='optics', sample=sample, yaw=yaw, height=y, focusX=x, focusZ=z,
                    lift=lift, distance=distance)

    for name in tomas.PROFILES:
        yield name+'_agarre', pose(name, CLOSE, .904)
        yield name+'_perfil', pose(name, PROFILE, .75, 1, -.75)
    for tick in TICKS:
        yield f'paso{tick}', pose('nomada', MEDIUM, 1, tick=tick)


def stage():
    script = tomas.stage()
    draw = 'r.render(s);r.gl.finish();'
    # Recuperar el marco que drawEquipment recibió en esta pose, antes de sumar el desnivel.
    code = """
    for(let i=0;i<spec.tick;i++){
     s.time+=1/60;
     s.equipmentStep(1/60,{aim:false});
    }
    const original=r.drawEquipment;
    let prop;
    r.drawEquipment=function(sim,m,e){
     prop={origin:m.point(0,0,0),axes:[[1,0,0],[0,1,0],[0,0,1]].map(v=>m.direction(v))};
     return original.call(this,sim,m,e);
    };
    try{r.render(s);r.gl.finish();}finally{r.drawEquipment=original;}
    """
    assert script.count(draw) == script.count('return {glError,') == 1
    return script.replace(draw, code).replace('return {glError,', 'return {prop,time:s.time,glError,')


def frame():
    js = tomas.FRAME
    assert js.count('m.aim!==c.sample.aim') == js.count('glError:m.glError') == 1
    js = js.replace('m.aim!==c.sample.aim',
                    'Math.abs(m.aim-c.sample.aim*Math.exp(-.1*c.sample.tick))>1e-10')
    return js.replace('glError:m.glError', 'prop:m.prop,time:m.time,aim:m.aim,glError:m.glError')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('html', type=Path)
    parser.add_argument('out', type=Path)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=False)
    raw = args.html.read_bytes()
    report = dict(html=sha256(raw).hexdigest(), frames={})
    errors = []
    with sync_playwright() as pw, pw.chromium.launch(**tomas.captura.launch_options()) as browser:
        page = browser.new_page(viewport={'width': 550, 'height': 460}, device_scale_factor=1, offline=True)
        page.on('pageerror', lambda e: errors.append(str(e)))
        page.on('console', lambda m: errors.append(m.text) if m.type == 'error' else None)
        page.on('request', lambda r: errors.append(r.url) if r.url.startswith(('http:', 'https:')) else None)
        page.set_content(raw.decode().replace('<script>', '<script>' + tomas.captura.FIX, 1), timeout=360000)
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
            row = page.evaluate(frame(), case)
            png = base64.b64decode(row.pop('png'))
            if errors or struct.unpack('>II', png[16:24]) != tomas.SIZE or not row.get('prop'):
                raise RuntimeError((key, errors))
            row['palette'] = sha256(struct.pack('<784f', *row['bones'])).hexdigest()
            row['png'] = sha256(png).hexdigest()
            report['frames'][key] = dict(case=case, **row)
            (args.out / (key + '.png')).write_bytes(png)
            print(key, row['aim'], len(png), flush=True)
    if errors:
        raise RuntimeError(errors)
    (args.out / 'capturas.json').write_text(json.dumps(report) + '\n')


if __name__ == '__main__':
    main()
