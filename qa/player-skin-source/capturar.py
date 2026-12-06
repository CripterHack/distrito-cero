"""Photograph three native skin tones under matched daytime and grazing street light."""
import argparse
import base64
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT/'tools/qa'))
from capture_cast_lighting import SAMPLE, SCRIPT, SET_LIGHT
from capture_market_pedestrian import SETUP, launch_options, load_page, sync_playwright


def capture(html, out):
    data = html.read_bytes()
    out.mkdir(parents=True, exist_ok=False)
    errors = []
    manifest = {'htmlSha256': hashlib.sha256(data).hexdigest(), 'frames': {}}
    with sync_playwright() as pw, pw.chromium.launch(**launch_options()) as browser:
        page = load_page(browser, data.decode(), errors)
        page.evaluate(SETUP)
        page.evaluate('''async () => {
          const {r} = marketQA; await r.playerOutfitReady;
          if (!r.playerOutfitLoaded) throw Error('Street maps not ready');
          r.quality='high'; r.previewSize={width:710,height:620}; r.resize();
        }''')
        page.evaluate(SCRIPT.read_text())
        manifest['chromium'] = browser.version
        for light in ('day', 'raking'):
            page.evaluate(SET_LIGHT, light)
            for name, skin in [('trigo', 1), ('ebano', 4), ('marfil', 5)]:
                page.evaluate('''skin => {
                  const look=DC.Appearance.default(); look.skin=skin;
                  marketQA.sim.setIdentity('Retrato', look);
                }''', skin)
                frame = page.evaluate(SAMPLE, {'view': 'front', 'who': 'player'})
                png = base64.b64decode(frame.pop('png'))
                key = light+'-'+name
                (out/(key+'.png')).write_bytes(png)
                manifest['frames'][key] = {**frame, 'sha256': hashlib.sha256(png).hexdigest()}
        if errors:
            raise ValueError(errors)
    (out/'captura.json').write_text(json.dumps(manifest, indent=2)+'\n')


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--html', type=Path, required=True)
    p.add_argument('--output', type=Path, required=True)
    args = p.parse_args()
    capture(args.html, args.output)
