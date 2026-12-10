"""Verify registered WebGL photographs and prepare the eye comparison and live blink sequence."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools/qa'))
from compare_resident_gaze import CUT, INTACT, boxes_mask, rgb, text

PHASES = ('open', 'half', 'closed')
DIRECTIONS = ('left', 'center', 'right')
VIEWS = ('detail0', 'detail1')
# Include the upper fold and lower rim beyond the narrower v0.20.37 iris scans.
LIDS = ((209, 388, 380, 465), (472, 384, 628, 465))
REGISTER = ('actor', 'view', 'angle', 'time', 'player', 'yaw', 'eye', 'target', 'fov', 'light', 'poseSha256', 'calls')


def read(folder):
    report = json.loads((folder / 'capturas.json').read_text())
    pictures = {}
    for name, frame in report['frames'].items():
        p = folder / (name + '.png')
        assert sha256(p.read_bytes()).hexdigest() == frame['pngSha256'], name
        with Image.open(p) as im:
            assert im.size == (852, 744)
            pictures[name] = im.convert('RGB')
    return report, pictures


def delta(first, second):
    return np.abs(rgb(first) - rgb(second)).max(axis=2)


def box_samples(diff):
    y, x = np.nonzero(diff)
    union = boxes_mask(diff.shape, LIDS)
    return {
        'pixels': int(len(y)), 'maxRgb8': int(diff.max()),
        'bounds': [int(x.min()), int(y.min()), int(x.max()) + 1, int(y.max()) + 1] if len(y) else None,
        'maxOutsideLidWindows': int(diff[~union].max()),
    }


def gaze_signal(diff, box):
    x0, y0, x1, y1 = box
    patch = diff[y0:y1, x0:x1].astype(float)
    row = patch.sum(axis=1)
    return {
        'pixels': int(np.count_nonzero(patch)), 'sumMaxChannel': int(row.sum()),
        'weightedRowPx': round(float(np.average(np.arange(y0, y1), weights=row)), 2) if row.any() else None,
    }


def same_pixels(a, b):
    return a.size == b.size and a.tobytes() == b.tobytes()


def eyelid_light(image, center_x):
    # A strip across the pupil under the advancing upper lid. Use the lower
    # periorbital skin as the local light reference and retain the dark lash seam.
    strip_top = 416
    strip = rgb(image.crop((center_x - 15, strip_top, center_x + 15, 466))) @ np.array([.2126, .7152, .0722])
    lid = float(np.median(strip[:430 - strip_top]))
    lash = min(float(np.median(strip[y - strip_top:y - strip_top + 3])) for y in range(433, 443))
    lower_skin = float(np.median(strip[460 - strip_top:]))
    return dict(lidLuma=round(lid, 2), lashLuma=round(lash, 2), lowerSkinLuma=round(lower_skin, 2))


def verify_front(report, images):
    signals = {}
    records = [report['frames'][f'detail0-{phase}-{direction}']
               for phase in ('open', 'closed') for direction in ('left', 'right')]
    for field in ('actor', 'view', 'time', 'yaw', 'eye', 'target', 'fov', 'light', 'poseSha256', 'calls'):
        assert all(r[field] == records[0][field] for r in records), ('unregistered smoke photographs', field)
    for phase in ('open', 'closed'):
        dx = delta(images[f'detail0-{phase}-left'], images[f'detail0-{phase}-right'])
        signals[phase] = [gaze_signal(dx, box) for box in INTACT]
        if phase == 'closed':
            assert not np.any(dx), 'The gaze still changes visible pixels when both lids close'
    assert all(eye['pixels'] > 0 for eye in signals['open']), 'One open iris did not move'
    for direction in ('left', 'right'):
        closed = images[f'detail0-closed-{direction}']
        change = box_samples(delta(closed, images[f'detail0-open-{direction}']))
        assert change['pixels'] and not change['maxOutsideLidWindows'], (direction, change)
    light = [eyelid_light(closed, x) for x in (292, 550)]
    for index, sample in enumerate(light):
        center = (292, 550)[index]
        # The two upper lids have different exposure under the brow. Compare each
        # to its own lash and pupil under this light; lower skin is only a reference.
        sample['openIrisLuma'] = max(eyelid_light(images[f'detail0-open-{direction}'], center)['lidLuma']
                                     for direction in ('left', 'right'))
        assert sample['lidLuma'] > max(sample['openIrisLuma'], sample['lashLuma']) + 4, ('Dark hollow or lost lash', sample)
    return dict(htmlSha256=report['htmlSha256'], browser=report['browser'], fixations=signals,
                closedLids=light, lightSampleCentersX=[292, 550], errors=report['errors'])


def compare(before, after, out):
    base, old = read(before)
    final, new = read(after)
    assert set(old) == set(new)
    assert not base['errors'] and not final['errors']
    for name in new:
        a, b = base['frames'][name], final['frames'][name]
        for key in REGISTER:
            assert a[key] == b[key], (name, key, a[key], b[key])
    out.mkdir(parents=True, exist_ok=True)
    data = {'versions': [base['version'], final['version']], 'htmlSha256': [base['htmlSha256'], final['htmlSha256']],
            'canvas': final['environment']['canvas'], 'browser': final['browser'], 'renderer': final['environment']['renderer'],
            'opticalCamera': {key: final['frames']['detail0-open-center'][key] for key in REGISTER},
            'referenceEyeBoxes': INTACT, 'lidAndFoldBoxes': LIDS, 'controls': {}, 'fixations': {}, 'sequence': [], 'errors': []}
    data['frontalSmoke'] = verify_front(final, new)
    for view in VIEWS:
        for phase in PHASES:
            key = f'{view}-{phase}'
            left, right = [new[key + '-' + side] for side in ('left', 'right')]
            gaze = delta(left, right)
            data['fixations'][key] = [gaze_signal(gaze, box) for box in INTACT]
            for direction in DIRECTIONS:
                name = key + '-' + direction
                open_name = f'{view}-open-{direction}'
                assert same_pixels(old[name], old[open_name]), ('baseline reacted to closure control', name)
                assert same_pixels(old[open_name], new[open_name]), ('resting face changed', name)
                controlled = box_samples(delta(new[name], new[open_name]))
                data['controls'][name] = controlled
                assert not controlled['maxOutsideLidWindows'], (name, controlled)
            if phase == 'closed':
                assert not np.any(gaze), ('lateral fixation remains visible behind shut lids', key)
        for eye in (0, 1):
            op, half, closed = [data['fixations'][view + '-' + p][eye] for p in PHASES]
            assert 0 == closed['pixels'] < half['pixels'] < op['pixels'], (view, eye, op, half, closed)
            assert half['weightedRowPx'] > op['weightedRowPx'] + 1, ('upper lid did not descend', view, eye, op, half)
    data['lodEffectError'] = {}
    for phase in PHASES:
        for direction in DIRECTIONS:
            near, far = [new[f'{v}-{phase}-{direction}'] for v in VIEWS]
            for box in INTACT:
                assert same_pixels(near.crop(box), far.crop(box)), (phase, direction, box)
            near_effect = rgb(near) - rgb(new[f'detail0-open-{direction}'])
            far_effect = rgb(far) - rgb(new[f'detail1-open-{direction}'])
            error = int(np.abs(near_effect - far_effect).max())
            data['lodEffectError'][f'{phase}-{direction}'] = error
            assert error == 0, ('Switching LOD changed the eyelid animation', phase, direction, error)
    if 'pause' in new:
        sequence = sorted(k for k in new if k.startswith('seq-') and len(k) == 6)
        assert len(sequence) == 16 and same_pixels(new['pause'], new['seq-07'])
        for name in sequence:
            a, b = base['frames'][name], final['frames'][name]
            assert a['nativeGreen'] == 1 and b['closureOverride'] is None
            green = b['instance'][9]
            assert abs(green - b['nativeGreen']) < 1e-6
            if green == 1:
                assert same_pixels(old[name], new[name]), ('open time sample differs', name)
            data['sequence'].append({'t': b['time'], 'closure': round(1 - green, 5),
                                     'pngSha256': [a['pngSha256'], b['pngSha256']]})
        closures = [s['closure'] for s in data['sequence']]
        assert closures[0] == closures[-1] == 0 and max(closures) == 1 and 0 < closures[4] < 1
        assert same_pixels(old['seq-07'], new['seq-07-open']), 'neutral control at the peak of the real blink'
        assert not same_pixels(new['seq-07'], new['seq-07-open'])
        data['sequenceStart'] = final['sequenceStart']
        data['pausePixelMatch'] = True
        data['sequenceCamera'] = {key: final['frames']['seq-00'][key] for key in ('eye', 'target', 'fov', 'light')}
    data['sourcePngSha256'] = {k: [base['frames'][k]['pngSha256'], final['frames'][k]['pngSha256']] for k in new}
    gallery(old, new, out, data)
    (out / 'mediciones.json').write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n')


def gallery(old, new, out, data):
    paper = '#f2f0eb'
    width, height = CUT[2] - CUT[0], CUT[3] - CUT[1]
    margin, gutter, gap = 20, 98, 10
    xs = [margin + gutter + (width + gap) * i for i in range(3)]
    ys = [89, 99 + height, 109 + height * 2]
    plate = Image.new('RGB', (xs[-1] + width + margin, ys[-1] + height + margin), paper)
    d = ImageDraw.Draw(plate)
    text(d, margin, 10, 'El parpadeo del residente · v' + data['versions'][1], 29, True)
    for x, title in zip(xs, ['Abierto', 'Medio cierre', 'Cerrado']):
        text(d, x, 57, title, 18, True)
    rows = [(old, 'detail0', 'v' + data['versions'][0]), (new, 'detail0', 'LOD 0'), (new, 'detail1', 'LOD 1')]
    for y, (images, view, label) in zip(ys, rows):
        text(d, margin, y + height // 2 - 9, label, 16, True)
        for x, phase in zip(xs, PHASES):
            plate.paste(images[f'{view}-{phase}-center'].crop(CUT), (x, y))
    plate.save(out / 'parpado.webp', lossless=True, method=5)
    with Image.open(out / 'parpado.webp') as saved:
        for y, (images, view, _) in zip(ys, rows):
            for x, phase in zip(xs, PHASES):
                assert same_pixels(saved.convert('RGB').crop((x, y, x+width, y+height)), images[f'{view}-{phase}-center'].crop(CUT))
    if data['sequence']:
        frames = []
        for i, sample in enumerate(data['sequence']):
            panel = Image.new('RGB', (2*width + gap + 2*margin, height + 56), paper)
            d = ImageDraw.Draw(panel)
            for j, (version, images) in enumerate(zip(data['versions'], (old, new))):
                x = margin + j * (width + gap)
                text(d, x, 7, 'v' + version, 18, True)
                panel.paste(images[f'seq-{i:02}'].crop(CUT), (x, 35))
            frames.append(panel)
        path = out / 'movimiento.webp'
        frames[0].save(path, save_all=True, append_images=frames[1:], lossless=True, method=5, duration=100, loop=0)
        with Image.open(path) as saved:
            assert saved.n_frames == len(frames)
            for i, frame in enumerate(frames):
                saved.seek(i)
                assert same_pixels(saved.convert('RGB'), frame)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--before', type=Path, required=True)
    parser.add_argument('--after', type=Path, required=True)
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    compare(args.before, args.after, args.out)
