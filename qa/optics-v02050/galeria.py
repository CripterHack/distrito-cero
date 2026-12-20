"""Cotejo de las paletas, cámaras y contactos de las dos compilaciones."""
from argparse import ArgumentParser
from copy import deepcopy
import json
from math import exp, isclose
from pathlib import Path
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from capturar import ROOT, TICKS, cases, tomas
sys.path.insert(0, str(ROOT / 'qa/optics-v02049'))
import comparar as reference

VERSIONS = ('0.20.49', '0.20.50')
PAPER, INK, MUTED, LINE = '#10181c', '#fcfaf5', '#b9c8cb', '#385054'
LIME, AMBER = '#94e4c5', '#ffc687'
PROFILES = {'nomada': 'Nómada   /   Urbano', 'aurora': 'Aurora   /   Entallado'}
TITLES = {'agarre': 'Agarre a tres cuartos', 'perfil': 'En cuclillas con mirada baja'}
DIGITS = {'thumb': 'Pulgar', 'index': 'Índice', 'middle': 'Medio', 'ring': 'Anular', 'little': 'Meñique'}


def check(frame, case):
    assert frame['case'] == case
    tick = case['sample']['tick'] or 0
    assert isclose(frame['aim'], case['sample']['aim'] * exp(-.1*tick), abs_tol=1e-10)
    assert isclose(frame['time'], case['time'] + tick/60, abs_tol=1e-10)
    # El verificador original recibe el peso de la pose. Al soltar los prismáticos
    # partimos de 1 y el controlador actualiza el valor en cada paso de simulación.
    rendered = deepcopy(case)
    rendered['sample']['aim'] = frame['aim']
    rig = reference.verify(dict(frame, case=rendered), rendered)
    axes = np.array(frame['prop']['axes'])
    np.testing.assert_allclose(axes @ axes.T, np.eye(3), atol=1e-9)
    for palm in frame['equipment']['palms'].values():
        expected = frame['prop']['origin'] + np.array(palm['local']) @ axes
        np.testing.assert_allclose(expected, [palm[k] for k in 'xyz'], rtol=0, atol=1e-8)
    return rig


def release_angle(frames, side):
    # Cambio de orientación entre dos pasos consecutivos del mismo hueso.
    first, second = frames['paso0'], frames['paso1']
    key = 'hand' + side
    i = list(dict(first['rig'])).index(key)
    a, b = [np.asarray(f['bones']).reshape(49, 4, 4)[i, :3, :3] for f in (first, second)]
    cosine = (np.trace(a.T @ b)-1)/2
    return round(float(np.degrees(np.arccos(np.clip(cosine, -1, 1)))), 3)


def compare(folders):
    prior = json.loads((ROOT / 'qa/optics-v02049/mediciones.json').read_bytes())
    expected = dict(cases(prior['profiles']))
    files = [p/'capturas.json' for p in folders]
    reports = [json.loads(p.read_bytes()) for p in files]
    before, after = reports
    assert tuple(r['version'] for r in reports) == VERSIONS
    assert before['html'] == prior['htmlSha256'][VERSIONS[0]]
    assert after['html'] == reference.digest(ROOT/'index.html')
    assert before['env'] == after['env'] and before['env']['quality'] == 'high'
    assert before['env']['version'].startswith('WebGL 2.0')
    assert tuple(before['env']['drawingBuffer']) == tomas.SIZE
    assert len(expected) == 4+len(TICKS) and all(r['frames'].keys() == expected.keys() for r in reports)
    contact = [json.loads(subprocess.check_output([
        'node', Path(__file__).with_name('contacto.cjs'), f.resolve()
    ], cwd=ROOT)) for f in files]
    stats = dict(environment=before['env'], seed=tomas.MATRIX['seed'],
                 htmlSha256={r['version']: r['html'] for r in reports},
                 profiles=prior['profiles'], pigmentSha256=prior['pigmentSha256'],
                 controlBox=reference.CONTROL, frames={})
    assert contact[0]['nomada_perfil']['L']['minMm'] < -8
    assert contact[0]['nomada_agarre']['L']['tipMm']['ring'] > 30
    stats['firstStepHandDegrees'] = {side: [release_angle(r['frames'], side) for r in reports]
                                     for side in 'LR'}
    photos = {}
    for key, case in expected.items():
        a, b = frames = [r['frames'][key] for r in reports]
        rigs = [check(f, case) for f in frames]
        assert a['pigment'] == b['pigment'] == prior['pigmentSha256']
        for field in ('time', 'aim', 'camera', 'skin', 'rootY', 'appearance', 'parts', 'rig'):
            assert a[field] == b[field], (key, field)
        changed = [name for name in rigs[0] if not np.array_equal(rigs[0][name], rigs[1][name])]
        assert {'handL', 'handR'} <= set(changed), key
        assert not set(changed).intersection(['head', 'neck', 'pelvis', 'thighL', 'shinL', 'footL',
                                              'thighR', 'shinR', 'footR']), (key, changed)
        for side in 'LR':
            hand = contact[1][key][side]
            assert hand['inside'] == hand['axial'] == hand['maxOverhangMm'] == 0, (key, side, hand)
            assert set(hand['tipMm']) == set(DIGITS)
            assert all(0 <= gap < 2 for gap in hand['tipMm'].values()), (key, side, hand)
        bind = dict(a['rig'])
        angles = {side: [reference.angle(rig, bind, side) for rig in rigs] for side in 'LR'}
        errors = {side: [reference.contact_error(f, rig, side) for f, rig in zip(frames, rigs)] for side in 'LR'}
        if case['sample']['tick'] is None:
            name = key.split('_')[0]
            old_key = name + ('_perfil' if key.endswith('agarre') else '_abajo')
            assert a['palette'] == prior['frames'][old_key]['paletteSha256'][1]
        photos[key] = pair = []
        for folder, frame in zip(folders, frames):
            path = folder/(key+'.png')
            assert reference.digest(path) == frame['png']
            with Image.open(path) as image:
                assert image.size == tomas.SIZE
                pair.append(image.convert('RGB'))
        delta = np.abs(np.asarray(pair[1], dtype='i2')-np.asarray(pair[0], dtype='i2')).max(axis=2)
        x, y, r, bottom = reference.CONTROL
        assert not delta[y:bottom, x:r].any() and np.any(delta > 8), key
        sample = case['sample']
        stats['frames'][key] = dict(camera=a['camera'], rootY=a['rootY'], time=a['time'],
            selected=a['equipment']['selected'], phase=a['equipment']['phase'],
            aimWeight=a['aim'], tick=sample['tick'], pitch=sample['pitch'], crouch=sample['actor']['crouch'],
            paletteSha256=[f['palette'] for f in frames], pngSha256=[f['png'] for f in frames],
            changedBones=changed, bendDegrees=angles, palmErrorMm=errors,
            contact=[report[key] for report in contact],
            controlMaxRgb=int(delta[y:bottom, x:r].max()),
            pixelsOver8=int(np.count_nonzero(delta > 8)))
    seq = [stats['frames'][f'paso{tick}'] for tick in TICKS]
    assert all(row['camera'] == seq[0]['camera'] for row in seq)
    for i in range(2):
        assert len({row['paletteSha256'][i] for row in seq}) == len(seq)
    return stats, photos


def label(draw, x, y, text, size=18, bold=False, color=INK, anchor='la'):
    font = ImageFont.truetype('DejaVuSans-Bold.ttf' if bold else 'DejaVuSans.ttf', size)
    box = draw.textbbox((x, y), text, font, anchor=anchor)
    assert box[0] >= 0 and box[1] >= 0 and box[2] <= draw.im.size[0] and box[3] <= draw.im.size[1]
    draw.text((x, y), text, fill=color, font=font, anchor=anchor)


def number(value):
    return f'{value:.1f}'.replace('.', ',').replace('-', '−') if abs(value) >= .05 else '0,0'


def sheet(photos, stats, *, view=None, tick=None):
    motion = tick is not None
    w, h = (550, 460) if motion else tomas.SIZE
    pad, gap = 24, 14
    width = 2*pad+2*w+gap
    right = width-pad
    keys = [f'paso{tick}'] if motion else [name+'_'+view for name in PROFILES]
    head = 124 if motion else 167
    row = h + (61 if motion else 116)
    page = Image.new('RGB', (width, head+len(keys)*row+4), PAPER)
    draw = ImageDraw.Draw(page)
    weight = number(100*stats['frames'][keys[0]]['aimWeight'])
    label(draw, pad, 14, 'DISTRITO CERO    /    PRISMÁTICOS', 16, True, MUTED)
    label(draw, right, 14, 'Apuntado    '+weight+' %', 18, True, MUTED, 'ra')
    title = 'Al soltar los prismáticos' if motion else TITLES[view]
    label(draw, pad, 41, title, 28 if motion else 32, True)
    if motion:
        label(draw, right, 46, f'Paso {tick} de {TICKS[-1]}    /    60 Hz', 18, False, MUTED, 'ra')
    else:
        label(draw, pad, 90, 'Mano izquierda   ·   Distancia mínima de cada yema al tubo en mm   ·   Valores negativos dentro del volumen',
              18, color=MUTED)
    for i, version in enumerate(VERSIONS):
        x = pad + i*(w+gap)
        color = [AMBER, LIME][i]
        draw.rectangle((x, head-38, x+w-1, head-36), fill=color)
        label(draw, x, head-32, ['Antes', 'Después'][i]+'    /    v'+version, 19, True, color)
        for index, key in enumerate(keys):
            y = head + index*row
            tile = photos[key][i]
            if motion:
                tile = tile.resize((w, h), Image.Resampling.LANCZOS)
            page.paste(tile, (x, y))
            if not motion:
                name = key.split('_')[0]
                points = stats['frames'][key]['contact'][i]['L']['tipMm']
                for col, (digit, caption) in enumerate(DIGITS.items()):
                    center = x + round((col+.5)*w/len(DIGITS))
                    label(draw, center, y+h+12, caption, 17, False, MUTED, 'ma')
                    label(draw, center, y+h+37, number(points[digit]), 23, True, color, 'ma')
                if index == 0:
                    label(draw, x+w, head-30, PROFILES[name], 17, True, MUTED, 'ra')
                else:
                    draw.line((x, y-34, x+w-1, y-34), fill=LINE, width=1)
                    label(draw, x+w, y-29, PROFILES[name], 17, True, MUTED, 'ra')
    if motion:
        y = head+h
        label(draw, pad, y+18, 'Nómada   /   Urbano', 17, True, MUTED)
        x = pad+222
        draw.rectangle((x, y+28, right-1, y+31), fill=LINE)
        here = x+round((right-x-1)*tick/TICKS[-1])
        draw.rectangle((x, y+28, here, y+31), fill=LIME)
        for step in TICKS:
            spot = x+round((right-x-1)*step/TICKS[-1])
            radius = 6 if step == tick else 3
            draw.ellipse((spot-radius, y+29-radius, spot+radius, y+29+radius),
                         fill=LIME if step <= tick else MUTED)
    return page


def main():
    parser = ArgumentParser(description=__doc__)
    for arg in ('before', 'after', 'out'):
        parser.add_argument(arg, type=Path)
    args = parser.parse_args()
    stats, photos = compare((args.before, args.after))
    args.out.mkdir(parents=True, exist_ok=False)
    for view in TITLES:
        reference.save(args.out/(view+'.webp'), [sheet(photos, stats, view=view)])
    pages = [sheet(photos, stats, tick=tick) for tick in TICKS]
    # 100 ms por cada paso real de 1/60 s, con pausas para inspeccionar los extremos.
    durations = [(b-a)*100 for a, b in zip(TICKS, TICKS[1:])] + [1000]
    durations[0] += 600
    clip = args.out/'descenso.webp'
    pages[0].save(clip, save_all=True, append_images=pages[1:], loop=0, duration=durations,
                  quality=90, method=4)
    with Image.open(clip) as saved:
        assert saved.n_frames == len(pages)
        for i, expected in enumerate(pages):
            saved.seek(i)
            delta = np.abs(np.asarray(saved.convert('RGB'), dtype='i2') - np.asarray(expected, dtype='i2'))
            assert saved.info['duration'] == durations[i] and np.mean(delta) < 4
    stats['durationMs'] = durations
    stats['webpSha256'] = {p.name: reference.digest(p) for p in sorted(args.out.glob('*.webp'))}
    (args.out/'mediciones.json').write_text(json.dumps(stats, indent=2, ensure_ascii=False)+'\n')


if __name__ == '__main__':
    main()
