"""Compare the two resident meshes in portraits and across both native LOD thresholds."""
import argparse
import base64
from hashlib import sha256
import json
import math
from pathlib import Path
import struct
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools/qa'))
from capture_resident_gaze import PHOTO, PREPARE, SCRIPT, SETUP, launch_options, load_page, sync_playwright
from capture_cast_lighting import SET_LIGHT

PORTRAITS = {
    'frente': (0, 'day', 1.721),
    'oblicua': (-50, 'raking', 1.721),
    'perfil': (80, 'day', 1.721),
    'nuca': (180, 'day', 1.63),
}
OUTBOUND = (12.6, 12.9, 14.4, 16, 17.6, 19.1, 19.4)
SWEEP = OUTBOUND + OUTBOUND[-2::-1]


def capture(html, out):
    raw = html.read_bytes()
    out.mkdir(parents=True, exist_ok=False)
    frames, errors = {}, []
    with sync_playwright() as pw, pw.chromium.launch(**launch_options()) as browser:
        page = load_page(browser, raw.decode(), errors)
        env = page.evaluate(SETUP)
        del env['clips']
        env.update(page.evaluate(PREPARE))
        stage = page.evaluate(SCRIPT.read_text())
        report = dict(htmlSha256=sha256(raw).hexdigest(), environment=env, browser=browser.version,
                      version=page.locator('meta[name="application-version"]').get_attribute('content'),
                      stage=stage, frames=frames, errors=errors)

        def shoot(name, **params):
            frame = page.evaluate(PHOTO, dict(angle=0, reset=False, **params))
            png = base64.b64decode(frame.pop('png'))
            pose = frame.pop('pose')
            frame['poseSha256'] = sha256(struct.pack(f'<{len(pose)}f', *pose)).hexdigest()
            frame['pngSha256'] = sha256(png).hexdigest()
            if 'streetRange' in params:
                x, y, z = frame['instance'][:3]
                distance = math.dist((x, y + .9, z), frame['eye'])
                assert math.isclose(distance, params['streetRange']) and frame['fov'] is None
                frame['distance'] = round(distance, 3)
            frames[name] = frame
            (out / (name + '.png')).write_bytes(png)
            print(name, frame['calls'], flush=True)

        for label, (azimuth, light, height) in PORTRAITS.items():
            page.evaluate(SET_LIGHT, light)
            for lod in (0, 1):
                shoot(f'{label}-{lod}', view=f'detail{lod}', azimuth=math.radians(azimuth), portraitHeight=height)
        # The same cameras on the way back see the opposite mesh inside the
        # hysteresis interval. Leave the simulation still to isolate geometry.
        page.evaluate(SET_LIGHT, 'day')
        for i, distance in enumerate(SWEEP):
            lod = int(len(OUTBOUND) - 1 <= i < len(SWEEP) - 1)
            shoot(f'calle-{i:02}', view='street', streetRange=distance, expectedLOD=lod)
        if errors:
            raise RuntimeError(errors)
    (out / 'capturas.json').write_text(json.dumps(report, indent=2) + '\n')


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('html', type=Path)
    cli.add_argument('out', type=Path)
    args = cli.parse_args()
    capture(args.html, args.out)
