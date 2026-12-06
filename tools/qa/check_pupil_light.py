"""Capture native player pupils at three Mercado ambient-light levels."""
import argparse
import base64
import json
from hashlib import sha256
from io import BytesIO
from pathlib import Path

import numpy as np
from PIL import Image
from playwright.sync_api import sync_playwright

from capture_eye_contact import MATERIAL_IDS, PORTRAIT, SETUP, launch_options, load_page

# Pupil and limbus share one dark mesh. Identify its outer band separately in
# the diagnostic pass. The native iris radius is 5.25 mm, beyond this cutoff.
MARK = MATERIAL_IDS.replace('if(vMaterial==41)', '''if(vMaterial==34 && dot(vColor.rgb,vec3(1.))<=.12 &&
  length(vec2(abs(vSurface.x)-.03365,vSurface.y-1.66845))>.0038) frag.rgb=vec3(1.,1.,0.);
  if(vMaterial==41)''')
LIGHTS = {'sol': .90, 'medio': .50, 'noche': .06}
PROFILES = {'ebano-gris': (4, 2), 'trigo-cafe': (1, 1), 'marfil-verde': (5, 3)}
# Widen the oblique lens to keep both sockets fully inside the image.
POSES = {'frente': (0, 1000, .22), 'tres-cuartos': (35, 1000, .44), 'cerrado': (0, 85, .22)}


def measure(png):
    rgb = np.asarray(Image.open(BytesIO(png)).convert('RGB'))
    r, g, b = rgb.transpose(2, 0, 1)
    masks = {'pupila': (b > 160) & (r < 40) & (g < 40),
             'iris': (g > 160) & (r < 40) & (b < 40),
             'limbo': (r > 160) & (g > 160) & (b < 40),
             'esclerotica': (r > 160) & (g < 40) & (b < 40)}
    surface = np.logical_or.reduce(list(masks.values()))
    columns = np.flatnonzero(surface.any(axis=0))
    center = rgb.shape[1] // 2
    if len(columns):
        # The wide skin interval between the two eyes is excluded from both masks.
        gaps = np.diff(columns)
        gap = int(np.argmax(gaps))
        if columns.min() == 0 or columns.max() == rgb.shape[1]-1 or gaps[gap] < 5:
            raise ValueError('An eye is clipped or both projected eyes overlap')
        center = int(columns[gap] + gaps[gap]//2)
    return {name: [int(mask[:, :center].sum()), int(mask[:, center:].sum())]
            for name, mask in masks.items()}


def verify(report, baseline):
    for pose in ('frente', 'tres-cuartos'):
        rows = [report['pixeles'][f'ebano-gris-{level}-{pose}'] for level in LIGHTS]
        for i in (0, 1):
            pupil = [r['pupila'][i] for r in rows]
            assert min(pupil) > 0, (pose, pupil)
            if baseline:
                assert max(pupil)-min(pupil) <= 1, pupil
            else:
                assert pupil[0] < pupil[1] < pupil[2] and pupil[2] > 2.2*pupil[0], pupil
            total = [r['iris'][i] + r['pupila'][i] for r in rows]
            assert max(total)-min(total) <= 3, total
            assert len({r['esclerotica'][i] for r in rows}) == 1
            assert len({r['limbo'][i] for r in rows}) == 1
    for level in LIGHTS:
        closed = report['pixeles'][f'ebano-gris-{level}-cerrado']
        assert sum(sum(v) for v in closed.values()) == 0, closed


def capture(html, out, baseline):
    out.mkdir(parents=True, exist_ok=True)
    data = html.read_bytes()
    errors = []
    report = {'htmlSha256': sha256(data).hexdigest(), 'luz': LIGHTS,
              'perfiles': PROFILES, 'poses': POSES, 'pixeles': {}, 'pngSha256': {}}
    with sync_playwright() as pw, pw.chromium.launch(**launch_options()) as browser:
        for mask in (True, False):
            page = load_page(browser, data.decode(), errors, fault=MARK if mask else '')
            page.evaluate(SETUP)
            page.evaluate(Path(__file__).with_name('player_comparison_stage.js').read_text())
            report['camara'] = page.evaluate(PORTRAIT)
            profiles = {'ebano-gris': PROFILES['ebano-gris']} if mask else PROFILES
            poses = POSES if mask else {'frente': POSES['frente']}
            for profile, (skin, eye) in profiles.items():
                for light, value in LIGHTS.items():
                    for pose, (angle, time, fov) in poses.items():
                        key = f'{profile}-{light}-{pose}'
                        options = dict(skin=skin, eyes=eye, angle=angle, light=value,
                                       time=time, ids=mask, fov=fov)
                        png = base64.b64decode(page.evaluate('a=>eyeContact(a)', options))
                        file = ('id-' if mask else '') + key + '.png'
                        (out/file).write_bytes(png)
                        report['pngSha256'][file] = sha256(png).hexdigest()
                        if mask:
                            report['pixeles'][key] = measure(png)
            page.close()
    if errors:
        raise ValueError(errors)
    # The shared portrait fixture reports its original defaults. The actual
    # angle, lens and ambient levels for this capture are stored above.
    for key in ('fov', 'angleDegrees', 'daylight'):
        report['camara'].pop(key)
    (out/'mediciones.json').write_text(json.dumps(report, indent=2)+'\n')
    verify(report, baseline)
    print(report['htmlSha256'], {k: v['pupila'] for k, v in report['pixeles'].items() if k.endswith('frente')})


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--html', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--baseline', action='store_true', help='Expect the unchanging v0.20.33 pupil')
    args = parser.parse_args()
    capture(args.html, args.output, args.baseline)
