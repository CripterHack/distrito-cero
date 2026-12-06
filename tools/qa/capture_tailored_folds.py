"""Draw Aurora and the Mercado resident through the native game and the registered street cameras."""
import argparse
import base64
from hashlib import sha256
import json
from pathlib import Path

from capture_cast_lighting import SAMPLE, SCRIPT, SET_LIGHT
from capture_face_cast import PREPARE
from capture_market_pedestrian import ROOT, SETUP, launch_options, load_page, sync_playwright
from capture_street_hair import SET_LOOK

SAVE = ROOT / 'specs/008-jugador-personalizable/partidas/aurora-entallado.json'
CROUCH = """ticks => {
  const {r,sim}=marketQA;
  for (let i=0;i<ticks;i++) {
    sim.step(1/60,{crouch:true});
    r.updateDynamic(sim);
  }
  return sim.player.crouch;
}"""


def capture(html, dest):
    raw = html.read_bytes()
    dest.mkdir(parents=True, exist_ok=False)
    errors = []
    report = {'htmlSha256': sha256(raw).hexdigest(), 'saveSha256': sha256(SAVE.read_bytes()).hexdigest(), 'frames': {}}
    with sync_playwright() as pw, pw.chromium.launch(**launch_options()) as browser:
        page = load_page(browser, raw.decode(), errors)
        info = page.evaluate(SETUP)
        info.pop('clips')
        report.update(environment={**info, **page.evaluate(PREPARE)}, chromium=browser.version)
        report['version'] = page.locator('meta[name="application-version"]').get_attribute('content')
        report['stage'] = page.evaluate(SCRIPT.read_text())
        page.evaluate(SET_LOOK, json.loads(SAVE.read_bytes())['data']['identity'])
        page.evaluate(SET_LIGHT, 'day')

        def take(name, view, who='player', control=True):
            frames = {}
            for omit in (None, 'tailored') if control else (None,):
                frame = page.evaluate(SAMPLE, {'view': view, 'who': who, 'omit': omit})
                png = base64.b64decode(frame.pop('png'))
                assert {'hero_jacket', 'hero_pants'} <= set(frame['geometry']['player'])
                pose = page.evaluate('() => Array.from(marketQA.r.heroPalette)')
                frame['poseSha256'] = sha256(json.dumps(pose).encode()).hexdigest()
                frame['crouch'] = page.evaluate('() => marketQA.sim.player.crouch')
                frame['sha256'] = sha256(png).hexdigest()
                frames['control' if omit else 'color'] = frame
                (dest / (name + ('-control' if omit else '') + '.png')).write_bytes(png)
            report['frames'][name] = frames
            print(name, flush=True)

        take('calle', 'street', 'group', False)
        take('residente', 'lapel', 'resident', False)
        take('frente', 'lapel')
        take('manga', 'sleeve')
        take('rodilla', 'knee')
        for ticks in [3, 6, 12, 24]:
            previous = page.evaluate('() => marketQA.sim.player.crouch')
            current = page.evaluate(CROUCH, ticks)
            assert current > previous
            take(f'flexion-{ticks}', 'knee')
        take('manga-flexion', 'sleeve')
        page.evaluate(SET_LIGHT, 'raking')
        take('manga-rasante', 'sleeve')
        take('rodilla-rasante', 'knee')
        if errors:
            raise RuntimeError(errors)
    (dest / 'capture.json').write_text(json.dumps(report, separators=(',', ':')) + '\n')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--html', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    capture(args.html, args.output)
