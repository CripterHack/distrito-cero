"""Compara los planos de la manga y reúne las imágenes de WebGL2 sin retocar."""
import argparse
from hashlib import sha256
import json
from math import cos, sin
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

from capturas import MATRIX, PHASES, ROOT, cases
from comparar import difference  # qa/garment-motion-v02041
from compose_player_comparison import label, LANCZOS, MUTED, PAPER

VERSIONS = ('0.20.44', '0.20.45')
PRIOR = ROOT / 'qa/shoulders-v02044/mediciones.json'
# Rectángulos en píxeles de la captura. Se excluyen los bordes derecho e inferior.
BACKGROUND = (615, 12, 648, 38)
FACE = {
    'apuntar': (285, 130, 327, 164),
    'codo': (417, 108, 463, 149),
    'cambio': (320, 77, 360, 127),
    'giro': (347, 94, 386, 139),
}
RESIDENT = (64, 30, 461, 624)
CAST_FACE = (726, 88, 910, 246)
DETAILS = {
    'nomada_1_apuntar': ('Sisa', 'Extremo', (121, 184, 537, 422)),
    'nomada_1_codo': ('Codo', 'Extremo', (234, 268, 650, 506)),
    'nomada_1_cambio': ('Recarga', 'Extremo', (133, 361, 549, 599)),
    'nomada_0_cambio': ('Recarga', 'Neutro', (133, 361, 549, 599)),
    'nomada_-0.65_codo': ('Codo', 'Ligero', (234, 268, 650, 506)),
    'nomada_1_izquierda': ('Costado', 'Giro −0,80', (279, 369, 695, 607)),
    'nomada_1_derecha': ('Costado', 'Giro +0,80', (37, 369, 453, 607)),
}


def pair(paths, frames, size):
    photos = []
    for path, frame in zip(paths, frames):
        assert sha256(path.read_bytes()).hexdigest() == frame['png'], path
        with Image.open(path) as img:
            assert img.size == size
            photos.append(img.convert('RGB'))
    return photos


def measure(photos, box):
    return difference(*(photo.crop(box) for photo in photos))


def compare(folders):
    reports = [json.loads((d / 'capturas.json').read_bytes()) for d in folders]
    old, new = reports
    prior = json.loads(PRIOR.read_bytes())
    assert tuple(r['version'] for r in reports) == VERSIONS
    assert old['html'] == prior['htmlSha256'][VERSIONS[0]]
    assert new['html'] == sha256((ROOT / 'index.html').read_bytes()).hexdigest()
    assert old['env'] == new['env'] and old['env']['drawingBuffer'] == [732, 624]
    assert old['env']['quality'] == 'high'
    expected = dict(cases({'nomada': prior['profiles']['nomada_1']['look']}))
    assert len(expected) == 15 and all(r['frames'].keys() == expected.keys() for r in reports)
    stats = dict(environment=old['env'], htmlSha256={r['version']: r['html'] for r in reports},
                 seed=MATRIX['seed'], time=MATRIX['time'], backgroundBox=BACKGROUND, faceBoxes=FACE,
                 detailBoxes={k: d[-1] for k, d in DETAILS.items()}, profiles={}, frames={})
    photos = {}
    for key, case in expected.items():
        _, build, view = key.split('_')
        frames = [r['frames'][key] for r in reports]
        a, b = frames
        assert a['case'] == b['case'] == case, key
        for field in ('camera', 'palette', 'rootY', 'parts'):
            assert a[field] == b[field], (key, field)
        profile = 'giro' if case['pose'] == 'neck' else build
        assert stats['profiles'].setdefault(profile, case['look']) == case['look']
        assert a['parts'] == prior['profiles']['nomada_1']['parts']
        x, z = (0, 0) if case['sample']['scene'] == 'studio' else (4, 36)
        center = [x, case['height'], z+case['focusZ']]
        assert a['camera']['target'] == center and a['camera']['fov'] == .62
        angle, distance = case['yaw'], case['distance']
        eye = [x+distance*sin(angle), center[1]+case['lift'], center[2]+distance*cos(angle)]
        np.testing.assert_allclose(a['camera']['eye'], eye, rtol=0, atol=1e-10, err_msg=key)
        paths = [d / (key + '.png') for d in folders]
        photos[key] = shots = pair(paths, frames, (732, 624))
        face = 'giro' if profile == 'giro' else 'cambio' if view in PHASES else view
        controls = dict(background=measure(shots, BACKGROUND), face=measure(shots, FACE[face]))
        assert all(check['maxRgb'] == 0 for check in controls.values()), (key, controls)
        result = dict(profile=profile, sample=case['sample'], camera=a['camera'], daylight=case['daylight'],
                      rootY=a['rootY'], paletteSha256=a['palette'], pngSha256=[a['png'], b['png']],
                      controls=controls, **difference(*shots))
        if 'weapon' in case['sample']:
            assert a['equipment'] == b['equipment'], key
            eq = a['equipment']
            assert eq['selected'] == 'rifle' and set(eq['palms']) == {'L', 'R'}
            assert eq['phase'] == ('Recargar' if view in PHASES else 'Apuntar')
            assert eq['magazine']['attachedToHand'] == (view in ('fase1', 'cambio', 'fase3'))
            result['equipment'] = eq
        if key in DETAILS:
            result['detail'] = measure(shots, DETAILS[key][-1])
        stats['frames'][key] = result
    for build in ('1', '0', '-0.65'):
        assert old['frames'][f'nomada_{build}_apuntar']['palette'] == old['frames'][f'nomada_{build}_codo']['palette']
    sequence = [old['frames']['nomada_1_'+p] for p in PHASES]
    assert len({f['palette'] for f in sequence}) == len(sequence)
    assert all(f['camera'] == sequence[0]['camera'] for f in sequence)
    return stats, photos


def compare_cast(stats, folders):
    reports = [json.loads((d / 'reparto.json').read_bytes()) for d in folders]
    old, new = reports
    assert tuple(r['version'] for r in reports) == VERSIONS
    for r in reports:
        assert r['htmlSha256'] == stats['htmlSha256'][r['version']]
        assert r['chromium'] == stats['environment']['browser']
    assert old['environment'] == new['environment']
    assert old['stage'] == new['stage']
    reference = old['frames']['frente']
    assert reference['geometry']['resident'] == ['marketPed0']
    assert 'playerOutfit_jacket' in reference['geometry']['player']
    assert reference['shaderPrograms']['resident'] == reference['shaderPrograms']['player']
    assert reference['look'] == stats['profiles']['giro']
    cast = stats['cast'] = dict(environment=old['environment'], residentBox=RESIDENT, faceBox=CAST_FACE, frames={},
                                **{k: v for k, v in reference.items() if k != 'png'})
    photos = {}
    for name in ('frente', 'giro'):
        frames = [r['frames'][name] for r in reports]
        assert all(frame[k] == reference[k] for k in reference if k != 'png' for frame in frames)
        photos[name] = shots = pair([d / (name + '.png') for d in folders], frames, (1080, 624))
        resident = measure(shots, RESIDENT)
        assert resident['maxRgb'] == 0
        cast['frames'][name] = dict(pngSha256=[f['png'] for f in frames], resident=resident,
                                    face=measure(shots, CAST_FACE), **difference(*shots))
    cast['headTurn'] = {}
    for version, poses in zip(VERSIONS, zip(photos['frente'], photos['giro'])):
        assert measure(poses, RESIDENT)['maxRgb'] == 0
        turn = measure(poses, CAST_FACE)
        assert turn['pixelsOver8'] > 0
        cast['headTurn'][version] = turn
    return photos['giro'][1]


def details(photos):
    w, h, gap, x0, y0 = 416, 238, 8, 151, 113
    page = Image.new('RGB', (x0+2*w+gap+22, y0+len(DETAILS)*(h+gap)+14), PAPER)
    draw = ImageDraw.Draw(page)
    label(draw, (22, 16), 'Cazadora urbana   /   Sisa, codo y costado', 29, True)
    for col, version in enumerate(VERSIONS):
        x = x0+col*(w+gap)
        label(draw, (x, y0-37), 'v'+version, 20, True)
        for row, (key, (caption, profile, box)) in enumerate(DETAILS.items()):
            y = y0+row*(h+gap)
            if not col:
                label(draw, (22, y+5), caption, 18, True)
                label(draw, (22, y+36), profile, 17, color=MUTED)
            crop = photos[key][col].crop(box)
            assert crop.size == (w, h)
            page.paste(crop, (x, y))
    return page


def overview(photos):
    w, h, gap, x0, y0 = 396, 338, 8, 118, 124
    page = Image.new('RGB', (x0+3*w+2*gap+22, y0+2*h+gap+22), PAPER)
    draw = ImageDraw.Draw(page)
    label(draw, (22, 16), 'Nómada   /   Cazadora en movimiento', 30, True)
    for col, (view, caption) in enumerate([('apuntar', 'Apuntar · lado izquierdo'),
                                           ('codo', 'Apuntar · lado derecho'), ('cambio', 'Recargar · 52 %')]):
        x = x0+col*(w+gap)
        label(draw, (x, y0-36), caption, 19, True)
        for row, version in enumerate(VERSIONS):
            y = y0+row*(h+gap)
            if not col:
                label(draw, (18, y+7), 'v'+version, 18, bool(row))
            page.paste(photos['nomada_1_'+view][row].resize((w, h), LANCZOS), (x, y))
    return page


def motion(photos, view):
    page = Image.new('RGB', (1154, 596), PAPER)
    draw = ImageDraw.Draw(page)
    label(draw, (22, 16), 'Pliegues de la manga durante la recarga', 29, True)
    label(draw, (22, 58), 'Perfil extremo   /   Complexión +100   /   Calle', 17, color=MUTED)
    label(draw, (817, 28), f'{PHASES[view]:.0%}', 22, True)
    for k, name in enumerate(PHASES):
        x = 924+42*k
        draw.rounded_rectangle((x, 34, x+32, 50), 4, fill='#267665' if name == view else '#c3d1cd')
    for col, version in enumerate(VERSIONS):
        x = 22+560*col
        label(draw, (x, 90), 'v'+version, 20, True)
        crop = photos['nomada_1_'+view][col].crop((3, 3, 729, 603))
        page.paste(crop.resize((550, 455), LANCZOS), (x, 119))
    return page


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('before', 'after', 'cast_before', 'cast_after', 'out'):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    stats, photos = compare((args.before, args.after))
    cast = compare_cast(stats, (args.cast_before, args.cast_after))
    args.out.mkdir(parents=True, exist_ok=False)
    (args.out / 'mediciones.json').write_text(json.dumps(stats, indent=2)+'\n')
    details(photos).save(args.out / 'detalle.webp', lossless=True)
    overview(photos).save(args.out / 'calle.webp', lossless=True)
    cast.save(args.out / 'reparto.webp', lossless=True)
    frames = [motion(photos, view) for view in PHASES]
    frames[0].save(args.out / 'recarga.webp', lossless=True, save_all=True,
                   loop=0, append_images=frames[1:], duration=350)


if __name__ == '__main__':
    main()
