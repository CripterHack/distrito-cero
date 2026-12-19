"""Compara las mismas posturas de conducción y carrera en dos versiones del juego."""
import argparse
import json
from hashlib import sha256
from math import sin, cos
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

from planos import ANGLES, BUILDS, ROOT, SEQUENCE, STRIDE, cases
from comparar import difference  # qa/garment-motion-v02041
from compose_player_comparison import label, LANCZOS, MUTED, PAPER

VERSIONS = ('0.20.42', '0.20.43')
HISTORY = ROOT / 'qa/urban-fit-v02042/mediciones.json'
# Las coordenadas se miden sobre los búferes originales de 732 × 624.
DETAILS = {
    'nomada_-1_izquierda': ('Izquierda', '−100', (24, 125, 624, 389)),
    'nomada_-1_derecha': ('Derecha', '−100', (102, 125, 702, 389)),
    'nomada_1_libre': ('Sin volante', '+100', (66, 15, 666, 279)),
    'nomada_0.2_cadera': ('Cadera', '+20', (66, 78, 666, 342)),
    'aurora_1_run': ('Carrera', '+100', (60, 126, 660, 390)),
    'aurora_-1_crouch': ('Cuclillas', '−100', (60, 227, 660, 491)),
    'aurora_1_paso1': ('Tobillo der.', '+100', (134, 420, 334, 508)),
    'aurora_1_paso5': ('Tobillo izq.', '+100', (398, 420, 598, 508)),
}
BACKGROUND = {'default': (8, 8, 20, 20), 'cadera': (700, 586, 722, 612)}
PORTRAIT = (307, 14, 425, 199)
ANKLE = {'paso1': (220, 448, 248, 476), 'paso5': (484, 448, 512, 476)}


def ankle_edge(image, box):
    """Salto máximo entre dos filas contiguas en el bajo del pantalón."""
    luma = np.asarray(image.crop(box)) @ [.2126, .7152, .0722]
    return round(float(np.max(np.abs(np.diff(luma.mean(axis=1))))), 5)


def compare(before, after):
    reports = [json.loads((d / 'capturas.json').read_bytes()) for d in (before, after)]
    old, new = reports
    previous = json.loads(HISTORY.read_bytes())
    assert [r['version'] for r in reports] == list(VERSIONS)
    assert old['html'] == previous['htmlSha256'][VERSIONS[0]]
    assert new['html'] == sha256((ROOT / 'index.html').read_bytes()).hexdigest()
    assert old['env'] == new['env'] and old['env']['drawingBuffer'] == [732, 624]
    profiles = json.loads((ROOT / 'qa/garment-motion-v02041/mediciones.json').read_bytes())['profiles']
    expected = dict(cases({p: profiles[p + '_1']['look'] for p in ('nomada', 'aurora')}))
    assert len(expected) == 58 and all(r['frames'].keys() == expected.keys() for r in reports)
    stats = dict(environment=old['env'], htmlSha256={r['version']: r['html'] for r in reports},
                 backgroundBoxes=BACKGROUND, detailBoxes={p: d[-1] for p, d in DETAILS.items()},
                 portraitBox=PORTRAIT, ankleBoxes=ANKLE, profiles={}, poses={}, frames={})
    photos = {}
    for key, case in expected.items():
        profile, build, pose = key.split('_')
        a, b = (r['frames'][key] for r in reports)
        assert a['case'] == b['case'] == case, key
        assert a['parts'] == b['parts'] == profiles[profile + '_1']['parts'], key
        for attr in ('camera', 'palette', 'rootY'):
            assert a[attr] == b[attr], (key, attr)
        distance, yaw = case['distance'], case['yaw']
        eye = [distance * sin(yaw), case['height'] + case['lift'], case['focusZ'] + distance * cos(yaw)]
        assert a['camera']['target'] == [0, case['height'], case['focusZ']] and a['camera']['fov'] == .62, key
        np.testing.assert_allclose(a['camera']['eye'], eye, rtol=0, atol=1e-10, err_msg=key)
        params = dict(time=case['time'], daylight=case['daylight'], actor=case['sample']['actor'],
                      camera=a['camera'], rootY=a['rootY'], paletteSha256=a['palette'])
        if case['steerAngle'] is not None:
            assert a['rootY'] == -.29 and a['hands'] == b['hands'] and a['errorMm'] == b['errorMm'], key
            assert set(a['hands']) == set(a['errorMm']) == {'L', 'R'} and max(a['errorMm'].values()) < .005, key
            params.update(steerAngle=case['steerAngle'], hands=a['hands'], errorMm=a['errorMm'])
        if pose in ('libre', 'axila'):
            prior = previous['frames'][f'nomada_{build}_' + ('frente' if pose == 'libre' else pose)]
            assert a['png'] == prior['pngSha256'][1], key
        assert stats['poses'].setdefault(pose, params) == params, key
        look = dict(look=case['look'], parts=a['parts'])
        assert stats['profiles'].setdefault(f'{profile}_{build}', look) == look
        pair = []
        for folder, frame in ((before, a), (after, b)):
            path = folder / (key + '.png')
            assert sha256(path.read_bytes()).hexdigest() == frame['png'], path
            with Image.open(path) as image:
                assert image.size == (732, 624), path
                pair.append(image.convert('RGB'))
        photos[key] = pair
        background = BACKGROUND.get(pose, BACKGROUND['default'])
        assert difference(*(im.crop(background) for im in pair))['maxRgb'] == 0, key
        frame = dict(pngSha256=[a['png'], b['png']], **difference(*pair))
        if pose in SEQUENCE:
            frame['portrait'] = difference(*(im.crop(PORTRAIT) for im in pair))
            assert frame['portrait']['maxRgb'] == 0, key
        if key in DETAILS:
            box = DETAILS[key][-1]
            frame['detail'] = difference(*(im.crop(box) for im in pair))
        if pose in ANKLE:
            jumps = [ankle_edge(im, ANKLE[pose]) for im in pair]
            assert jumps[1] < jumps[0], (key, jumps)
            frame['ankleRowJump'] = jumps
        stats['frames'][key] = frame
    for group in (SEQUENCE, STRIDE):
        sequence = [stats['poses'][pose] for pose in group]
        assert len({p['paletteSha256'] for p in sequence}) == len(group)
        assert all(p['camera'] == sequence[0]['camera'] for p in sequence)
    for pose, ref in [('izquierda', 'giro0'), ('derecha', 'giro6'), ('axila', 'libre'), ('cadera', 'libre')]:
        assert stats['poses'][pose]['paletteSha256'] == stats['poses'][ref]['paletteSha256']
    return stats, photos


def details(photos):
    width, height, x0, y0, gap = 600, 264, 168, 118, 10
    page = Image.new('RGB', (x0 + 2 * width + gap + 24, y0 + len(DETAILS) * (height + gap) + 14), PAPER)
    draw = ImageDraw.Draw(page)
    label(draw, (24, 15), 'Nómada al volante y sentado    /    Aurora en carrera y cuclillas', 30, True)
    for col, version in enumerate(VERSIONS):
        x = x0 + col * (width + gap)
        label(draw, (x, 78), 'v' + version, 21, True)
        for row, (key, (caption, build, box)) in enumerate(DETAILS.items()):
            y = y0 + row * (height + gap)
            if col == 0:
                label(draw, (24, y + 5), caption, 20, True)
                label(draw, (24, y + 37), 'Complexión', 16, color=MUTED)
                label(draw, (24, y + 60), build, 19, color=MUTED)
            crop = photos[key][col].crop(box)
            if crop.size == (200, 88):
                crop = crop.resize((width, height), Image.Resampling.NEAREST)
                if col == 0:
                    label(draw, (24, y + 94), 'Ampliación ×3', 15, color=MUTED)
            assert crop.size == (width, height)
            page.paste(crop, (x, y))
    return page


def controls(photos):
    width, height, x0, y0, gap = 420, 288, 135, 129, 8
    page = Image.new('RGB', (x0 + 3 * width + 2 * gap + 24, y0 + 4 * (height + gap) + 56), PAPER)
    draw = ImageDraw.Draw(page)
    label(draw, (24, 16), 'Giro del volante en tres complexiones', 30, True)
    for col, (build, name) in enumerate(zip(BUILDS, ('+100', '0', '−100'))):
        x = x0 + col * (width + gap)
        for group, (pose, caption) in enumerate([('giro0', 'Mano izquierda arriba'), ('giro6', 'Mano derecha arriba')]):
            offset = y0 + group * (2 * (height + gap) + 40)
            label(draw, (x, offset - 32), f'{caption}   ·   {name}', 19, True)
            for row, version in enumerate(VERSIONS):
                y = offset + row * (height + gap)
                if col == 0:
                    label(draw, (24, y + 5), 'v' + version, 18, bool(row))
                photo = photos[f'nomada_{build}_{pose}'][row].crop((16, 4, 716, 484))
                page.paste(photo.resize((width, height), LANCZOS), (x, y))
    return page


def motion(photos, group, index):
    page = Image.new('RGB', (1156, 590), PAPER)
    draw = ImageDraw.Draw(page)
    if group == SEQUENCE:
        key, title = 'nomada_-1_', 'Al volante  ·  Nómada urbano'
        info = 'Complexión −100    /    Objetivos de muñeca del habitáculo'
        step = 'Dirección  ' + f'{ANGLES[index]:+.2f}'.replace('.', ',').replace('-', '−')
    else:
        key, title = 'aurora_1_', 'En carrera  ·  Aurora entallado'
        info = 'Complexión +100    /    Pantalón Piedra'
        step = f'Fase  {index + 1} de {len(group)}'
    label(draw, (24, 16), title, 28, True)
    label(draw, (24, 57), info, 17, color=MUTED)
    label(draw, (665, 33), step, 18, True)
    for i in range(len(group)):
        x = 866 + 33 * i
        draw.rounded_rectangle((x, 38, x + 26, 52), 4, fill='#267665' if i == index else '#c3d1cd')
    for col, version in enumerate(VERSIONS):
        x = 24 + 558 * col
        label(draw, (x, 92), 'v' + version, 20, True)
        top = 4 if group == SEQUENCE else 20
        photo = photos[key + group[index]][col].crop((3, top, 729, top + 594))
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
    for group, dest in [(SEQUENCE, 'volante.webp'), (STRIDE, 'zancada.webp')]:
        sequence = [motion(photos, group, i) for i in range(len(group))]
        duration = [190] * len(group)
        if group == SEQUENCE:
            sequence.extend(sequence[-2:0:-1])
            duration = ([650] + [210] * (len(group) - 2)) * 2
        sequence[0].save(out / dest, lossless=True, save_all=True, loop=0,
                         append_images=sequence[1:], duration=duration)


if __name__ == '__main__':
    main()
