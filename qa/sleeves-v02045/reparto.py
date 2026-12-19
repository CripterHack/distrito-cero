"""Nómada y el residente del Mercado dibujados en la misma pasada de luz de calle."""
import argparse
import base64
from hashlib import sha256
import json
from pathlib import Path
import struct
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools/qa'))
from capture_cast_lighting import SAMPLE, SCRIPT, SET_LIGHT
from capture_market_pedestrian import SETUP, launch_options, load_page, sync_playwright

PREPARE = """async () => {
  const {r}=marketQA;
  if(!(await r.playerOutfitReady)||!r.playerOutfitLoaded)throw Error('Faltan prendas');
  r.quality='high';
  r.previewSize={width:900,height:520};
  r.resize();
  return {quality:r.quality,canvas:[r.canvas.width,r.canvas.height]};
}"""
IDENTITY = """turned=>{
  const {sim,r}=marketQA;
  const preset=DC.Appearance.presets.find(p=>p.id==='nomada');
  const look={...preset.look,build:1,face:0,neck:0,neckLength:0,hairVolume:0};
  sim.setIdentity('Nómada',look);
  if(look.outfit!==0||sim.appearance.build!==1)throw Error('Corte incorrecto');
  Object.assign(sim.player,turned?{lookYaw:-.8,lookPitch:.14,lookRoll:-.03}:
                                  {lookYaw:0,lookPitch:0,lookRoll:0});
  r.motionTracker.clear();
}"""


def capture(html, out):
    out.mkdir(parents=True, exist_ok=False)
    raw = html.read_bytes()
    report = dict(htmlSha256=sha256(raw).hexdigest(), frames={})
    errors = []
    with sync_playwright() as pw, pw.chromium.launch(**launch_options()) as browser:
        page = load_page(browser, raw.decode(), errors)
        env = page.evaluate(SETUP)
        del env['clips']
        env.update(page.evaluate(PREPARE))
        report['environment'] = env
        report['chromium'] = browser.version
        report['version'] = page.locator('meta[name="application-version"]').get_attribute('content')
        # Se conserva el suelo, la posición de los actores y la cámara libre de obstáculos.
        stage = SCRIPT.read_text()
        marker = 'const street = [3.36, 0.99, 0.16, 0.7]'
        assert stage.count(marker) == 1
        report['stage'] = page.evaluate(stage.replace(marker, 'const street = [1.99, 1.346, .08, .595]'))
        page.evaluate(SET_LIGHT, 'day')
        for name in ('frente', 'giro'):
            page.evaluate(IDENTITY, name == 'giro')
            frame = page.evaluate(SAMPLE, dict(view='street', who='group'))
            png = base64.b64decode(frame.pop('png'))
            assert list(struct.unpack('>II', png[16:24])) == env['canvas'] == [1080, 624]
            assert frame['visits'] == {'player': 1, 'resident': 1}
            (out / (name + '.png')).write_bytes(png)
            report['frames'][name] = dict(png=sha256(png).hexdigest(), **frame)
            print(name, flush=True)
        if errors:
            raise RuntimeError(errors)
    (out / 'reparto.json').write_text(json.dumps(report, indent=2)+'\n')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('html', type=Path)
    parser.add_argument('out', type=Path)
    args = parser.parse_args()
    if not args.out.resolve().is_relative_to(ROOT / 'artifacts'):
        parser.error('Utiliza una subcarpeta de artifacts.')
    capture(args.html, args.out)
