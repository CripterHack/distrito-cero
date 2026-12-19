"""Verifica y coloca las dos versiones de cada captura a resolución nativa."""
import argparse
import json
from hashlib import sha256
from math import cos, sin
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageSequence

from tomas import MATRIX, PROFILES, ROOT, TRACK, VIEWS, cases
from comparar import difference  # qa/garment-motion-v02041
from compose_player_comparison import label, MUTED, PAPER

VERSIONS = ('0.20.46', '0.20.47')
NAMES = {'nomada': 'Nómada   /   Urbano    ·    −25', 'aurora': 'Aurora   /   Entallado    ·    −10'}
PRIOR = ROOT / 'qa/collar-v02046/mediciones.json'
SIZE = (732, 624)
# Coordenadas desde la esquina superior izquierda, con el extremo final excluido.
CROPS = {
    'conjunto': (151, 8, 581, 608),
    'reposoL': (212, 10, 572, 610), 'reposoR': (141, 10, 501, 610),
    'apuntarL': (60, 6, 660, 462), 'apuntarR': (48, 66, 648, 522),
    'apoyoL': (78, 118, 678, 510), 'agarreR': (22, 84, 622, 540),
    'palmaL': (48, 46, 648, 502),
    **{f'cargaL{phase}': (65, 64, 665, 520) for phase in TRACK},
}
# Cara del personaje, fondo, prenda o equipo, según la vista.
CONTROLS = {
    'conjunto': (313, 44, 412, 142),
    'reposoL': (24, 94, 89, 155), 'reposoR': (638, 72, 700, 151),
    'apuntarL': (49, 26, 133, 75), 'apuntarR': (29, 18, 112, 67),
    'apoyoL': (544, 92, 642, 163), 'agarreR': (34, 28, 141, 82),
    'palmaL': (48, 50, 126, 103),
    **{f'cargaL{phase}': (641, 19, 704, 72) for phase in TRACK},
}


def verify(frame, case):
    look, pose = case['look'], case['pose']
    assert frame['case'] == case and frame['glError'] == 0 and frame['lod'] == [1, 0, 0]
    assert len(frame['skin']) == 16 and frame['skin'][7] == 30 and frame['skin'][15] == 200
    attrs = [look[k] for k in ('build', 'face', 'hairStyle', 'neck', 'neckLength', 'hairVolume')]
    np.testing.assert_array_equal(frame['appearance'], np.float32([*attrs, look['browMatch'], 0]))
    assert frame['parts'] == (['hero_pants', 'hero_jacket'] if look['outfit']
                              else ['playerOutfit_jeans', 'playerOutfit_jacket'])
    origin = (0, 0) if pose == 'idle' else (4, 36)
    target = [origin[0]+case['focusX'], case['height'], origin[1]+case['focusZ']]
    distance, yaw = case['distance'], case['yaw']
    eye = [target[0]+distance*sin(yaw), target[1]+case['lift'], target[2]+distance*cos(yaw)]
    assert frame['camera']['target'] == target and frame['camera']['fov'] == .62
    np.testing.assert_allclose(frame['camera']['eye'], eye, atol=1e-10, rtol=0)
    eq = frame['equipment']
    if pose == 'idle':
        assert frame['selected'] == 'unarmed' and eq is None
    else:
        assert eq['selected'] == frame['selected'] == 'rifle'
        assert eq['phase'] == ('Apuntar' if pose == 'aim' else 'Recargar')
        assert set(eq['palms']) == set(eq['contacts']) == {'L', 'R'}
        assert eq['magazine']['attachedToHand'] is (.24 <= case['sample'].get('reload', 0) <= .84)


def skeleton(samples, pose):
    """El gesto en reposo solo puede cambiar las matrices de los dedos."""
    names = samples[0]['boneNames']
    digits = [finger+str(j)+side for side in 'LR'
              for finger in ('index', 'middle', 'ring', 'little', 'thumb') for j in range(3)]
    assert names == samples[1]['boneNames'] and len(set(names)) == 49
    assert names[19:] == digits and {'handL', 'handR'} <= set(names[:19])
    rigs = []
    for frame in samples:
        data = np.asarray(frame['matrices'], dtype='<f4').reshape(49, 16)
        assert np.isfinite(data).all() and sha256(data.tobytes()).hexdigest() == frame['palette']
        rigs.append(data)
    changed = [name for name, a, b in zip(names, *rigs) if a.tobytes() != b.tobytes()]
    if pose == 'idle':
        assert changed and set(changed) <= set(digits), changed
    else:
        assert not changed, changed
    return dict(paletteSha256=[f['palette'] for f in samples], changedBones=changed,
                bodySha256=sha256(rigs[0][:19].tobytes()).hexdigest(),
                fingersSha256=[sha256(rig[19:].tobytes()).hexdigest() for rig in rigs])


def compare(folders):
    prior = json.loads(PRIOR.read_bytes())
    profiles = {k: prior['profiles'][k] for k in PROFILES}
    expected = dict(cases(profiles))
    reports = [json.loads((p / 'capturas.json').read_bytes()) for p in folders]
    old, new = reports
    assert tuple(report['version'] for report in reports) == VERSIONS
    assert old['html'] == prior['htmlSha256'][VERSIONS[0]]
    assert new['html'] == sha256((ROOT / 'index.html').read_bytes()).hexdigest()
    assert old['env'] == new['env'] and old['env']['quality'] == 'high'
    assert old['env']['version'].startswith('WebGL 2.0') and tuple(old['env']['drawingBuffer']) == SIZE
    assert len(expected) == 26 and all(r['frames'].keys() == expected.keys() for r in reports)
    assert CROPS.keys() == CONTROLS.keys() == VIEWS.keys()
    stats = dict(environment=old['env'], seed=MATRIX['seed'], time=MATRIX['time'],
                 htmlSha256={r['version']: r['html'] for r in reports}, profiles=profiles,
                 pigmentSha256=new['frames']['nomada_conjunto']['pigment']['sha256'],
                 cropBoxes=CROPS, controlBoxes=CONTROLS, frames={})
    photos = {}
    for key, case in expected.items():
        profile, view = key.split('_')
        samples = [r['frames'][key] for r in reports]
        before, after = samples
        for frame in samples:
            verify(frame, case)
        assert before.get('pigment') is None
        assert after['pigment'] == {'sha256': stats['pigmentSha256'], 'loaded': True}
        for field in ('equipment', 'camera', 'skin', 'appearance', 'rootY', 'parts', 'drawBatches'):
            assert before[field] == after[field], (key, field)
        if view == 'apoyoL':
            assert before['palette'] == prior['frames'][profile+'_apoyo_2']['paletteSha256']
        photos[key] = pair = []
        for folder, frame in zip(folders, samples):
            path = folder / (key+'.png')
            assert sha256(path.read_bytes()).hexdigest() == frame['png'], path
            with Image.open(path) as image:
                assert image.size == SIZE
                pair.append(image.convert('RGB'))
        control = difference(*(photo.crop(CONTROLS[view]) for photo in pair))
        crop = difference(*(photo.crop(CROPS[view]) for photo in pair))
        assert not control['maxRgb'] and crop['pixelsOver8'], (key, control, crop)
        stats['frames'][key] = dict(
            profile=profile, view=view, sample=case['sample'], light=case['light'], daylight=case['daylight'],
            camera=before['camera'], equipment=before['equipment'], parts=before['parts'],
            rootY=before['rootY'], **skeleton(samples, case['pose']), pngSha256=[f['png'] for f in samples],
            triangles=[f['triangles'] for f in samples], drawBatches=[f['drawBatches'] for f in samples],
            control=control, crop=crop, **difference(*pair))
    for profile in PROFILES:
        def palettes(views):
            return {tuple(stats['frames'][profile+'_'+v]['paletteSha256']) for v in views}
        for group in (('conjunto', 'reposoL', 'reposoR'), ('apuntarL', 'apuntarR'),
                      ('cargaL52', 'agarreR', 'palmaL')):
            assert len(palettes(group)) == 1
        assert len(palettes(f'cargaL{phase}' for phase in TRACK)) == len(TRACK)
    return stats, photos


def sheet(photos, title, rows, phase=None):
    width = max(sum(CROPS[v][2]-CROPS[v][0]+6 for _, v in cells)-6 for _, cells in rows)
    canvas = Image.new('RGB', (width*2+72, 114 + sum(54+CROPS[cells[0][1]][3]-CROPS[cells[0][1]][1]
                                                  for _, cells in rows)), PAPER)
    draw = ImageDraw.Draw(canvas)
    label(draw, (24, 15), title, 29, True)
    if phase is not None:
        x = canvas.width-272
        label(draw, (x-88, 20), f'{phase} %', 22, True)
        for step in TRACK:
            draw.rounded_rectangle((x, 28, x+42, 42), 4, fill='#207261' if step == phase else '#c3d1cd')
            x += 51
    for i, version in enumerate(VERSIONS):
        x = 24+i*(width+24)
        draw.line((x, 64, x+width-1, 64), fill='#b1c4bb', width=2)
        label(draw, (x, 76), 'v'+version, 21, True)
        y = 116
        for caption, cells in rows:
            label(draw, (x, y), caption, 17, color=MUTED)
            offset = 0
            for profile, view in cells:
                crop = photos[profile+'_'+view][i].crop(CROPS[view])
                canvas.paste(crop, (x+offset, y+30))
                offset += crop.width+6
            y += crop.height+54
    return canvas


def publish(path, pages):
    options = dict(save_all=True, append_images=pages[1:], loop=0, duration=400) if len(pages) > 1 else {}
    pages[0].save(path, lossless=True, **options)
    with Image.open(path) as saved:
        assert saved.n_frames == len(pages)
        for actual, expected in zip(ImageSequence.Iterator(saved), pages):
            assert actual.size == expected.size and actual.convert('RGB').tobytes() == expected.tobytes()
            if len(pages) > 1:
                assert actual.info['duration'] == 400


def gallery(out, photos):
    def profiles(*views):
        return [(title, [(p, view) for view in views]) for p, title in NAMES.items()]

    def poses(views):
        return [(name+'   /   '+caption, [(p, view)])
                for view, caption in views for p, name in NAMES.items()]

    publish(out/'conjunto.webp', [sheet(photos, 'En reposo   /   Vista general', profiles('conjunto'))])
    publish(out/'manos.webp', [sheet(photos, 'En reposo   /   Izquierda y derecha',
                                    profiles('reposoL', 'reposoR'))])
    publish(out/'apuntado.webp', [sheet(photos, 'Al apuntar', poses([
        ('apuntarL', 'Izquierda   ·   Apoyo'), ('apuntarR', 'Derecha   ·   Empuñadura')]))])
    publish(out/'punos.webp', [sheet(photos, 'Al recargar', poses([
        ('apoyoL', 'Izquierda   ·   2 %'), ('agarreR', 'Derecha   ·   52 %'),
        ('palmaL', 'Izquierda   ·   52 %')]))])
    publish(out/'cargador.webp', [sheet(photos, 'Mano izquierda   /   Cargador',
                                       profiles(f'cargaL{phase}'), phase) for phase in TRACK])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ('before', 'after', 'out'):
        parser.add_argument(arg, type=Path)
    args = parser.parse_args()
    stats, photos = compare((args.before, args.after))
    args.out.mkdir(parents=True, exist_ok=False)
    gallery(args.out, photos)
    (args.out/'mediciones.json').write_text(json.dumps(stats, indent=2)+'\n')


if __name__ == '__main__':
    main()
