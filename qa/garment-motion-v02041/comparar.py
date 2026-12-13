"""Coteja las poses, cuenta las diferencias visibles y compone los paneles."""
import argparse
import json
import sys
from hashlib import sha256
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

from captura import cases, ROOT, PROFILES, POSES, SEQUENCE

sys.path.insert(0, str(ROOT / 'tools/qa'))
from compose_player_comparison import label, LANCZOS, MUTED, PAPER

VERSIONS = ('0.20.40', '0.20.41')
NAMES = ('Nómada · Urbano', 'Aurora · Entallado')
CAPTIONS = {'run': 'Carrera', 'walk': 'Caminata', 'crouch': 'En cuclillas',
            'silla5': 'Sentado'}
BACKGROUND = (700, 586, 722, 612)
DENIM = {'nomada_1_run': {'inside': (390, 346, 406, 354), 'front': (243, 275, 307, 439)},
         'nomada_1_silla5': {'inside': (325, 330, 330, 333)}}
WAIST = {1: [(260, 120, 340, 240), (390, 120, 470, 240)],
         -1: [(260, 120, 340, 240), (390, 120, 430, 240)]}


def load(folder, version):
    report = json.loads((folder / 'capturas.json').read_bytes())
    frames, images = report['frames'], {}
    assert report['version'] == version
    assert report['env']['drawingBuffer'] == [732, 624]
    looks = {profile: frames[f'{profile}_1_run']['case']['look'] for profile in PROFILES}
    expected = dict(cases(looks))
    assert frames.keys() == expected.keys()
    for name, frame in frames.items():
        assert frame['case'] == expected[name]
        path = folder / (name + '.png')
        assert sha256(path.read_bytes()).hexdigest() == frame['png']
        with Image.open(path) as image:
            assert image.size == (732, 624)
            images[name] = image.convert('RGB')
    sequence = [frames[f'nomada_1_{p}'] for p in SEQUENCE]
    assert len({f['palette'] for f in sequence}) == len(SEQUENCE)
    assert all(f['camera'] == sequence[0]['camera'] for f in sequence)
    for name, frame in frames.items():
        pose = name.split('_')[-1]
        ref = frames['nomada_1_' + ('silla5' if pose == 'dorso' else pose)]
        assert (frame['palette'], frame['rootY']) == (ref['palette'], ref['rootY'])
    return report, images


def difference(old, new):
    delta = np.abs(np.asarray(new, dtype='i2') - np.asarray(old, dtype='i2')).max(axis=2)
    mask = delta > 8
    return dict(maxRgb=int(delta.max()), pixelsOver8=int(mask.sum()))


def denim_luma(image, boxes):
    """Luma sobre los canales de pantalla, con valores de 0 a 255."""
    return {name: round(float((np.asarray(image.crop(box)) @ [.2126, .7152, .0722]).mean()), 5)
            for name, box in boxes.items()}


def detached(mask):
    """Píxeles verdes que no enlazan con la primera fila mediante sus cuatro vecinos."""
    joined = np.zeros_like(mask)
    joined[0] = mask[0]
    while True:
        prior = joined.copy()
        joined[1:] |= prior[:-1]
        joined[:-1] |= prior[1:]
        joined[:, 1:] |= prior[:, :-1]
        joined[:, :-1] |= prior[:, 1:]
        joined &= mask
        if np.array_equal(prior, joined):
            return int((mask & ~joined).sum())


def hem(image, build, threshold):
    """Mayor salto del borde salvia en cuatro columnas, a cada lado de la cremallera."""
    left, right = WAIST[build]
    area = left[:2] + right[2:]
    red, green, blue = np.asarray(image.crop(area), dtype='i2').transpose(2, 0, 1)
    sage = (green - red >= threshold) & (green - blue >= threshold / 2)
    result = []
    for box in WAIST[build]:
        mask = sage[:, box[0] - area[0]:box[2] - area[0]]
        assert mask.any(axis=0).all(), (box, threshold)
        edge = mask.shape[0] - 1 - np.argmax(mask[::-1], axis=0)
        filtered = np.median(np.lib.stride_tricks.sliding_window_view(edge, 5), axis=1)
        result.append(int(np.abs(filtered[4:] - filtered[:-4]).max()))
    return dict(stepPx=result, detachedPx=detached(sage))


def compare(folders):
    (old, a), (new, b) = [load(folder, version) for folder, version in zip(folders, VERSIONS)]
    assert old['html'] != new['html'] and old['env'] == new['env']
    stats = dict(environment=old['env'], htmlSha256={x['version']: x['html'] for x in [old, new]},
                 profiles={}, poses={}, frames={}, backgroundBox=BACKGROUND, hemBoxes=WAIST, denimBoxes=DENIM)
    for key, left in old['frames'].items():
        right = new['frames'][key]
        for field in ['case', 'parts', 'palette', 'rootY', 'camera']:
            assert left[field] == right[field], (key, field)
        profile, build, pose = key.split('_')
        case = left['case']
        stats['profiles'][profile + '_' + build] = dict(look=case['look'], parts=left['parts'])
        params = dict(time=case['time'], daylight=case['daylight'], actor=case['sample']['actor'],
                      camera=left['camera'], rootY=left['rootY'], paletteSha256=left['palette'])
        prior = stats['poses'].setdefault(pose, params)
        assert prior == params
        assert difference(a[key].crop(BACKGROUND), b[key].crop(BACKGROUND))['maxRgb'] == 0, key
        frame = dict(pngSha256=[left['png'], right['png']], **difference(a[key], b[key]))
        if key in DENIM:
            frame['denimLuma'] = [denim_luma(p[key], DENIM[key]) for p in (a, b)]
            new_luma = frame['denimLuma'][1]
            if key == 'nomada_1_run' and new_luma['inside'] >= new_luma['front']:
                raise ValueError(f'El interior del vaquero debe ser más oscuro que el frontal. {new_luma}')
        if profile == 'aurora' and pose in ('crouch', 'run'):
            frame['hem'] = {t: [hem(p[key], int(build), t) for p in (a, b)] for t in (3, 5, 10)}
        stats['frames'][key] = frame
    return stats, [a, b]


def gallery(photos, profile, name):
    width, height, x0, y0, gap = 384, 320, 140, 136, 8
    sheet = Image.new('RGB', (x0 + width * 4 + gap * 3 + 24, y0 + height * 4 + 2 * gap + 90), PAPER)
    draw = ImageDraw.Draw(sheet)
    label(draw, (24, 14), name, 32, True)
    label(draw, (24, 60), 'Ajuste del pantalón y de la chaqueta en los dos extremos de complexión', 19, color=MUTED)
    for col, pose in enumerate(POSES):
        x = x0 + col * (width + gap)
        label(draw, (x, y0 - 34), CAPTIONS[pose], 20, True)
    for group, build in enumerate([1, -1]):
        top = y0 + group * (height * 2 + gap + 66)
        label(draw, (24, top - 32), '+100' if build == 1 else '−100', 21, True)
        for row, version in enumerate(VERSIONS):
            y = top + row * (height + gap)
            label(draw, (24, y + 5), 'v' + version, 18, bool(row))
            for col, pose in enumerate(POSES):
                key = f'{profile}_{build}_{pose}'
                photo = photos[row][key].crop((66, 0, 666, 500))
                sheet.paste(photo.resize((width, height), LANCZOS), (x0 + col * (width + gap), y))
    return sheet


def seat_frame(photos, index):
    width, height, x0, y0, gap = 420, 350, 125, 116, 8
    sheet = Image.new('RGB', (x0 + width * 2 + gap + 22, y0 + height * 2 + gap + 20), PAPER)
    draw = ImageDraw.Draw(sheet)
    label(draw, (20, 12), 'De pie a sentado', 29, True)
    label(draw, (20, 54), 'Complexión +100', 17, color=MUTED)
    label(draw, (564, 28), f'Pose sentada    {index * 20} %', 18, True)
    for j in range(len(SEQUENCE)):
        x = 800 + j * 30
        draw.rounded_rectangle((x, 31, x + 24, 45), 4, fill='#267665' if j <= index else '#c3d1cd')
    for col, profile in enumerate(PROFILES):
        x = x0 + col * (width + gap)
        label(draw, (x, y0 - 32), NAMES[col], 18, True)
        for row, version in enumerate(VERSIONS):
            y = y0 + row * (height + gap)
            label(draw, (20, y + 5), 'v' + version, 17, bool(row))
            key = f'{profile}_1_{SEQUENCE[index]}'
            frame = photos[row][key].crop((66, 0, 666, 500))
            sheet.paste(frame.resize((width, height), LANCZOS), (x, y))
    return sheet


def details(photos):
    shots = [('nomada_1_run', 'Nómada', 'Carrera', 82),
             ('aurora_1_crouch', 'Aurora', 'En cuclillas', 24),
             ('nomada_1_dorso', 'Nómada', 'Sentado', 26),
             ('aurora_1_dorso', 'Aurora', 'Sentado', 26)]
    width, height, x0, y0, gap = 514, 302, 158, 104, 8
    sheet = Image.new('RGB', (x0 + width * 2 + gap + 24, y0 + height * 4 + 3 * gap + 24), PAPER)
    draw = ImageDraw.Draw(sheet)
    label(draw, (24, 14), 'Cinturilla y costura central  ·  Complexión +100', 29, True)
    for col, version in enumerate(VERSIONS):
        x = x0 + col * (width + gap)
        label(draw, (x, y0 - 32), 'v' + version, 20, True)
        for row, (key, name, pose, top) in enumerate(shots):
            y = y0 + row * (height + gap)
            if not col:
                label(draw, (24, y + 5), name, 19, True)
                label(draw, (24, y + 35), pose, 17, color=MUTED)
            photo = photos[col][key].crop((109, top, 109 + width, top + height))
            sheet.paste(photo, (x, y))
    return sheet


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before', type=Path)
    parser.add_argument('after', type=Path)
    parser.add_argument('out', type=Path)
    args = parser.parse_args()
    stats, photos = compare([args.before, args.after])
    out = args.out
    out.mkdir(exist_ok=False, parents=True)
    (out / 'mediciones.json').write_text(json.dumps(stats, indent=2) + '\n')
    for profile, name in zip(PROFILES, NAMES):
        gallery(photos, profile, name).save(out / (profile + '.webp'), lossless=True)
    details(photos).save(out / 'detalle.webp', lossless=True)
    sequence = [seat_frame(photos, i) for i in range(len(SEQUENCE))]
    sequence[0].save(out / 'sentarse.webp', lossless=True, save_all=True, loop=0,
                     append_images=sequence[1:] + sequence[-2:0:-1],
                     duration=([750] + [200] * (len(sequence) - 2)) * 2)


if __name__ == '__main__':
    main()
