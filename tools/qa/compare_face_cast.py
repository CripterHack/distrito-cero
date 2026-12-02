"""Compare registered native portraits without resizing, retouching or normalizing their colors."""

import argparse
from hashlib import sha256
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

from capture_face_cast import LIGHTS, SUBJECTS
from compose_cast_lighting import luma
from compose_player_comparison import label, PAPER, MUTED

NAMES = {'trigo': 'Jugador · Trigo', 'ebano': 'Jugador · Ébano', 'residente': 'Residente del Mercado'}
VIEWS = {
    'day': ('Rostros de día', 'dia.webp'),
    'raking': ('Rostros con luz rasante', 'rasante.webp'),
    'night': ('Rostros de noche', 'noche.webp'),
    'tres-cuartos': ('Rostros a tres cuartos', 'tres-cuartos.webp'),
}
FRONT = (221, 86, 631, 628)
EYES = (151, 265, 701, 496)
# Fixed source-pixel rectangles, including both sides, traced on the reference image.
EYE_BOUNDS = {
    'player': {'brows': [(210, 288, 382, 339), (469, 288, 641, 339)],
               'upperLidsAndIris': [(233, 351, 367, 412), (485, 351, 619, 412)]},
    'resident': {'brows': [(204, 349, 393, 407), (443, 348, 644, 405)],
                 'upperLidsAndIris': [(205, 405, 387, 467), (447, 405, 646, 467)]},
}
# Frontal samples cover the eye opening and neighboring lid skin. Each is paired
# with skin on the same cheek to distinguish orbital changes from general exposure.
FACE_SAMPLES = {
    'player': {'leftEye': (333, 326, 399, 365), 'leftCheek': (318, 378, 354, 413),
               'rightEye': (449, 326, 515, 365), 'rightCheek': (489, 378, 525, 413)},
    'resident': {'leftEye': (322, 348, 402, 392), 'leftCheek': (318, 403, 356, 440),
                 'rightEye': (441, 348, 521, 392), 'rightCheek': (492, 403, 530, 440)},
}


def image(folder, name, frame):
    path = folder / (name + '.png')
    raw = path.read_bytes()
    if sha256(raw).hexdigest() != frame['sha256']:
        raise ValueError('PNG hash mismatch: ' + str(path))
    with Image.open(path) as p:
        if p.size != (852, 744):
            raise ValueError('Expected native 852 × 744 pixels')
        return p.convert('RGB')


def validate(before, after):
    names = {f'{view}-{who}' for view in (*VIEWS, 'detalle') for who in SUBJECTS} | {'calle'}
    for report in (before, after):
        if set(report['frames']) != names:
            raise ValueError('Incomplete face comparison')
        frames = report['frames']
        for who, skin in SUBJECTS.items():
            still = frames['day-' + who]
            for mode in LIGHTS:
                frame = frames[mode + '-' + who]
                if frame['look']['skin'] != skin or any(frame[k] != still[k] for k in ('shot', 'time', 'player', 'resident', 'look')):
                    raise ValueError('Skin, camera or actor moved while changing light: ' + who)
            day, rake, night = [frames[light + '-' + who]['light'] for light in LIGHTS]
            if (day['sun'] != night['sun'] or day['day'] != rake['day'] or day['day'] <= night['day'] or
                rake['shadowVP'] == day['shadowVP'] or abs(np.degrees(np.arcsin(rake['sun'][1])) - 12) > .01):
                raise ValueError('Expected daylight, the 12° grazing key and night')
        for view in (*VIEWS, 'detalle'):
            trigo, ebano = [frames[f'{view}-{who}'] for who in ('trigo', 'ebano')]
            if [k for k in trigo['look'] if trigo['look'][k] != ebano['look'][k]] != ['skin']:
                raise ValueError('The two player looks also differ outside the skin tone')
            if any(trigo[k] != ebano[k] for k in ('time', 'shot', 'player', 'resident', 'light')):
                raise ValueError('Skin-tone comparison moved the lights, clock, camera or actors')
    if before['htmlSha256'] == after['htmlSha256'] or before['version'] == after['version']:
        raise ValueError('Expected two distinct versions')
    if any(before[k] != after[k] for k in ('environment', 'chromium', 'stage')):
        raise ValueError('Different capture environment')
    for name in names:
        x, y = (r['frames'][name] for r in (before, after))
        for key in ('shot', 'time', 'player', 'resident', 'visits', 'look', 'light'):
            if x[key] != y[key]:
                raise ValueError(f'Unmatched {name}: {key}')


def rectangle_samples(photo, rects):
    return np.concatenate([np.asarray(photo.crop(box)).reshape(-1, 3) for box in rects])


def measure(pair, bounds):
    x, y = [rectangle_samples(p, bounds) for p in pair]
    delta = np.abs(x.astype(np.int16) - y.astype(np.int16)).max(axis=1)
    return {'bounds': bounds, 'pixels': len(x), 'over8': int((delta > 8).sum()),
            'maximumChange': int(delta.max()),
            'meanScreenLuminance': [round(float(luma(img).mean()), 6) for img in (x, y)]}


def portraits(frames, versions, mode, out):
    margin, gap, top, band = 18, 10, 58, 29
    width, height = FRONT[2] - FRONT[0], FRONT[3] - FRONT[1]
    board = Image.new('RGB', (2*margin + 3*width + 2*gap, top + 2*(height + band) + gap + margin), PAPER)
    draw = ImageDraw.Draw(board)
    label(draw, (margin, 10), VIEWS[mode][0], 30, True)
    for row, version in enumerate(versions):
        y = top + row*(height + band + gap)
        for col, (who, title) in enumerate(NAMES.items()):
            x = margin + col*(width + gap)
            label(draw, (x, y), title + ' · v' + version, 18, True)
            board.paste(frames[f'{mode}-{who}'][row].crop(FRONT), (x, y+band))
    board.save(out, lossless=True, method=5)


def eye_detail(frames, versions, out):
    margin, gap, top, band = 18, 12, 60, 28
    width, height = EYES[2] - EYES[0], EYES[3] - EYES[1]
    board = Image.new('RGB', (2*margin + 2*width + gap, top + 3*(height + band) + 2*gap + margin), PAPER)
    draw = ImageDraw.Draw(board)
    label(draw, (margin, 10), 'Ceja, párpado e iris', 30, True)
    for row, (who, title) in enumerate(NAMES.items()):
        y = top + row*(height + band + gap)
        for col, version in enumerate(versions):
            x = margin + col*(width + gap)
            label(draw, (x, y), title + ' · v' + version, 18, True)
            board.paste(frames['detalle-' + who][col].crop(EYES), (x, y+band))
    board.save(out, lossless=True, method=5)


def compare(before, after, out):
    folders = (before, after)
    reports = [json.loads((p/'captura.json').read_bytes()) for p in folders]
    validate(*reports)
    out.mkdir(parents=True, exist_ok=True)
    photos, stats = {}, {}
    for name in sorted(reports[0]['frames']):
        photos[name] = [image(folder, name, report['frames'][name]) for folder, report in zip(folders, reports)]
        if name == 'calle':
            continue
        control = measure(photos[name], [(8, 8, 56, 56)])
        if control['maximumChange']:
            raise ValueError('Changed architecture in the fixed background control: ' + name)
        stats[name] = {'background': control}
        if name.startswith('detalle-'):
            key = 'resident' if name.endswith('residente') else 'player'
            for feature, bounds in EYE_BOUNDS[key].items():
                stats[name][feature] = measure(photos[name], bounds)
        else:
            stats[name]['portrait'] = measure(photos[name], [FRONT])
            if name.split('-')[0] in LIGHTS:
                key = 'resident' if name.endswith('residente') else 'player'
                for part, box in FACE_SAMPLES[key].items():
                    stats[name][part] = measure(photos[name], [box])
    versions = [r['version'] for r in reports]
    for mode, (_, file) in VIEWS.items():
        portraits(photos, versions, mode, out/file)
    eye_detail(photos, versions, out/'ojos.webp')
    # Keep each native viewport at full width to show both actors at street scale.
    street = Image.new('RGB', (2*852 + 3*16, 805), PAPER)
    draw = ImageDraw.Draw(street)
    for i, version in enumerate(versions):
        label(draw, (16 + i*868, 8), 'Mercado · v' + version, 24, True, MUTED)
        street.paste(photos['calle'][i], (16 + i*868, 45))
    street.save(out/'calle.webp', lossless=True, method=5)
    products = [name for _, name in VIEWS.values()] + ['ojos.webp', 'calle.webp']
    record = {'builds': dict(zip(versions, reports)), 'measurements': stats,
              'files': {f: sha256((out/f).read_bytes()).hexdigest() for f in products}}
    (out/'mediciones.json').write_text(json.dumps(record, separators=(',', ':')) + '\n')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--before', type=Path, required=True)
    parser.add_argument('--after', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    compare(args.before, args.after, args.output)
