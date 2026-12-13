"""Cotejar dos series de Nómada y publicar recortes del estudio WebGL."""
import argparse
import json
from hashlib import sha256
from math import cos, sin
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

from planos import BUILDS, ROOT, SEQUENCE, cases
from comparar import difference  # qa/garment-motion-v02041
from check_player_hem import BANDS, LIMIT, check_hem
from compose_player_comparison import label, LANCZOS, MUTED, PAPER

VERSIONS = ('0.20.41', '0.20.42')
PREVIOUS = ROOT / 'qa/garment-motion-v02041/mediciones.json'
# Coordenadas de recorte en el búfer del renderer, antes de cualquier reducción.
DETAILS = {
    'frente': ('Frente', (66, 60, 666, 324)),
    'silla5': ('Manga', (116, 115, 716, 379)),
    'axila': ('Costado', (68, 75, 668, 339)),
    'dorso': ('Espalda', (62, 42, 662, 306)),
    'lateral': ('Vaquero', (45, 71, 645, 335)),
}
BACKGROUND = (8, 8, 20, 20)


def compare(before, after):
    reports = [json.loads((d / 'capturas.json').read_bytes()) for d in (before, after)]
    old, new = reports
    previous = json.loads(PREVIOUS.read_bytes())
    assert [r['version'] for r in reports] == list(VERSIONS)
    assert old['html'] == previous['htmlSha256'][VERSIONS[0]]
    assert new['html'] == sha256((ROOT / 'index.html').read_bytes()).hexdigest()
    assert old['env'] == new['env'] and old['env']['drawingBuffer'] == [732, 624]
    profile = previous['profiles']['nomada_1']
    expected = dict(cases({'nomada': profile['look']}))
    assert all(r['frames'].keys() == expected.keys() for r in reports)
    stats = dict(environment=old['env'], htmlSha256={r['version']: r['html'] for r in reports},
                 backgroundBox=BACKGROUND, detailBoxes={p: box for p, (_, box) in DETAILS.items()},
                 profiles={}, poses={}, frames={})
    photos = {}
    for key, case in expected.items():
        a, b = (r['frames'][key] for r in reports)
        assert a['case'] == b['case'] == case, key
        assert a['parts'] == b['parts'] == profile['parts'], key
        for attr in ('camera', 'palette', 'rootY'):
            assert a[attr] == b[attr], (key, attr)
        assert b['seat'] == float(np.float32(case['sample']['actor']['seatBlend'])), key
        distance, yaw = case['distance'], case['yaw']
        eye = [distance * sin(yaw), case['height'] + case['lift'], case['focusZ'] + distance * cos(yaw)]
        assert a['camera']['target'] == [0, case['height'], case['focusZ']] and a['camera']['fov'] == .62, key
        np.testing.assert_allclose(a['camera']['eye'], eye, rtol=0, atol=1e-10, err_msg=key)
        pose = case['pose']
        ref = old['frames']['nomada_1_' + (pose if pose in SEQUENCE else SEQUENCE[-1])]
        assert (a['palette'], a['rootY']) == (ref['palette'], ref['rootY']), key
        stats['profiles'][key.rsplit('_', 1)[0]] = dict(look=case['look'], parts=a['parts'])
        params = dict(time=case['time'], daylight=case['daylight'], actor=case['sample']['actor'],
                      camera=a['camera'], rootY=a['rootY'], paletteSha256=a['palette'],
                      seatFloat32V42=b['seat'])
        prior = stats['poses'].setdefault(pose, params)
        assert prior == params, key
        pair = []
        for folder, frame in ((before, a), (after, b)):
            path = folder / (key + '.png')
            assert sha256(path.read_bytes()).hexdigest() == frame['png'], path
            with Image.open(path) as image:
                assert image.size == (732, 624), path
                pair.append(image.convert('RGB'))
        photos[key] = pair
        assert difference(*(im.crop(BACKGROUND) for im in pair))['maxRgb'] == 0, key
        frame = dict(pngSha256=[a['png'], b['png']], **difference(*pair))
        if pose in DETAILS:
            box = DETAILS[pose][1]
            frame['detail'] = difference(*(im.crop(box) for im in pair))
        stats['frames'][key] = frame
    sequence = [stats['poses'][pose] for pose in SEQUENCE]
    assert len({p['paletteSha256'] for p in sequence}) == len(SEQUENCE)
    assert all(p['camera'] == sequence[0]['camera'] for p in sequence)
    peaks = [check_hem(folder) for folder in (before, after)]
    assert min(peaks[0].values()) > LIMIT and max(peaks[1].values()) <= LIMIT, peaks
    stats['hem'] = dict(frame='nomada_1_dorso', bands=BANDS, limit=LIMIT, peaks=peaks)
    return stats, photos


def details(photos):
    width, height, x0, y0, gap = 600, 264, 148, 118, 10
    page = Image.new('RGB', (x0 + 2 * width + gap + 24, y0 + len(DETAILS) * (height + gap) + 14), PAPER)
    draw = ImageDraw.Draw(page)
    label(draw, (24, 15), 'Nómada sentado  ·  Corte urbano  ·  Complexión +100', 30, True)
    for col, version in enumerate(VERSIONS):
        x = x0 + col * (width + gap)
        label(draw, (x, 78), 'v' + version, 21, True)
        for row, (pose, (caption, box)) in enumerate(DETAILS.items()):
            y = y0 + row * (height + gap)
            if col == 0:
                label(draw, (24, y + 5), caption, 20, True)
            page.paste(photos['nomada_1_' + pose][col].crop(box), (x, y))
    return page


def controls(photos):
    width, height, x0, y0, gap = 420, 288, 135, 129, 8
    page = Image.new('RGB', (x0 + 3 * width + 2 * gap + 24, y0 + 4 * (height + gap) + 56), PAPER)
    draw = ImageDraw.Draw(page)
    label(draw, (24, 16), 'La misma pose en tres complexiones', 30, True)
    for col, (build, name) in enumerate(zip(BUILDS, ('+100', '0', '−100'))):
        x = x0 + col * (width + gap)
        for group, (pose, top) in enumerate([('frente', 10), ('axila', 20)]):
            offset = y0 + group * (2 * (height + gap) + 40)
            label(draw, (x, offset - 32), f'{DETAILS[pose][0]}   ·   {name}', 19, True)
            for row, version in enumerate(VERSIONS):
                y = offset + row * (height + gap)
                if col == 0:
                    label(draw, (24, y + 5), 'v' + version, 18, bool(row))
                photo = photos[f'nomada_{build}_{pose}'][row].crop((16, top, 716, top + 480))
                page.paste(photo.resize((width, height), LANCZOS), (x, y))
    return page


def motion(photos, index):
    page = Image.new('RGB', (1156, 590), PAPER)
    draw = ImageDraw.Draw(page)
    label(draw, (24, 16), 'Al sentarse  ·  Nómada urbano', 28, True)
    label(draw, (24, 57), 'Complexión +100', 17, color=MUTED)
    label(draw, (694, 33), f'Pose sentada   {index * 20} %', 18, True)
    for i in range(len(SEQUENCE)):
        x = 927 + 35 * i
        draw.rounded_rectangle((x, 38, x + 28, 52), 4, fill='#267665' if i <= index else '#c3d1cd')
    for col, version in enumerate(VERSIONS):
        x = 24 + 558 * col
        label(draw, (x, 92), 'v' + version, 20, True)
        photo = photos['nomada_1_' + SEQUENCE[index]][col].crop((0, 20, 726, 614))
        page.paste(photo.resize((550, 450), LANCZOS), (x, 120))
    return page


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('before', 'after', 'out'):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    stats, photos = compare(args.before, args.after)
    out = args.out
    out.mkdir(parents=True, exist_ok=False)
    (out / 'mediciones.json').write_text(json.dumps(stats, indent=2) + '\n')
    details(photos).save(out / 'detalle.webp', lossless=True)
    controls(photos).save(out / 'complexion.webp', lossless=True)
    sequence = [motion(photos, i) for i in range(len(SEQUENCE))]
    sequence[0].save(out / 'sentarse.webp', lossless=True, save_all=True, loop=0,
                     append_images=sequence[1:] + sequence[-2:0:-1],
                     duration=([750] + [200] * (len(sequence) - 2)) * 2)


if __name__ == '__main__':
    main()
