"""Compare registered Cycles portraits against the same close-range GLB and check import normals."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

QA = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(QA.parent / 'tests'))
from market_resident_pigment import accessor, embedded_image
from skinned_glb import read_glb

CROP = (0, 130, 500, 405)
TEMPLES = ((155, 195, 190, 246), (313, 195, 348, 246))
CHEEKS = ((150, 310, 210, 386), (288, 310, 348, 386))
BRIDGE = (243, 310, 253, 350)


def inspect_model(model, record):
    digest = sha256(model.read_bytes()).hexdigest()
    assert str(record['glb']) == digest
    doc, data = read_glb(model)
    primitives = doc['meshes'][0]['primitives']

    def corners(attribute):
        values = []
        for part in primitives:
            indices = accessor(doc, data, part['indices']).ravel()
            values.append(accessor(doc, data, part['attributes'][attribute])[indices])
        # Match Blender's import of glTF vectors from Y-up to Z-up.
        return np.concatenate(values)[:, (0, 2, 1)] * [1, -1, 1]

    np.testing.assert_allclose(corners('POSITION'), record['positions'], atol=1e-6, rtol=0)
    error = np.linalg.norm(corners('NORMAL') - record['normals'], axis=1)
    p95 = float(np.percentile(error, 95))
    assert p95 < .0001 and error.max() < .01
    return {'blender': str(record['blender']), 'glbSha256': digest, 'glbBytes': model.stat().st_size,
            'corners': len(error),
            'normalErrorP95': round(p95, 7),
            'normalErrorMax': round(float(error.max()), 7)}


def near_pigment(directory):
    doc, data = read_glb(directory / 'lod0/residente-mercado-lod0.glb')
    part = doc['meshes'][0]['primitives'][0]
    material = doc['materials'][part['material']]
    texture = material['pbrMetallicRoughness']['baseColorTexture']
    atlas = embedded_image(doc, data, texture)
    indices = accessor(doc, data, part['indices']).reshape(-1, 3)
    uv = accessor(doc, data, part['attributes']['TEXCOORD_1'])[indices]
    # Identify shared triangles by their ordered bind positions, normals and source UVs.
    attributes = [accessor(doc, data, part['attributes'][name])[indices]
                  for name in ('POSITION', 'NORMAL', 'TEXCOORD_0')]
    keys = [triangle.tobytes() for triangle in np.concatenate(attributes, axis=2)]
    assert len(set(keys)) == len(indices)
    # Only the back of the head and neck can change in the near model.
    x, y, z = attributes[0].transpose(2, 0, 1)
    nape = ((np.abs(x) < .09) & (y > 1.55) & (y < 1.76) & (z < .025)).all(axis=1)
    fixed = {key for key, editable in zip(keys, nape, strict=True) if not editable}
    return atlas, dict(zip(keys, uv * atlas.shape[1::-1], strict=True)), fixed


def compare_near_atlases(before, control, after):
    old, original, old_fixed = near_pigment(before)
    repacked, control_uv, _ = near_pigment(control)
    new, current, new_fixed = near_pigment(after)
    assert original.keys() == control_uv.keys()
    np.testing.assert_array_equal(repacked, new)
    assert old_fixed == new_fixed
    shared = original.keys() & current.keys()
    for key in shared:
        assert np.array_equal(current[key], control_uv[key])
    uv = np.array(list(original.values()))
    packed = np.array([control_uv[key] for key in original])
    # All three corners must undergo the same translation in whole texels.
    shift = np.rint(packed[:, 0] - uv[:, 0]).astype(int)
    error = np.abs(packed - uv - shift[:, None, :])
    assert error.max() < .001
    # Include both neighbours that feed bilinear filtering at the chart edges.
    lower = np.floor(uv.min(axis=1) - .5).astype(int)
    upper = np.ceil(uv.max(axis=1) + .5).astype(int)
    for (x, y), (right, bottom), (dx, dy) in zip(lower, upper, shift, strict=True):
        assert np.array_equal(old[y:bottom, x:right], new[y+dy:bottom+dy, x+dx:right+dx])
    return {'beforeWH': old.shape[1::-1], 'afterWH': new.shape[1::-1],
            'maxTranslationErrorTexels': round(float(error.max()), 8),
            'matchingTriangleBoxes': len(uv), 'translations': np.unique(shift, axis=0).tolist(),
            'sharedTriangles': len(shared), 'removedTriangles': len(original) - len(shared),
            'insertedTriangles': len(current) - len(shared)}


def band(pixels, bounds):
    x0, y0, x1, y1 = bounds
    return pixels[y0:y1, x0:x1]


def nose_step(rgb):
    luminance = band(rgb, BRIDGE) @ [.2126, .7152, .0722]
    # Average five consecutive rows to suppress individual Monte Carlo samples.
    strips = luminance.reshape(-1, 5, luminance.shape[1]).mean(axis=1)
    steps = np.abs(np.diff(strips, axis=1)).max(axis=1)
    return round(float(np.median(steps)), 3)


def near_difference(first, second):
    delta = np.abs(first.astype(int) - second)
    crop = band(delta, CROP)
    rows = np.nonzero((crop > 1).any(axis=2))[0] + CROP[1]
    windows = (*TEMPLES, *CHEEKS, BRIDGE)
    return {'changedPixels': int(crop.any(axis=2).sum()), 'maxDifference': int(crop.max()),
            'aboveOne': len(rows), 'rowsAboveOne': np.unique(rows).tolist(),
            'maxInTemplesCheeksAndNose': int(max(band(delta, box).max() for box in windows))}


def compare(near, far, near_mask, far_mask):
    diff = np.abs(far.astype(float) - near)

    def mean(boxes):
        return round(float(np.mean([band(diff, box).mean() for box in boxes])), 3)

    return {'portraitMae': mean([CROP]), 'templesMae': mean(TEMPLES), 'cheeksMae': mean(CHEEKS),
            'silhouetteDisagreementPx': int(band(near_mask ^ far_mask, CROP).sum()),
            'noseStepError': round(abs(nose_step(far) - nose_step(near)), 3)}


def plate(renders, output):
    board = Image.new('RGB', (1560, 660), '#1d2024')
    draw = ImageDraw.Draw(board)
    font = ImageFont.truetype('DejaVuSans.ttf', 22)
    labels = ('Cerca · v0.20.38', 'Lejos · v0.20.38', 'Lejos · v0.20.39')
    for index, ((rgb, clay), label) in enumerate(zip(renders, labels, strict=True)):
        x = 18 + 512 * index
        draw.text((x, 12), label, font=font, fill='white')
        board.paste(Image.fromarray(band(rgb, CROP)), (x, 48))
        silhouette = Image.fromarray(band(clay, CROP))
        board.paste(silhouette, (x, 335), silhouette)
    draw.text((18, 619), 'Blender · 85 mm    /    Arriba, material del GLB    /    Abajo, arcilla con las normales de la malla',
              font=font, fill='#d6d7d9')
    board.save(output / 'comparacion.webp', lossless=True)


def main(args):
    reference = json.loads((QA / 'portable-resident-blink-v02038/retrato-abierto.json').read_text())
    report = {'cropXYXY': CROP, 'temples': TEMPLES, 'cheeks': CHEEKS, 'nose': BRIDGE, 'models': {}}
    renders = {}
    for phase, models in (('antes', args.antes), ('atlas', args.atlas), ('despues', args.despues)):
        levels = (0,) if phase == 'atlas' else (0, 1)
        for level in levels:
            lod = f'lod{level}'
            key = f'{phase}/{lod}'
            path = args.retratos / phase
            with np.load(path / f'{lod}.npz') as record:
                result = inspect_model(models / lod / f'residente-mercado-{lod}.glb', record)
            rgb = np.asarray(Image.open(path / f'{lod}.png').convert('RGB'))
            clay = np.asarray(Image.open(path / f'{lod}-arcilla.png').convert('RGBA'))
            result['rgbSha256'] = sha256(band(rgb, CROP).tobytes()).hexdigest()
            result['clayRgbaSha256'] = sha256(band(clay, CROP).tobytes()).hexdigest()
            result['noseStep'] = nose_step(rgb)
            if phase == 'antes':
                assert result['rgbSha256'] == reference['levels'][level]['rgbSha256']
            report['models'][key] = result
            renders[key] = rgb, clay

    near, clay = renders['antes/lod0']
    control, control_clay = renders['atlas/lod0']
    new_near, new_clay = renders['despues/lod0']
    report['nearAtlas'] = compare_near_atlases(args.antes, args.atlas, args.despues)
    # Isolate float32 colour UV rounding on the original geometry.
    np.testing.assert_array_equal(clay, control_clay)
    report['atlasOnly'] = near_difference(near, control)
    assert report['atlasOnly']['maxDifference'] <= 1
    # The repaired nape can change illumination near the collar. Check the
    # same facial windows and the alpha channel of the entire portrait.
    np.testing.assert_array_equal(clay[:, :, 3], new_clay[:, :, 3])
    report['napeOnly'] = near_difference(control, new_near)
    report['nearClay'] = near_difference(clay, new_clay)
    report['nearPortrait'] = near_difference(near, new_near)
    assert report['napeOnly']['maxInTemplesCheeksAndNose'] == 0
    assert report['nearClay']['maxInTemplesCheeksAndNose'] == 0
    assert report['nearPortrait']['maxInTemplesCheeksAndNose'] <= 1
    for phase in ('antes', 'despues'):
        far, far_clay = renders[phase + '/lod1']
        report[phase] = compare(near, far, clay[:, :, 3] >= 128, far_clay[:, :, 3] >= 128)
    args.salida.mkdir(parents=True, exist_ok=True)
    (args.salida / 'mediciones.json').write_text(json.dumps(report, indent=2) + '\n')
    for metric, original in report['antes'].items():
        assert report['despues'][metric] < original, metric
    plate([renders[key] for key in ('antes/lod0', 'antes/lod1', 'despues/lod1')], args.salida)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for argument in ('antes', 'atlas', 'despues', 'retratos', 'salida'):
        parser.add_argument(argument, type=Path)
    main(parser.parse_args())
