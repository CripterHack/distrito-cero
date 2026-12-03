"""Render the two saved Mercado looks with registered crown, whorl and street cameras."""
import argparse
import base64
from hashlib import sha256
import json
from pathlib import Path

from capture_cast_lighting import SAMPLE, SCRIPT, SET_LIGHT
from capture_face_cast import PREPARE
from capture_market_pedestrian import ROOT, SETUP, launch_options, load_page, sync_playwright

SAVES = ROOT / 'specs/008-jugador-personalizable/partidas'
PROFILES = ('nomada-urbano', 'aurora-entallado')
SET_LOOK = """identity => {
  const {sim}=marketQA;
  sim.setIdentity(identity.name, identity.look);
  if(JSON.stringify(sim.appearance)!==JSON.stringify(identity.look))throw Error('Imported appearance mismatch');
}"""


def capture(html, output):
    output.mkdir(parents=True, exist_ok=False)
    raw = html.read_bytes()
    report = {'htmlSha256': sha256(raw).hexdigest(), 'frames': {}}
    errors = []
    with sync_playwright() as pw, pw.chromium.launch(**launch_options()) as browser:
        page = load_page(browser, raw.decode(), errors)
        setup = page.evaluate(SETUP)
        setup.pop('clips')
        report['environment'] = {**setup, **page.evaluate(PREPARE)}
        report['chromium'] = browser.version
        report['version'] = page.locator('meta[name="application-version"]').get_attribute('content')
        report['stage'] = page.evaluate(SCRIPT.read_text())

        def shot(label, view, who='player', omit=None):
            args = {'view': view, 'who': who, 'omit': omit}
            frame = page.evaluate(SAMPLE, args)
            png = base64.b64decode(frame.pop('png'))
            report['frames'][label] = {**frame, 'sha256': sha256(png).hexdigest()}
            (output / (label + '.png')).write_bytes(png)
            print(label, flush=True)

        for profile in PROFILES:
            identity = json.loads((SAVES / (profile + '.json')).read_bytes())['data']['identity']
            page.evaluate(SET_LOOK, identity)
            for light, view in [('day','crown'),('day','whorl'),('raking','crown'),('day','street')]:
                page.evaluate(SET_LIGHT, light)
                who = 'group' if view == 'street' else 'player'
                key = f'{profile}-{light}-{view}'
                shot(key, view, who)
                shot(key+'-control', view, who, 'playerHair')
        shot('residente', 'crown', 'resident')
        if errors:
            raise RuntimeError(errors)
    (output / 'report.json').write_text(json.dumps(report, separators=(',', ':'))+'\n')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--html', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    capture(args.html, args.output)
