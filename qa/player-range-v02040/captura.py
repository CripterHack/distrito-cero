"""Compare stock characters and extremes of the creator using the street renderer."""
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
from capture_face_cast import PREPARE
from capture_market_pedestrian import SETUP, launch_options, load_page, sync_playwright


def cases():
    # The resident is drawn next to the player in every frame, even in closeups.
    for name, label, outfit in [('nomada', 'nomada', 0), ('aurora', 'aurora', 1), ('residente', 'nomada', 0)]:
        actor = 'resident' if name == 'residente' else 'player'
        for view in ['front', 'threeQuarter', 'profile']:
            yield f'{name}-{view}', actor, label, dict(outfit=outfit), view, 'day'
    for i in range(9):
        yield f'forma-{i}', 'player', 'nomada', dict(face=(i-4)/4), 'front', 'day'
    for skin, label in [(4, 'ebano'), (5, 'marfil')]:
        for sign in (-1, 1):
            name = f'{label}-{sign+1}'
            mixed = dict(skin=skin, outfit=int(sign > 0), face=sign, build=-sign, neck=sign,
                         neckLength=-sign, hairVolume=sign, hairStyle=8)
            yield name+'-front', 'player', 'nomada', mixed, 'front', 'day'
            yield name+'-profile', 'player', 'nomada', mixed, 'profile', 'day'
            yield name+'-rasante', 'player', 'nomada', mixed, 'threeQuarter', 'raking'
            yield name+'-noche', 'player', 'nomada', mixed, 'front', 'night'
    for label, outfit in [('nomada', 0), ('aurora', 1)]:
        yield label+'-calle', 'group', label, dict(outfit=outfit), 'street', 'day'


IDENTITY = """([preset, options]) => {
    const {look}=DC.Appearance.presets.find(p=>p.id===preset);
    const value={...look,...options};
    if (!DC.Appearance.valid(value)) throw Error('Invalid creator preset');
    marketQA.sim.setIdentity('Retrato', value);
    return value;
}"""
POSE = """() => {
    const {r,sim}=marketQA, look=sim.appearance;
    const values=[look.build,look.face,look.hairStyle,look.neck,look.neckLength,
                  look.hairVolume,Number(look.browMatch)];
    if(values.some((value,i)=>Math.fround(value)!==r.appearancePixels[i]))
       throw Error("Player traits disagree with the requested controls");
    return Array.from(r.heroPalette);
}"""


def capture(html, output, limit=None):
    output.mkdir(parents=True, exist_ok=False)
    raw = html.read_bytes()
    errors, frames = [], {}
    with sync_playwright() as pw, pw.chromium.launch(**launch_options()) as browser:
        page = load_page(browser, raw.decode(), errors)
        env = page.evaluate(SETUP)
        del env['clips']
        env.update(page.evaluate(PREPARE))
        assert env['canvas'] == [852, 744] and env['quality'] == 'high'
        # Add a 75 degree view to the existing QA camera, leaving the native renderer untouched.
        fixture = SCRIPT.read_text()
        marker = 'const angles = {'
        assert fixture.count(marker) == 1
        stage = page.evaluate(fixture.replace(marker, marker+' profile: Math.PI*5/12,'))
        report = dict(htmlSha256=sha256(raw).hexdigest(), environment=env, browser=browser.version,
                      version=page.locator('meta[name="application-version"]').get_attribute('content'),
                      stage=stage, frames=frames, errors=errors)
        for name, actor, preset, options, view, light in cases():
            if limit and name not in limit:
                continue
            expected = page.evaluate(IDENTITY, [preset, options])
            page.evaluate(SET_LIGHT, light)
            record = page.evaluate(SAMPLE, dict(view=view, who=actor))
            assert record['look'] == expected
            pose = page.evaluate(POSE)
            assert len(pose) == 49*16
            png = base64.b64decode(record.pop('png'))
            record['paletteSha256'] = sha256(struct.pack(f'<{len(pose)}f', *pose)).hexdigest()
            record['pngSha256'] = sha256(png).hexdigest()
            frames[name] = record
            (output / (name+'.png')).write_bytes(png)
            print(name, flush=True)
        if errors:
            raise RuntimeError(errors)
    if limit and set(frames) != set(limit):
        raise ValueError('Requested an unknown view')
    (output/'capturas.json').write_text(json.dumps(report, separators=(',', ':'))+'\n')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('html', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--only', nargs='+', help='Capture only named views for a quick preview')
    args = parser.parse_args()
    capture(args.html, args.output, args.only)
