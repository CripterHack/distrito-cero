"""Matched Mercado frames, UV counterfactuals and visible coverage for SPEC-002."""
import argparse
import base64
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import sys

import numpy as np
from PIL import Image
from playwright.sync_api import sync_playwright

from capture_cast_lighting import SAMPLE, SCRIPT
from capture_market_pedestrian import SETUP, launch_options
from render_lod_seam import EXTRACT_SETUP

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(ROOT / 'qa/mercado-v02054'), str(ROOT / 'qa/sleeves-v02045')]
from vistas import start
from reparto import PREPARE, IDENTITY

# Original street shot and two close-ups at fixed distance. The last two
# repeat the joint portrait with different native sun elevations.
CASES = [
    ('frontal', 'neckline', .83, ['base', 'uv', 'omit', 'normal', 'restored']),
    ('oblicua', 'neckOblique', .83, ['base', 'uv', 'omit', 'normal']),
    ('dia', 'urbanPair', .83, ['base', 'uv', 'omit']),
    ('rasante', 'urbanPair', .39, ['base', 'uv']),
    ('noche', 'urbanPair', .055, ['base', 'uv']),
]
# Rectangles selected on the unchanged reference. Coordinates start at the top left.
BANDS = {
    'frontal': {'skin': [508, 308, 582, 310], 'edge': [508, 318, 582, 320]},
    'oblicua': {'skin': [491, 308, 534, 310], 'edge': [491, 318, 534, 320]},
}
PATCHES = {
    'resident': {'forehead': [222, 86, 260, 99], 'jacket': [313, 230, 350, 250], 'shirt': [222, 257, 250, 300]},
    'player': {'forehead': [814, 145, 852, 158], 'jacket': [911, 268, 948, 288], 'shirt': [826, 298, 854, 341]},
}


def mean_code(image, rect):
    x, y, right, bottom = rect
    return round(float((image[y:bottom, x:right] @ [.2126, .7152, .0722]).mean()), 3)


def compare(reference, pixels):
    delta = np.abs(pixels - reference).max(axis=2)
    y, x = np.nonzero(delta)
    return dict(changed=int(x.size), maxChannel=int(delta.max()),
                bounds=[int(x.min()), int(y.min()), int(x.max())+1, int(y.max())+1] if x.size else None)


def capture(page, env, errors, dest):
    info = page.evaluate(SETUP)
    del info['clips']
    info.update(page.evaluate(PREPARE))
    assert info['canvas'] == [1080, 624] and info['quality'] == 'high'
    stage = page.evaluate(SCRIPT.read_text())
    page.evaluate(IDENTITY, False)
    page.evaluate(EXTRACT_SETUP)
    for module in ('urban_neck_uv.js', 'urban_neck_coverage.js'):
        page.evaluate((HERE / module).read_text())
    page.evaluate("window.sampleNeck=(" + SAMPLE + "); window.castLight={}; void 0")
    inventory = page.evaluate("""() => {
        window.neckProbe = urbanNeckUV(marketQA.r)
        return neckProbe.report
    }""")
    shot = (HERE / 'urban_neck_frame.js').read_text()
    report = dict(html=env['html'], version=env['version'], chromium=env['browser'], environment=info,
                  stage=stage, inventory=inventory, patches=PATCHES, cases={})
    (dest / 'inventory.json').write_text(json.dumps(inventory, indent=2)+'\n')
    for name, view, daylight, modes in CASES:
        record = report['cases'][name] = dict(view=view, daylight=daylight, images={})
        for mode in modes:
            frame = page.evaluate(shot, dict(view=view, daylight=daylight,
                                             mode='base' if mode == 'restored' else mode))
            data = {mode: frame.pop('png')}
            if 'noContact' in frame:
                control = frame.pop('noContact')
                coverage = frame.pop('coverage')
                scale = frame.pop('contactScale')
                if mode == 'base':
                    record.update(coverage=coverage, contactScale=scale)
                    data['noContact'] = control
                else:
                    assert record['coverage'] == coverage and record['contactScale'] == scale
                    assert sha256(base64.b64decode(control)).hexdigest() == record['images']['noContact']['sha256']
            frame['pose'] = sha256(np.array(frame['pose'], dtype='<f4').tobytes()).hexdigest()
            if mode == 'base':
                record['frame'] = frame
            assert frame == record['frame'], (name, mode, 'Scene, pose, light or camera changed')
            assert not errors, errors
            for key, encoded in data.items():
                raw = base64.b64decode(encoded, validate=True)
                image = np.asarray(Image.open(BytesIO(raw)).convert('RGB'), dtype=np.int16)
                assert image.shape == (624, 1080, 3)
                if key == 'base':
                    reference = image
                stats = compare(reference, image)
                if view == 'urbanPair' and key == 'base':
                    stats['patches'] = {actor: {k: mean_code(image, rect) for k, rect in boxes.items()}
                                        for actor, boxes in PATCHES.items()}
                if key == 'restored':
                    assert raw == (dest / (name+'-base.png')).read_bytes()
                if key in ('normal', 'noContact'):
                    assert stats['changed'] > 0, (name, key, 'No positive control')
                (dest / (name+'-'+key+'.png')).write_bytes(raw)
                print(name, key, stats, flush=True)
                record['images'][key] = dict(sha256=sha256(raw).hexdigest(), **stats)
            (dest / 'partial.json').write_text(json.dumps(report, allow_nan=False)+'\n')
    finish(report, dest)
    (dest / 'partial.json').unlink()


def finish(report, dest):
    # The comparison stage precedes the Nómada preset. Keep that initial look
    # separate from the identity actually measured in each draw.
    report['stage']['initialLook'] = report['stage'].pop('look')
    for case in report['cases'].values():
        assert case['frame']['look']['build'] == 1 and case['frame']['look']['outfit'] == 0
        assert all(row['equal'] > 0 for row in case['coverage']['controls'])
    group = [report['cases'][k]['frame'] for k in ('dia', 'rasante', 'noche')]
    for prop in ('pose', 'shot', 'vp', 'time', 'player', 'resident', 'look', 'geometry'):
        assert all(row[prop] == group[0][prop] for row in group)
    assert len({tuple(row['light']['sun']) for row in group}) == 3
    # Equal rounded averages could hide opposing changes. Count differing RGB
    # pixels in each preselected strip in addition to the whole-frame metric.
    report['bands'] = BANDS
    for name, strips in BANDS.items():
        images = report['cases'][name]['images']
        reference = np.asarray(Image.open(dest / (name+'-base.png')).convert('RGB'), dtype=np.int16)
        for key, stats in images.items():
            raw = (dest / (name+'-'+key+'.png')).read_bytes()
            assert sha256(raw).hexdigest() == stats['sha256']
            image = np.asarray(Image.open(BytesIO(raw)).convert('RGB'), dtype=np.int16)
            stats['bands'] = {k: mean_code(image, rect) for k, rect in strips.items()}
            stats['bandChanges'] = {}
            for band, (x, y, right, bottom) in strips.items():
                region = np.s_[y:bottom, x:right]
                stats['bandChanges'][band] = compare(reference[region], image[region])['changed']
    (dest / 'report.json').write_text(json.dumps(report, allow_nan=False)+'\n')


def main():
    if not __debug__:
        raise RuntimeError('Run with Python assertions enabled')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    dest = parser.parse_args().output.resolve()
    dest.mkdir(parents=True, exist_ok=False)
    with sync_playwright() as pw, pw.chromium.launch(**launch_options()) as browser:
        page, env, errors = start(browser, ROOT/'index.html')
        page.set_default_timeout(600000)
        print(env, flush=True)
        capture(page, env, errors, dest)


if __name__ == '__main__':
    main()
