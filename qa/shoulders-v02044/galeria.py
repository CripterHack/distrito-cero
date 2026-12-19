"""Comprueba los pares WebGL2 y monta los planos de inspección de la cazadora."""
import argparse
from hashlib import sha256
import json
from math import cos, sin
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

from capturas import BUILDS, MATRIX, ROOT, STRIDE, cases
from comparar import difference  # qa/garment-motion-v02041
from compose_player_comparison import label, LANCZOS, MUTED, PAPER

VERSIONS = ('0.20.43', '0.20.44')
PRIOR = ROOT / 'qa/steering-fit-v02043/mediciones.json'
# Rectángulos en píxeles del búfer original. Extremos superiores excluidos.
BACKGROUND = (8, 8, 32, 32)
HEAD_BOXES = {
    'default': (322, 74, 408, 148),
    'perfil': (350, 74, 415, 148),
    'dorso': (301, 74, 380, 148),
    'giro': (402, 74, 475, 148),
    'paso': (408, 80, 474, 144),
}
PATCHES = [(213, 272, 261, 312), (471, 272, 519, 312)]
BAND = (260, 317)
COLLAR = (390, 190, 490, 280)
DETAILS = {
    'nomada_1_lateral': ('Luz lateral', '+100', (24, 181, 464, 435)),
    'nomada_1_tres': ('Tres cuartos', '+100', (268, 187, 708, 441)),
    'nomada_0_dorso': ('Espalda', '0', (40, 176, 480, 430)),
    'nomada_-1_perfil': ('Perfil', '−100', (177, 169, 617, 423)),
    'nomada_1_libre': ('Sentado', '+100', (256, 164, 696, 418)),
    'nomada_-1_giro': ('Al volante', '−100', (252, 162, 692, 416)),
}


def apparent_width(photo, threshold):
    """Extremos del tejido azul en el plano frontal de estudio."""
    r, g, _ = np.asarray(photo, dtype='i2')[slice(*BAND)].transpose(2, 0, 1)
    cloth = (g >= threshold) & (g-r > 12)
    # Exigir dos píxeles consecutivos para excluir puntos de ruido aislados.
    x = np.nonzero(cloth[:, :-1] & cloth[:, 1:])[1]
    left, right = int(x.min()), int(x.max())+1
    assert 60 < left < 240 and 492 < right < 672
    return dict(left=left, right=right, span=right-left+1)


def collar_top(photo, threshold):
    """Primera fila con tejido del cuello en la vista de perfil."""
    r, g, _ = np.asarray(photo.crop(COLLAR), dtype='i2').transpose(2, 0, 1)
    cloth = (g >= 66) & (g-r > threshold)
    y = np.nonzero(cloth[:, :-1] & cloth[:, 1:])[0]
    top = int(y.min()) + COLLAR[1]
    assert COLLAR[1] < top < COLLAR[3]-1
    return top


def highlights(photo, box):
    y = np.asarray(photo.crop(box)) @ [.2126, .7152, .0722]
    slope = np.hypot(*np.gradient(y))
    return dict(p95Luma=round(float(np.percentile(y, 95)), 3),
                p95Gradient=round(float(np.percentile(slope, 95)), 3))


def compare(before, after):
    reports = [json.loads((folder / 'capturas.json').read_bytes()) for folder in (before, after)]
    old, new = reports
    ref = json.loads(PRIOR.read_bytes())
    assert [r['version'] for r in reports] == list(VERSIONS)
    assert old['html'] == ref['htmlSha256'][VERSIONS[0]]
    assert new['html'] == sha256((ROOT / 'index.html').read_bytes()).hexdigest()
    assert old['env'] == new['env'] and old['env']['drawingBuffer'] == [732, 624]
    assert old['env']['quality'] == 'high'
    expected = dict(cases({'nomada': ref['profiles']['nomada_1']['look']}))
    assert len(expected) == 36 and all(r['frames'].keys() == expected.keys() for r in reports)
    stats = dict(environment=old['env'], htmlSha256={r['version']: r['html'] for r in reports},
                 seed=MATRIX['seed'], backgroundBox=BACKGROUND, headBoxes=HEAD_BOXES, frontBand=BAND,
                 patchBoxes=PATCHES, collarBox=COLLAR, detailBoxes={k: d[-1] for k, d in DETAILS.items()},
                 profiles={}, poses={}, frames={})
    photos = {}
    for key, case in expected.items():
        profile, build, pose = key.split('_')
        a, b = (r['frames'][key] for r in reports)
        assert a['case'] == b['case'] == case
        look = dict(look=case['look'], parts=a['parts'])
        assert a['parts'] == b['parts'] and look == ref['profiles'][f'{profile}_{build}']
        stats['profiles'][f'{profile}_{build}'] = look
        for field in ('camera', 'palette', 'rootY'):
            assert a[field] == b[field], (key, field)
        scene = case['sample']['scene']
        x, z = (0, 0) if scene == 'studio' else (4, 36)
        center = [x, case['height'], z+case['focusZ']]
        assert a['camera']['target'] == center and a['camera']['fov'] == .62
        angle, distance = case['yaw'], case['distance']
        eye = [x+distance*sin(angle), center[1]+case['lift'], center[2]+distance*cos(angle)]
        np.testing.assert_allclose(a['camera']['eye'], eye, rtol=0, atol=1e-10, err_msg=key)
        params = dict(time=case['time'], light=case['light'], daylight=case['daylight'], scene=scene,
                      actor=case['sample']['actor'], camera=a['camera'], rootY=a['rootY'], paletteSha256=a['palette'])
        if pose == 'giro':
            assert a['hands'] == b['hands'] and a['errorMm'] == b['errorMm']
            assert set(a['hands']) == set(a['errorMm']) == {'L', 'R'} and max(a['errorMm'].values()) < .005
            params.update(steerAngle=case['steerAngle'], hands=a['hands'], errorMm=a['errorMm'])
        assert stats['poses'].setdefault(pose, params) == params, key
        pair = []
        for folder, frame in ((before, a), (after, b)):
            path = folder / (key + '.png')
            assert sha256(path.read_bytes()).hexdigest() == frame['png'], path
            with Image.open(path) as photo:
                assert photo.size == (732, 624)
                pair.append(photo.convert('RGB'))
        photos[key] = pair
        result = dict(pngSha256=[a['png'], b['png']], **difference(*pair))
        head = HEAD_BOXES.get('paso' if pose in STRIDE else pose, HEAD_BOXES['default'])
        for box in (BACKGROUND, head):
            assert difference(*(im.crop(box) for im in pair))['maxRgb'] == 0, (key, box)
        if key in DETAILS:
            result['detail'] = difference(*(im.crop(DETAILS[key][-1]) for im in pair))
        if pose == 'frente':
            result['spanByThreshold'] = {str(t): [apparent_width(im, t) for im in pair] for t in (52, 56, 60, 64)}
            result['patches'] = [[highlights(im, box) for box in PATCHES] for im in pair]
        if pose == 'perfil':
            result['collarTopByThreshold'] = {str(t): [collar_top(im, t) for im in pair] for t in (30, 34, 38, 42)}
        stats['frames'][key] = result
    poses = stats['poses']
    for pose, prior in [('libre', 'libre'), ('giro', 'giro6')]:
        assert poses[pose]['paletteSha256'] == ref['poses'][prior]['paletteSha256']
    # La calle usa anclajes de suelo. El estudio se anima en el origen.
    for group in (('tres', 'dorso', 'lateral'), ('frente', 'perfil')):
        assert len({poses[p]['paletteSha256'] for p in group}) == 1
    assert len({poses[p]['paletteSha256'] for p in STRIDE}) == len(STRIDE)
    assert all(poses[p]['camera'] == poses[STRIDE[0]]['camera'] for p in STRIDE)
    return stats, photos


def details(photos):
    width, height, gap, x0, y0 = 440, 254, 8, 159, 118
    page = Image.new('RGB', (x0+2*width+gap+22, y0+len(DETAILS)*(height+gap)+14), PAPER)
    draw = ImageDraw.Draw(page)
    label(draw, (22, 16), 'Nómada   /   Del cuello a la manga', 30, True)
    for col, version in enumerate(VERSIONS):
        x = x0+col*(width+gap)
        label(draw, (x, y0-37), 'v'+version, 20, True)
        for row, (key, (caption, build, box)) in enumerate(DETAILS.items()):
            y = y0+row*(height+gap)
            if not col:
                label(draw, (22, y+5), caption, 18, True)
                label(draw, (22, y+41), 'Complexión', 16, color=MUTED)
                label(draw, (22, y+66), build, 19, color=MUTED)
            crop = photos[key][col].crop(box)
            assert crop.size == (width, height)
            page.paste(crop, (x, y))
    return page


def overview(photos, controls):
    width, height, gap, x0, y0 = 396, 338, 8, 118, 124
    page = Image.new('RGB', (x0+3*width+2*gap+22, y0+2*height+gap+22), PAPER)
    draw = ImageDraw.Draw(page)
    if controls:
        title = 'La silueta de frente   /   Tres complexiones'
        keys = [f'nomada_{b}_frente' for b in BUILDS]
        captions = ['+100', '0', '−100']
    else:
        title = 'Cazadora urbana   /   En la calle con complexión +100'
        keys = [f'nomada_1_{pose}' for pose in ('tres', 'lateral', 'dorso')]
        captions = ['Tres cuartos', 'Luz lateral', 'Espalda']
    label(draw, (22, 16), title, 30, True)
    for col, (key, caption) in enumerate(zip(keys, captions)):
        x = x0+col*(width+gap)
        label(draw, (x, y0-36), caption, 20, True)
        for row, version in enumerate(VERSIONS):
            y = y0+row*(height+gap)
            if not col:
                label(draw, (18, y+7), 'v'+version, 18, bool(row))
            page.paste(photos[key][row].resize((width, height), LANCZOS), (x, y))
    return page


def stride(photos, i):
    page = Image.new('RGB', (1154, 596), PAPER)
    draw = ImageDraw.Draw(page)
    label(draw, (22, 16), 'La manga en carrera', 29, True)
    label(draw, (22, 58), 'Calle   /   Complexión +100   /   Vista posterior', 17, color=MUTED)
    label(draw, (785, 31), f'Fase {i+1} de {len(STRIDE)}', 18, True)
    for k in range(len(STRIDE)):
        x = 941+39*k
        draw.rounded_rectangle((x, 35, x+32, 51), 4, fill='#267665' if k == i else '#c3d1cd')
    for col, version in enumerate(VERSIONS):
        x = 22+560*col
        label(draw, (x, 90), 'v'+version, 20, True)
        # Las dos versiones conservan los mismos 726 × 600 píxeles de entrada.
        photo = photos['nomada_1_'+STRIDE[i]][col].crop((3, 3, 729, 603))
        page.paste(photo.resize((550, 455), LANCZOS), (x, 119))
    return page


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('before', 'after', 'out'):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    stats, photos = compare(args.before, args.after)
    out = args.out
    out.mkdir(parents=True, exist_ok=False)
    (out / 'mediciones.json').write_text(json.dumps(stats, indent=2)+'\n')
    details(photos).save(out / 'detalle.webp', lossless=True)
    overview(photos, False).save(out / 'calle.webp', lossless=True)
    overview(photos, True).save(out / 'complexion.webp', lossless=True)
    frames = [stride(photos, i) for i in range(len(STRIDE))]
    frames[0].save(out / 'carrera.webp', lossless=True, save_all=True,
                   loop=0, append_images=frames[1:], duration=240)


if __name__ == '__main__':
    main()
