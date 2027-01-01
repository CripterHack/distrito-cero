"""Barrido en la calle del Mercado con lectura de profundidad y sombreado de contacto."""
import argparse
from base64 import b64decode
from hashlib import sha256
import json
from pathlib import Path
import sys

import numpy as np
from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(ROOT / p) for p in ('tools/qa', 'qa/mercado-v02054', 'qa/sleeves-v02045')]
from capture_cast_lighting import SAMPLE, SCRIPT
from capture_market_pedestrian import SETUP, launch_options
from reparto import IDENTITY, PREPARE
from vistas import start


def collect(browser, out):
    page, env, errors = start(browser, ROOT / 'index.html')
    page.set_default_timeout(600000)
    scene = page.evaluate(SETUP)
    del scene['clips']
    scene.update(page.evaluate(PREPARE))
    assert scene['canvas'] == [1080, 624] and scene['quality'] == 'high'
    stage = page.evaluate(SCRIPT.read_text())
    del stage['look']  # El ajuste de Nómada es posterior al montaje.
    page.evaluate(IDENTITY, False)
    page.evaluate("window.sampleOrbit=(" + SAMPLE + "); window.castLight={}; void 0")
    page.evaluate((HERE / 'orbita.js').read_text())
    print(scene, flush=True)
    result = dict(version=env['version'], html=env['html'], chromium=env['browser'],
                  environment=scene, stage=stage, frames=[])
    steps = 16
    for index in range(2*steps+1):
        angle = .61 * min(index, 2*steps-index) / steps
        row = page.evaluate('args => orbit(args)', dict(angle=angle, index=index))
        assert not errors, errors
        row.update(index=index, angle=angle)
        row['pose'] = sha256(np.array(row['pose'], dtype='<f4').tobytes()).hexdigest()
        for key in ('png', 'off', 'depth', 'shadow'):
            raw = b64decode(row.pop(key), validate=True)
            row[key] = sha256(raw).hexdigest()
            if key in ('png', 'off'):
                (out / f'{index:02}-{key}.png').write_bytes(raw)
            else:
                dim = (624, 1080, 4) if key == 'depth' else (1024, 1024, 4)
                data = np.frombuffer(raw, dtype=np.uint8).reshape(dim)[::-1]
                if key == 'depth' or row['shadowUpdates']:
                    np.savez_compressed(out / f'{index:02}-{key}.npz', rgba=data)
                if key == 'depth':
                    row['facePixels'] = int(np.count_nonzero(data[:,:,3] == 0))
        result['frames'].append(row)
        (out / 'frames.json').write_text(json.dumps(result, allow_nan=False)+'\n')
        print(index, round(angle, 4), row['facePixels'], row['shadowUpdates'],
              *(row[k][:10] for k in ('png', 'off', 'depth', 'shadow', 'pose')), flush=True)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Ejecutar con aserciones activas')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('out', type=Path)
    target = parser.parse_args().out.resolve()
    target.mkdir(parents=True, exist_ok=False)
    with sync_playwright() as pw, pw.chromium.launch(**launch_options()) as chromium:
        collect(chromium, target)
