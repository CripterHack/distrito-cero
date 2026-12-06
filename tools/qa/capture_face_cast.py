"""Capture the two native skin tones and the Mercado resident with matched street cameras."""

import argparse
import base64
from hashlib import sha256
import json
from pathlib import Path

from capture_cast_lighting import LIGHTS, SAMPLE, SCRIPT, SET_LIGHT
from capture_market_pedestrian import SETUP, launch_options, load_page, sync_playwright

SUBJECTS = {"trigo": 1, "ebano": 4, "residente": 1}
PREPARE = """async () => {
  const {r}=marketQA;
  await r.playerOutfitReady;
  if(!r.playerOutfitLoaded)throw Error('Street maps not ready');
  r.quality='high';r.previewSize={width:710,height:620};r.resize();
  return {quality:r.quality,canvas:[r.canvas.width,r.canvas.height]};
}"""
SET_SKIN = """skin => {
  const look=DC.Appearance.default();look.skin=skin;
  marketQA.sim.setIdentity('Retrato',look);
  return DC.Appearance.skin[skin].name;
}"""


def capture(html, out):
    out.mkdir(parents=True, exist_ok=False)
    raw = html.read_bytes()
    report = {"htmlSha256": sha256(raw).hexdigest(), "frames": {}}
    errors = []
    with sync_playwright() as pw, pw.chromium.launch(**launch_options()) as browser:
        page = load_page(browser, raw.decode(), errors)
        env = page.evaluate(SETUP)
        del env['clips']
        env.update(page.evaluate(PREPARE))
        report['environment'] = env
        report['chromium'] = browser.version
        report['version'] = page.locator('meta[name="application-version"]').get_attribute('content')
        report['stage'] = page.evaluate(SCRIPT.read_text())

        def shot(name, who, view):
            record = page.evaluate(SAMPLE, {'view': view, 'who': who})
            png = base64.b64decode(record.pop('png'))
            (out / (name + '.png')).write_bytes(png)
            report['frames'][name] = {**record, 'sha256': sha256(png).hexdigest()}
            print(name, flush=True)

        for mode in LIGHTS:
            page.evaluate(SET_LIGHT, mode)
            for label, skin in SUBJECTS.items():
                expected = 'Trigo' if skin == 1 else 'Ébano'
                if page.evaluate(SET_SKIN, skin) != expected:
                    raise ValueError('Unexpected skin preset: ' + label)
                who = 'resident' if label == 'residente' else 'player'
                shot(f'{mode}-{label}', who, 'front')
                if mode == 'day':
                    shot(f'tres-cuartos-{label}', who, 'threeQuarter')
                    shot(f'detalle-{label}', who, 'eyes')
            if mode == 'day':
                shot('calle', 'group', 'street')
        if errors:
            raise RuntimeError(errors)
    (out / 'captura.json').write_text(json.dumps(report, separators=(',', ':')) + '\n')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--html', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    capture(args.html, args.output)
