"""Mide las muñecas con las matrices del fotograma y monta sus dos vistas."""
import argparse
from hashlib import sha256
import json
from math import sin, cos
from pathlib import Path
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageSequence

from tomas import AIMS, MATRIX, ROOT, SIZE, VIEWS, cases
sys.path.insert(0, str(ROOT / 'tools/qa'))
from compose_player_comparison import label, LANCZOS

VERSIONS = ('0.20.48', '0.20.49')
NAMES = {'nomada': 'Nómada   /   Urbano   ·   −25', 'aurora': 'Aurora   /   Entallado   ·   −10'}
CONTROL = (6, 6, 34, 32)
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
    eq = frame['equipment']
    assert eq['selected'] == sample['weapon'] == 'binoculars'
    assert eq['phase'] == ('Observar' if sample['aim'] > .5 else 'Transportar')
    assert set(eq['palms']) == set(eq['contacts']) == {'L', 'R'}
    bones = np.asarray(frame['bones'], dtype='<f4').reshape(49, 4, 4)
    assert np.isfinite(bones).all() and sha256(bones.tobytes()).hexdigest() == frame['palette']
    assert len(dict(frame['rig'])) == 49
    return {name: matrix for (name, _), matrix in zip(frame['rig'], bones)}


def angle(rig, bind, side):
    def point(name, ref=None):
        key = name + side
        return (np.r_[ref or bind[key], 1.] @ rig[key])[:3]
    elbow = point('forearm')
    wrist = point('hand')
    palm = point('hand', [bind['hand'+side][0], .827, .006])
    a, b = wrist - elbow, palm - wrist
    length = np.linalg.norm(np.subtract(bind['hand'+side], bind['forearm'+side]))
    assert abs(np.linalg.norm(a)-length) < .00001
    return round(float(np.degrees(np.arccos(np.clip(a@b/(np.linalg.norm(a)*np.linalg.norm(b)), -1, 1)))), 2)


def contact_error(frame, rig, side):
    # El actor mira al eje +Z. El centro de palma y el ancla son puntos distintos.
    key = 'hand'+side
    landmark = np.add(dict(frame['rig'])[key], [.013 if side == 'L' else -.013, -.049, 0])
    world = (np.r_[landmark, 1.] @ rig[key])[:3] + [4, frame['rootY'], 36]
    palm = frame['equipment']['palms'][side]
    error = np.linalg.norm(world - [palm[k] for k in 'xyz'])
    assert error < .012, (side, error)
    return round(1000 * float(error), 6)


def compare(folders):
    prior = json.loads((ROOT / 'qa/reload-v02048/mediciones.json').read_bytes())
    expected = dict(cases(prior['profiles']))
    reports = [json.loads((p / 'capturas.json').read_bytes()) for p in folders]
    old, new = reports
    assert tuple(r['version'] for r in reports) == VERSIONS
    assert old['html'] == prior['htmlSha256'][VERSIONS[0]] and new['html'] == digest(ROOT/'index.html')
    assert old['env'] == new['env'] and old['env']['quality'] == 'high'
    assert old['env']['version'].startswith('WebGL 2.0') and tuple(old['env']['drawingBuffer']) == SIZE
    assert len(expected) == 14 and all(r['frames'].keys() == expected.keys() for r in reports)
    stats = dict(environment=old['env'], seed=MATRIX['seed'], time=MATRIX['time'],
                 htmlSha256={r['version']: r['html'] for r in reports}, profiles=prior['profiles'],
                 pigmentSha256=prior['pigmentSha256'], controlBox=CONTROL, frames={})
    reference = ROOT / 'specs/025-continuidad-equipo/prismaticos.json'
    metrics = json.loads(reference.read_bytes())
    stats['referenceSha256'] = digest(reference)
    surfaces = reference.with_name('prismaticos-adicional.json')
    checks = json.loads(surfaces.read_bytes())
    stats['surfacesSha256'] = digest(surfaces)
    stats['lensProjection'] = {}
    for folder, version, tag in zip(folders, VERSIONS, ('prev', 'current')):
        projection = json.loads(subprocess.check_output([
            'node', Path(__file__).resolve().with_name('proyeccion.cjs'),
            folder.resolve() / 'capturas.json'
        ], cwd=ROOT))
        assert checks[tag]['version'] == version
        assert set(projection) == {'paso'+str(i) for i in range(len(AIMS))}
        for key, counts in projection.items():
            aim = expected[key]['sample']['aim']
            row, = [s for s in checks[tag]['samples'] if s['profile'] == 'nomada'
                    and s['crouch'] == s['pitch'] == 0 and s['aim'] == aim]
            for side in 'LR':
                assert counts[side]['axial'] == row[side]['projected'] == 0, (key, version, side)
        stats['lensProjection'][version] = projection
    photos = {}
    for key, case in expected.items():
        before, after = samples = [r['frames'][key] for r in reports]
        rigs = [verify(f, case) for f in samples]
        assert before['pigment'] == after['pigment'] == stats['pigmentSha256']
        for field in ('camera', 'skin', 'appearance', 'rootY', 'parts', 'rig'):
            assert before[field] == after[field], (key, field)
        changed = [name for name in rigs[0] if not np.array_equal(rigs[0][name], rigs[1][name])]
        assert not set(changed).intersection(['head', 'neck', 'pelvis', 'thighL', 'shinL', 'footL',
                                              'thighR', 'shinR', 'footR']), (key, changed)
        assert {'handL','handR'}.issubset(changed), key
        bind = dict(before['rig'])
        angles = {side: [angle(rig, bind, side) for rig in rigs] for side in 'LR'}
        assert all(new < old for old, new in angles.values()), (key, angles)
        errors = {side: [contact_error(f, rig, side) for f, rig in zip(samples, rigs)] for side in 'LR'}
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
        assert not delta[y:b, x:r].any() and np.any(delta > 8), key
        sample = case['sample']
        profile = 'aurora' if key.startswith('aurora_') else 'nomada'
        for i, tag in enumerate(('prev', 'current')):
            row, = [item for item in metrics[tag] if item['profile'] == profile
                    and item['aim'] == sample['aim'] and item['pitch'] == sample['pitch']
                    and item['crouch'] == sample['actor']['crouch']]
            assert row['pose'] == samples[i]['palette'], (key, tag, samples[i]['palette'])
            for side in 'LR':
                assert abs(angles[side][i] - row[side]['bendDeg']) <= .006, (key, tag, side)
        stats['frames'][key] = dict(camera=before['camera'], rootY=before['rootY'],
            selected=before['equipment']['selected'], phase=before['equipment']['phase'],
            aimWeight=sample['aim'], pitch=sample['pitch'], crouch=sample['actor']['crouch'],
            paletteSha256=[f['palette'] for f in samples], pngSha256=[f['png'] for f in samples],
            changedBones=changed, bendDegrees=angles, palmErrorMm=errors,
            controlMaxRgb=int(delta[y:b, x:r].max()),
            pixelsOver8=int(np.count_nonzero(delta > 8)))
    frames = stats['frames']
    assert frames['paso1']['paletteSha256'] == frames['nomada_perfil']['paletteSha256']
    seq = [frames['paso'+str(i)] for i in range(len(AIMS))]
    assert all(item['camera'] == seq[0]['camera'] for item in seq)
    for i in range(2):
        assert len({item['paletteSha256'][i] for item in seq}) == len(seq)
    return stats, photos


def percent(aim):
    return f'{100*aim:g}'.replace('.', ',')+' %'


def sheet(photos, stats, title, keys, step=None):
    motion = step is not None
    w, h = (495, 414) if motion else SIZE
    pad, gap = (16, 12) if motion else (24, 16)
    width, y0 = w*2+2*pad+gap, 111
    canvas = Image.new('RGB', (width, y0+len(keys)*(h+43)+pad), BG)
    draw = ImageDraw.Draw(canvas)
    label(draw, (pad, 15), title, 25 if motion else 29, True, WHITE)
    state = stats['frames'][keys[0]]
    caption = 'Apuntado   '+percent(state['aimWeight'])
    label(draw, (width-pad-204, 19), caption, 19, True, MUTE)
    if motion:
        for i in range(len(AIMS)):
            x = width-pad-141-(len(AIMS)-i)*25
            draw.rectangle((x-93, 26, x-73, 31), MINT if i == step else '#415350')
    for i, version in enumerate(VERSIONS):
        x, color = pad+i*(w+gap), (GOLD, MINT)[i]
        draw.line((x, 64, x+w-1, 64), fill=color, width=2)
        label(draw, (x, 76), ('Antes', 'Después')[i]+'    /    v'+version, 20, True, color)
        for j, key in enumerate(keys):
            y = y0+j*(h+43)
            image = photos[key][i]
            if motion:
                image = image.resize((w,h), LANCZOS)
            canvas.paste(image, (x, y))
            caption = NAMES['nomada' if motion else key.split('_')[0]]
            bend = round(stats['frames'][key]['bendDegrees']['L'][i])
            label(draw, (x, y+h+8), caption, 16, False, MUTE)
            label(draw, (x+w-182, y+h+8), f'Muñeca izq.   {bend}°', 16, True, color)
    return canvas


def save(path, pages):
    options = dict(save_all=True, append_images=pages[1:], loop=0, duration=450) if len(pages)>1 else {}
    pages[0].save(path, quality=92, method=4, **options)
    with Image.open(path) as saved:
        assert saved.n_frames == len(pages)
        for actual, expected in zip(ImageSequence.Iterator(saved), pages):
            assert actual.size == expected.size
            delta = np.abs(np.asarray(actual.convert('RGB'), dtype=float)-np.asarray(expected, dtype=float))
            assert np.mean(delta) < 4
            if len(pages)>1:
                assert actual.info['duration'] == 450


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ('before', 'after', 'out'):
        parser.add_argument(arg, type=Path)
    args = parser.parse_args()
    stats, photos = compare((args.before, args.after))
    args.out.mkdir(parents=True, exist_ok=False)
    titles = ('Al bajar los prismáticos   /   De pie', 'En cuclillas   /   Mirada al frente',
              'En cuclillas   /   Mirada hacia abajo', 'En cuclillas   /   En reposo')
    for view, title in zip(VIEWS, titles):
        keys = [name+'_'+view for name in NAMES]
        save(args.out/(view+'.webp'), [sheet(photos, stats, title, keys)])
    save(args.out/'movimiento.webp', [sheet(photos, stats, 'Prismáticos   /   Descenso', ['paso'+str(i)], i)
                                      for i in range(len(AIMS))])
    stats['webpSha256'] = {p.name: digest(p) for p in sorted(args.out.glob('*.webp'))}
    (args.out/'mediciones.json').write_text(json.dumps(stats, indent=2, ensure_ascii=False)+'\n')


if __name__ == '__main__':
    main()
