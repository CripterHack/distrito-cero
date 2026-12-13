"""Compare both players' exported bind meshes and optionally their registered Cycles portraits."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[1] / 'tools')]
from extremos import areas, deform, intersections
from skinned_glb import read_glb

PLAYERS = ('nomada-urbano', 'aurora-entallado')
BOUNDS = {'frente': (78, 20, 422, 540), 'oblicua': (139, 20, 483, 540)}


def accessor(doc, raw, i):
    a = doc['accessors'][i]
    view = doc['bufferViews'][a['bufferView']]
    n = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}[a['type']]
    dtype = np.dtype({5121: 'u1', 5123: '<u2', 5125: '<u4', 5126: '<f4'}[a['componentType']])
    return np.ndarray((a['count'], n), dtype, buffer=raw,
                      offset=view.get('byteOffset', 0) + a.get('byteOffset', 0),
                      strides=(view.get('byteStride', n * dtype.itemsize), dtype.itemsize))


def load(model, report, player=True):
    doc, raw = read_glb(model)
    skin, = doc['skins']
    assert len(skin['joints']) == 49 and len(doc['animations']) == (11 if player else 6)
    report.update(glbSha256=sha256(model.read_bytes()).hexdigest(), glbBytes=model.stat().st_size)
    meshes = {m['name']: m['primitives'] for m in doc['meshes']}

    def attributes(part):
        values = {k: accessor(doc, raw, v) for k, v in part['attributes'].items()}
        values['indices'] = accessor(doc, raw, part['indices']).reshape(-1, 3)
        return values

    if not player:
        assert doc['extras']['lod'] == 0
        return [attributes(p) for p in meshes[model.stem]]
    report.update(htmlSha256=doc['extras']['htmlSha256'], appearance=doc['extras']['appearance'])
    rig = sha256(json.dumps([doc['skins'], doc['animations'], doc['nodes'][:50]], sort_keys=True).encode())
    rig.update(accessor(doc, raw, skin['inverseBindMatrices']).tobytes())
    for clip in doc['animations']:
        for sampler in clip['samplers']:
            for field in ('input', 'output'):
                rig.update(accessor(doc, raw, sampler[field]).tobytes())
    report['rigAndClipsSha256'] = rig.hexdigest()
    orbit = sha256()
    for mesh in ('eye', 'iris', 'pupil'):
        part, = meshes[mesh]
        for _, value in sorted(attributes(part).items()):
            orbit.update(value.tobytes())
    report['eyesSha256'] = orbit.hexdigest()
    face, = meshes['face']
    geo = attributes(face)
    points, indices = geo['POSITION'], geo['indices']
    unique, inverse = np.unique(points, axis=0, return_inverse=True)
    report['contacts'] = intersections(unique, inverse[indices].tolist())
    report['points'] = len(unique)
    report['vertices'] = len(points)
    report['triangles'] = len(indices)
    return geo


def compare_import(parts, record, report):
    assert str(record['glb']) == report.get('renderedGlbSha256', report['glbSha256'])

    def corners(name):
        values = np.concatenate([p[name][p['indices'].ravel()] for p in parts])
        return values[:, (0, 2, 1)] * [1, -1, 1]

    np.testing.assert_allclose(record['positions'], corners('POSITION'), atol=1e-6, rtol=0)
    error = np.linalg.norm(record['normals'] - corners('NORMAL'), axis=1)
    assert np.percentile(error, 95) < .0001 and error.max() < .01
    report.update(blender=str(record['blender']), corners=len(error),
                  normalErrorP95=round(float(np.percentile(error, 95)), 7),
                  normalErrorMax=round(float(error.max()), 7))


def distances(a, b, mask):
    delta = (a.astype(float) - b) * 1000

    def summary(d):
        mm = np.linalg.norm(d, axis=1)
        return dict(vertices=len(mm), medianMM=round(float(np.median(mm)), 5),
                    p95MM=round(float(np.percentile(mm, 95)), 5),
                    maxMM=round(float(mm.max()), 5), belowOneMM=int((mm < 1).sum()),
                    axisMaxMM=np.round(np.abs(d).max(axis=0), 5).tolist())

    return {'all': summary(delta), 'front': summary(delta[mask]),
            'withoutRepeats': summary(delta[np.unique(a, axis=0, return_index=True)[1]])}


def landmark_distances(data, indices, raw):
    # Nearest original vertices to the probes used in tests/player-face-fit.test.cjs.
    # Locate their corresponding GLB corners before looking at either preset.
    probes = {'jaw': (53, 1598, 50), 'cheek': (45, 1631, 92), 'chin': (0, 1564, 112),
              'noseTip': (0, 1629, 135), 'noseWing': (14, 1626, 116),
              'eyelid': (33.65, 1666.9, 102), 'hairline': (60, 1710, 66), 'ear': (83, 1644, 11)}
    points = raw.astype(float) * 1000
    result = {}
    for name, centre in probes.items():
        nearest = np.linalg.norm(points - centre, axis=1).argmin()
        corner = np.flatnonzero(indices == nearest)[0]
        record = result[name] = {'sourceMM': np.round(points[nearest], 2).tolist(), 'corner': int(corner)}
        for phase in ('antes', 'despues'):
            a, b = [data[f'{phase}/{player}'] for player in PLAYERS]
            i = a['indices'].ravel()[corner]
            delta = (a['POSITION'][i].astype(float) - b['POSITION'][i]) * 1000
            record[phase] = round(float(np.linalg.norm(delta)), 5)
    for name in ('eyelid', 'hairline', 'ear'):
        assert result[name]['despues'] == 0, (name, result[name])
    for name in ('jaw', 'cheek', 'chin', 'noseTip', 'noseWing'):
        assert result[name]['despues'] > result[name]['antes'], (name, result[name])
    return result


def compare_profiles(args, report):
    data = {}
    current_html = sha256((HERE.parents[1] / 'index.html').read_bytes()).hexdigest()
    for phase, folder in (('antes', args.antes), ('despues', args.despues)):
        for name in PLAYERS:
            key = f'{phase}/{name}'
            stats = report['models'][key] = {}
            geo = data[key] = load(folder / (name + '.glb'), stats)
            if args.retratos:
                with np.load(args.retratos / (key + '.npz')) as record:
                    compare_import([geo], record, stats)
            baseline = data['antes/' + PLAYERS[0]]
            for attr in ('indices', 'TEXCOORD_0', 'JOINTS_0', 'WEIGHTS_0'):
                np.testing.assert_array_equal(geo[attr], baseline[attr])
            if phase == 'despues':
                old = 'antes/' + name
                assert stats['htmlSha256'] == current_html != report['models'][old]['htmlSha256']
                for field in ('appearance', 'rigAndClipsSha256', 'eyesSha256', 'points'):
                    assert report['models'][old][field] == stats[field], (name, field)
                if args.retratos:
                    with np.load(args.retratos / (old + '.npz')) as before:
                        with np.load(args.retratos / (key + '.npz')) as after:
                            for label in ('pose', 'target'):
                                np.testing.assert_array_equal(before[label], after[label])
                previous = areas(data[old]['POSITION'], geo['indices'])
                current = areas(geo['POSITION'], geo['indices'])
                assert (np.sum(previous * current, axis=1) > 0).all()
                assert not stats['contacts'], (key, stats['contacts'])
        # Use the same subset in both revisions, even if a vertex moves out of the box.
        a = baseline['POSITION']
        mask = (a[:, 2] > .060) & (a[:, 1] > 1.50) & (a[:, 1] < 1.70)
        p, q = [data[f'{phase}/{name}']['POSITION'] for name in PLAYERS]
        report[phase] = distances(p, q, mask)
    # The GLB stores the bind mesh read back from WebGL. Compare each corner
    # against a separate CPU evaluation of its saved preset.
    keys = ['despues/' + name for name in PLAYERS]
    indices, xyz = deform([report['models'][key]['appearance'] for key in keys])
    for key, points in zip(keys, xyz[2:], strict=True):
        geo = data[key]
        error = np.linalg.norm(geo['POSITION'][geo['indices']] - points[indices], axis=2)
        assert error.max() < .000001, (key, error.max())
        report['models'][key]['cpuMaxErrorMM'] = round(float(error.max())*1000, 7)
    report['landmarksMM'] = landmark_distances(data, indices, xyz[0])


def plates(args, report):
    reference = report['models']['antes/residente'] = {}
    parts = load(args.residente, reference, False)
    before, a = read_glb(args.residente_previo)
    current, b = read_glb(args.residente)
    # A new version stamp must not change any mesh, texture, rig or import setting.
    for doc, version in ((before, '0.20.39'), (current, '0.20.40')):
        exported_version = doc['extras'].pop('version')
        generator = doc['asset'].pop('generator')
        assert exported_version == version and generator.endswith(version)
    assert before == current and a == b
    reference['binarySha256'] = sha256(b).hexdigest()
    reference['renderedGlbSha256'] = sha256(args.residente_previo.read_bytes()).hexdigest()
    with np.load(args.retratos / 'antes/residente.npz') as record:
        compare_import(parts, record, reference)
    report['cropXYXY'] = BOUNDS
    columns = [('antes/nomada-urbano', 'Nómada', 'v0.20.39'),
               ('despues/nomada-urbano', 'Nómada', 'v0.20.40'),
               ('antes/residente', 'Residente', 'Mercado'),
               ('despues/aurora-entallado', 'Aurora', 'v0.20.40'),
               ('antes/aurora-entallado', 'Aurora', 'v0.20.39')]
    title = ImageFont.truetype('DejaVuSans-Bold.ttf', 20)
    small = ImageFont.truetype('DejaVuSans.ttf', 17)
    for shot, label in (('frente', 'Frente'), ('oblicua', 'Giro de cámara de 45°')):
        height = BOUNDS[shot][3] - BOUNDS[shot][1]
        second = 48 + height + 14
        footer = second + height + 7
        board = Image.new('RGB', (1816, footer+29), '#171b1e')
        draw = ImageDraw.Draw(board)
        for col, (key, name, tag) in enumerate(columns):
            left = 20 + col * 358
            ink = '#a0edcf' if key.startswith('despues') else '#eceded'
            draw.text((left, 11), name, font=title, fill=ink)
            draw.text((left+344, 14), tag, font=small, anchor='ra', fill=ink)
            for top, kind in ((48, 'color'), (second, 'arcilla')):
                with Image.open(args.retratos / f'{key}-{shot}-{kind}.png') as im:
                    assert im.size == (500, 620)
                    photo = im.convert('RGB').crop(BOUNDS[shot])
                h = sha256(photo.tobytes()).hexdigest()
                report['models'][key].setdefault('cropRGBSha256', {})[f'{shot}-{kind}'] = h
                board.paste(photo, (left, top))
        draw.text((20, footer), f'{label}    /    Arriba, materiales del GLB    /    Abajo, arcilla',
                  font=small, fill='#cdd4d7')
        draw.text((1796, footer), 'Blender Cycles    /    85 mm', anchor='ra', font=small, fill='#cdd4d7')
        board.save(args.salida / f'{shot}.webp', lossless=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('antes', 'despues', 'salida'):
        parser.add_argument(name, type=Path)
    parser.add_argument('--retratos', type=Path)
    parser.add_argument('--residente', type=Path)
    parser.add_argument('--residente-previo', type=Path)
    args = parser.parse_args(sys.argv[sys.argv.index('--') + 1:])
    assert bool(args.residente) == bool(args.residente_previo) == bool(args.retratos)
    args.salida.mkdir(parents=True, exist_ok=True)
    report = {'models': {}}
    compare_profiles(args, report)
    if args.retratos:
        plates(args, report)
    (args.salida / 'mediciones.json').write_text(json.dumps(report, indent=2) + '\n')
    print(report['antes'], report['despues'])
