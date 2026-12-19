"""Compara capturas de WebGL antes de componer las láminas de la recarga."""
import argparse
from hashlib import sha256
import json
from math import sin, cos
from pathlib import Path
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageSequence

from tomas import MATRIX, PROFILES, PHASES, ROOT, SIZE, VIEWS, cases
sys.path.insert(0, str(ROOT / 'tools/qa'))
from compose_player_comparison import label, LANCZOS

VERSIONS = ('0.20.47', '0.20.48')
NAMES = {'nomada': 'Nómada   /   Urbano   ·   −25', 'aurora': 'Aurora   /   Entallado   ·   −10'}
CONTROL = (680, 562, 719, 605)
STAGE = ('Buscar agarre', 'Extraer', 'Insertar', 'Asentar', 'Recuperar apoyo')
PALM = (-.2637, .827, .006, 1.)  # Punto de referencia local en handL, en metros.
BG, WHITE, MUTE, GOLD, MINT = '#101719', '#f6f7f3', '#c0cccd', '#fac089', '#94dfc8'


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def verify(frame, case):
    look, sample = case['look'], case['sample']
    assert frame['case'] == case and frame['glError'] == 0 and frame['lod'] == [1, 0, 0]
    assert len(frame['skin']) == 16 and frame['skin'][7] == 30 and frame['skin'][15] == 200
    attrs = [look[k] for k in ('build', 'face', 'hairStyle', 'neck', 'neckLength', 'hairVolume')]
    np.testing.assert_array_equal(frame['appearance'], np.float32([*attrs, look['browMatch'], 0]))
    assert frame['parts'] == (['hero_pants', 'hero_jacket'] if look['outfit']
                              else ['playerOutfit_jeans', 'playerOutfit_jacket'])
    target = [4+case['focusX'], case['height'], 36+case['focusZ']]
    distance, yaw = case['distance'], case['yaw']
    eye = [target[0]+distance*sin(yaw), target[1]+case['lift'], target[2]+distance*cos(yaw)]
    assert frame['camera']['target'] == target and frame['camera']['fov'] == .62
    np.testing.assert_allclose(frame['camera']['eye'], eye, atol=1e-10, rtol=0)
    phase, eq = sample['reload'], frame['equipment']
    assert eq['selected'] == sample['weapon'] == 'pistol' and eq['phase'] == 'Recargar'
    assert set(eq['palms']) == set(eq['contacts']) == {'L', 'R'}
    assert abs(frame['progress']-phase) < 1e-9
    assert frame['stage'] == STAGE[sum(phase >= edge for edge in (.24, .57, .82, .9))]
    assert eq['magazine']['attachedToHand'] is (.24 <= phase <= .84)
    bones = np.asarray(frame['bones'], dtype='<f4').reshape(49, 4, 4)
    assert np.isfinite(bones).all() and sha256(bones.tobytes()).hexdigest() == frame['palette']
    assert len(set(frame['names'])) == 49 and frame['names'][7] == 'handL'
    return bones


def compare(folders):
    prior = json.loads((ROOT / 'qa/hands-v02047/mediciones.json').read_bytes())
    profiles = {p: prior['profiles'][p] for p in PROFILES}
    expected = dict(cases(profiles))
    reports = [json.loads((p / 'capturas.json').read_bytes()) for p in folders]
    old, new = reports
    assert tuple(r['version'] for r in reports) == VERSIONS
    assert old['html'] == prior['htmlSha256'][VERSIONS[0]] and new['html'] == digest(ROOT/'index.html')
    assert old['env'] == new['env'] and old['env']['quality'] == 'high'
    assert old['env']['version'].startswith('WebGL 2.0') and tuple(old['env']['drawingBuffer']) == SIZE
    assert len(expected) == 22 and all(r['frames'].keys() == expected.keys() for r in reports)
    stats = dict(environment=old['env'], seed=MATRIX['seed'], time=MATRIX['time'],
                 htmlSha256={r['version']: r['html'] for r in reports}, profiles=profiles,
                 pigmentSha256=prior['pigmentSha256'], controlBox=CONTROL, palmBindM=PALM[:3],
                 frames={})
    photos = {}
    for key, case in expected.items():
        samples = [r['frames'][key] for r in reports]
        before, after = samples
        rigs = [verify(f, case) for f in samples]
        assert before['pigment'] == after['pigment'] == stats['pigmentSha256']
        for field in ('camera', 'skin', 'appearance', 'rootY', 'parts', 'names', 'stage', 'progress'):
            assert before[field] == after[field], (key, field)
        assert before['equipment']['magazine'] == after['equipment']['magazine'], key
        for side in 'LR':
            assert before['equipment']['palms'][side]['local'] == after['equipment']['palms'][side]['local'], key
        changed = [name for name, a, b in zip(before['names'], *rigs) if not np.array_equal(a, b)]
        assert not set(changed).intersection(['pelvis', 'thighL', 'shinL', 'footL', 'thighR', 'shinR', 'footR'])
        palms = [np.rint(1000*(PALM @ rig[7])[:3]).astype(int).tolist() for rig in rigs]
        pair = []
        for folder, frame in zip(folders, samples):
            path = folder / (key+'.png')
            assert digest(path) == frame['png']
            with Image.open(path) as image:
                assert image.size == SIZE
                pair.append(image.convert('RGB'))
        photos[key] = pair
        delta = np.abs(np.asarray(pair[1], dtype='i2')-np.asarray(pair[0], dtype='i2')).max(axis=2)
        x, y, r, b = CONTROL
        assert not delta[y:b, x:r].any(), key
        stats['frames'][key] = dict(camera=before['camera'], rootY=before['rootY'],
            surfaceLift=round(before['skin'][1]-before['rootY'], 8),
            selected=before['equipment']['selected'], phase=before['equipment']['phase'],
            progress=case['sample']['reload'], stage=before['stage'], aimWeight=case['sample']['aim'],
            crouch=case['sample']['actor']['crouch'],
            magazineInHand=before['equipment']['magazine']['attachedToHand'],
            paletteSha256=[f['palette'] for f in samples], pngSha256=[f['png'] for f in samples],
            changedBones=changed, leftPalmMm=palms, controlMaxRgb=int(delta[y:b, x:r].max()),
            pixelsOver8=int(np.count_nonzero(delta > 8)))
    frames = stats['frames']
    for profile in PROFILES:
        front, side = (frames[profile+'_'+v] for v in ('frente', 'perfil'))
        assert front['paletteSha256'] == side['paletteSha256']
        assert front['leftPalmMm'][0] == [-92, 915, 12]
        assert 'handL' in front['changedBones'] and front['leftPalmMm'][1][2] > front['leftPalmMm'][0][2]
        assert min(front['pixelsOver8'],side['pixelsOver8']) > 0
        seq = [frames[profile+'_'+phase_key(step)] for step in PHASES]
        assert all(item['camera'] == front['camera'] for item in seq)
        for i in range(2):
            assert len({item['paletteSha256'][i] for item in seq}) == len(seq)
    return stats, photos


def verify_geometry(stats):
    # Enlazar la medición por CPU con la paleta exacta usada en las cuatro vistas.
    path = ROOT / 'specs/024-recarga-pistola/geometria.json'
    data = json.loads(path.read_bytes())
    for i, tag in enumerate(('baseline', 'current')):
        report = data[tag]
        assert report['htmlSha256'] == stats['htmlSha256'][VERSIONS[i]]
        for preset, outfit in PROFILES.items():
            build = stats['profiles'][preset]['build']
            for view in VIEWS:
                key = preset+'_'+view
                frame = stats['frames'][key]
                candidates = [row for row in report['results']
                              if (row['preset'], row['outfit'], row['build'], row['aim'], row['crouch'])
                              == (preset, outfit, build, frame['aimWeight'], frame['crouch'])]
                assert len(candidates) == 1
                assert candidates[0]['at52PaletteSha256'] == frame['paletteSha256'][i], (key, tag)
    stats['geometrySha256'] = digest(path)


def phase_key(step):
    return 'frente' if step == 52 else f'fase{step}'


def sheet(photos, view, title, step=None):
    w, h = SIZE if step is None else (366, 312)
    margin, gap = (24, 16) if step is None else (14, 10)
    width = w*2+2*margin+gap
    header = 116 if step is None else 98
    canvas = Image.new('RGB', (width, header+2*(h+44)+margin), BG)
    draw = ImageDraw.Draw(canvas)
    label(draw, (margin, 15), title, 30 if step is None else 23, True, WHITE)
    if step is None:
        label(draw, (width-240, 19), 'RECARGA    /    52 %', 19, True, MUTE)
    else:
        x = width-268
        label(draw, (x, 16), f'{step} %', 20, True, GOLD)
        for i, sample in enumerate(PHASES):
            draw.rectangle((x+71+23*i, 26, x+88+23*i, 31), MINT if sample == step else '#415350')
    for i, version in enumerate(VERSIONS):
        x = margin+i*(w+gap)
        color = (GOLD, MINT)[i]
        draw.line((x, header-53, x+w-1, header-53), fill=color, width=2)
        label(draw, (x, header-42), ('Antes', 'Después')[i]+'    /    v'+version, 20, True, color)
        for j, (profile, caption) in enumerate(NAMES.items()):
            y = header+j*(h+44)
            label(draw, (x, y+8), caption, 17, False, MUTE)
            image = photos[profile+'_'+view][i]
            if step is not None:
                image = image.resize((w,h), LANCZOS)
            canvas.paste(image, (x,y+44))
    return canvas


def publish(path, pages):
    motion = len(pages) > 1
    options = dict(save_all=True, append_images=pages[1:], loop=0, duration=400) if motion else {}
    pages[0].save(path, quality=92 if motion else 95, method=5, **options)
    with Image.open(path) as saved:
        assert saved.n_frames == len(pages)
        for actual, expected in zip(ImageSequence.Iterator(saved), pages):
            assert actual.size == expected.size
            delta = np.asarray(actual.convert('RGB'), dtype=float)-np.asarray(expected, dtype=float)
            assert np.mean(np.abs(delta)) < 4
            if motion:
                assert actual.info['duration'] == 400


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ('before', 'after', 'out'):
        parser.add_argument(arg, type=Path)
    args = parser.parse_args()
    stats, photos = compare((args.before, args.after))
    verify_geometry(stats)
    args.out.mkdir(parents=True, exist_ok=False)
    titles = ('Apuntado bajo   /   Vista frontal', 'Apuntado bajo   /   Vista lateral',
              'Apuntado alto   /   Detalle del cargador', 'Apuntado bajo   /   En cuclillas')
    for view, title in zip(VIEWS, titles):
        publish(args.out/(view+'.webp'), [sheet(photos, view, title)])
    publish(args.out/'movimiento.webp',
            [sheet(photos, phase_key(step), 'Recarga de pistola', step) for step in PHASES])
    stats['webpSha256'] = {p.name: digest(p) for p in sorted(args.out.glob('*.webp'))}
    (args.out/'mediciones.json').write_text(json.dumps(stats, indent=2, ensure_ascii=False)+'\n')


if __name__ == '__main__':
    main()
