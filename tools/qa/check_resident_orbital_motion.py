"""Compare the native orbital material on a walking Mercado resident at both distances."""
import argparse
from hashlib import sha256
import json
from pathlib import Path

import numpy as np

from capture_market_pedestrian import SETUP, WALK, draw, launch_options, load_page, sync_playwright


HEAD_BOUNDS = """() => {
 const {r,ped}=marketQA,points=[];
 for(const x of [-.15,.15])for(const y of [1.46,1.91])for(const z of [-.22,.22]){
  const [px,py]=r.project(ped.x+x,ped.groundY+y,ped.z+z);
  points.push([(px+1)*r.canvas.width/2,(1-py)*r.canvas.height/2]);
 }
 const xs=points.map(p=>p[0]),ys=points.map(p=>p[1]);
 return [Math.max(0, Math.floor(Math.min(...xs))-2),Math.max(0, Math.floor(Math.min(...ys))-2),
         Math.min(r.canvas.width,Math.ceil(Math.max(...xs))+2),Math.min(r.canvas.height,Math.ceil(Math.max(...ys))+2)];
}"""

MATERIAL = """async () => {
 const {r}=marketQA,g=r.gl;
 if(!await r.playerOutfitReady || !r.marketPedLoaded)throw Error('Missing resident materials');
 const previous=g.getParameter(g.ACTIVE_TEXTURE);
 g.activeTexture(g.TEXTURE0+11);
 const bound=g.getParameter(g.TEXTURE_BINDING_2D);
 g.bindTexture(g.TEXTURE_2D,r.marketPedTexture);
 const mip=g.getTexParameter(g.TEXTURE_2D,g.TEXTURE_MAX_LEVEL);
 g.bindTexture(g.TEXTURE_2D,bound);g.activeTexture(previous);
 window.authoredOrigins=r.marketEyeOrigins.slice();
 return mip;
}"""


def sample(page, step, lod, view, out):
    page.evaluate('marketQA.r.marketEyeOrigins.set(authoredOrigins)')
    draw(page, view)  # Settle visibility after moving the street camera.
    frame, image = draw(page, view)
    bounds = page.evaluate(HEAD_BOUNDS)
    # Keep the native body color, normal, rig and camera. Disable only the 4K windows.
    page.evaluate('marketQA.r.marketEyeOrigins.fill(-8192)')
    control, base = draw(page, view)
    for field in ('camera', 'time', 'phase', 'pos', 'poseSha256'):
        if frame[field] != control[field]:
            raise ValueError('Orbital control changed ' + field)
    calls = [call for call in frame['calls'] if call['main']]
    if len(calls) != 1 or calls[0]['key'] != 'marketPed' + str(lod) or calls[0]['instances'] != 1:
        raise ValueError('Resident did not use the expected native mesh')

    delta = np.abs(np.asarray(image, dtype=np.int16) - np.asarray(base, dtype=np.int16)).max(axis=2)
    x0, y0, x1, y1 = bounds
    inside = delta[y0:y1, x0:x1].copy()
    delta[y0:y1, x0:x1] = 0
    if not inside.size or np.any(delta > 2):
        image.save(out / 'material.png')
        base.save(out / 'control.png')
        raise ValueError(f'{view} step {step} has {np.sum(delta > 2)} changed pixels outside the head')
    if step == 0:
        image.save(out / (view + '.png'))
    distance = np.hypot(frame['camera'][0] - frame['pos'][0], frame['camera'][2] - frame['pos'][1])
    return {
        'step': step, 'lod': lod, 'draws': len(calls), 'rangeM': round(float(distance), 3),
        'pos': frame['pos'], 'phase': frame['phase'], 'time': frame['time'], 'camera': frame['camera'],
        'bounds': bounds, 'peakRgb8': int(inside.max()), 'changedAbove2': int(np.sum(inside > 2)),
        'peakOutsideHead': int(delta.max()), 'poseSha256': frame['poseSha256'],
        'frame': frame['sha256'], 'control': control['sha256'],
    }


def measure(html, out):
    source = html.read_bytes()
    out.mkdir(parents=True, exist_ok=False)
    report = {'htmlSha256': sha256(source).hexdigest(), 'samples': []}
    errors = []
    with sync_playwright() as pw, pw.chromium.launch(**launch_options()) as browser:
        page = load_page(browser, source.decode(), errors)
        scene = page.evaluate(SETUP)
        report.update(actor=scene['actor'], seed=scene['seed'], browser=browser.version, gpu=scene['renderer'])
        report['maxMip'] = page.evaluate(MATERIAL)
        if report['maxMip'] != 6:
            raise ValueError('Distant orbital mips are missing')
        draw(page, 'near')
        page.evaluate(WALK)
        for step in range(5):
            if step:
                page.evaluate('marketQA.settle(.12)')
            for lod, view in enumerate(('near', 'far')):
                record = sample(page, step, lod, view, out)
                report['samples'].append(record)
                print(view, step, record['changedAbove2'], flush=True)
        for lod in (0, 1):
            frames = [f for f in report['samples'] if f['lod'] == lod]
            if not all(f['changedAbove2'] for f in frames):
                raise ValueError('No orbital coverage in a sample of LOD ' + str(lod))
            if len({f['poseSha256'] for f in frames}) != len(frames):
                raise ValueError('Expected five different walking poses')
        if errors:
            raise RuntimeError(errors)
    (out / 'marcha.json').write_text(json.dumps(report, indent=2, ensure_ascii=False) + '\n')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--html', type=Path, required=True)
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    measure(args.html, args.out)
