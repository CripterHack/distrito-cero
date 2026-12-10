"""Measure the two apertures in native Blender renders of the portable blink poses."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import median_filter

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'tools'))
from export_market_resident import lid_pigment

POSES = ('abierto', 'medio', 'cerrado')
# Rectangles established with the original Higgsfield pigment in the v0.20.37 study.
EYES = ((88, 60, 180, 99), (360, 60, 452, 99))


def crop(pixels, box):
    x0, y0, x1, y1 = box
    return pixels[y0:y1, x0:x1]


def delta(first, second):
    return np.abs(first.astype(np.int16) - second)


def load_render(directory, name):
    with Image.open(directory / f'{name}.png') as picture:
        return np.asarray(picture.convert('RGB'))


def gaze_response(renders, lod, phase, box):
    first, second = (load_render(renders, f'lod{lod}-{phase}-{side}') for side in ('negativo', 'positivo'))
    difference = crop(delta(first, second), box)
    return {'pixels': int(difference.any(axis=2).sum()),
            'totalAbsoluteRgb': int(difference.sum()), 'maxChannel': int(difference.max())}


def lid_band(frame, center):
    """The cropped channels stay in sRGB, matching the v0.20.37 donor pigment measurement."""
    strip = frame[:, center - 9:center + 10].astype(float)
    luminance = (strip @ [0.2126, 0.7152, 0.0722]).mean(axis=1)
    indices = np.flatnonzero(luminance[45:102] < 20) + 45
    runs = np.split(indices, np.flatnonzero(np.diff(indices) > 1) + 1)
    return {'skinReference': round(float(np.median(luminance[39:48])), 2),
            'lashReference': round(float(np.median(luminance[57:64])), 2),
            'unfoldedLid': round(float(np.median(luminance[66:79])), 2),
            'darkRunsYInclusive': [[int(run[0]), int(run[-1])] for run in runs if run.size],
            'maxDarkWidthPx': max(len(run) for run in runs)}


def right_lid_seam(frame):
    """Measure isolated dark texels along the diagonal UV seam inside the closed right lid."""
    luma = frame @ [0.2126, 0.7152, 0.0722]
    local_deficit = median_filter(luma, size=5) - luma
    x = np.arange(405, 454)
    y = np.rint(57 + (x - 405) * .405).astype(int)
    dips = np.stack([local_deficit[y + offset, x] for offset in (-1, 0, 1)]).max(axis=0)
    return {'peakDeficit': round(float(dips.max()), 2),
            'medianDeficit': round(float(np.median(dips)), 2),
            'columnsAbove10': int(np.sum(dips > 10)), 'samples': len(x)}


def projected_lid(open_frame, model_dir):
    """Evaluate the portable material at optical pixels, before baking to glTF UV charts."""
    eye = json.loads((model_dir / 'mirada.json').read_text())
    with Image.open(model_dir / eye['image']) as img:
        sheet = np.asarray(img.convert('RGBA'), dtype=float).copy()
    sheet[:, :, 3] /= 255
    sheet[:, :, :3] *= sheet[:, :, 3:]
    height, width = open_frame.shape[:2]
    y, x = np.mgrid[:height, :width]
    # The frontal eyelid lookup uses bind X/Y. A constant frontal Z satisfies the material's depth gate.
    rest = np.stack(((x + .5 - width / 2) / 4000, 1.716 + (height / 2 - y - .5) / 4000,
                     np.full(x.shape, .07)), axis=2)
    color = lid_pigment(open_frame.reshape(-1, 3).astype(float), sheet, eye, rest.reshape(-1, 3), 1.)
    return color.reshape(open_frame.shape).clip(0, 255)


def write_board(renders, output):
    cell_width = 540
    board = Image.new('RGB', (24 + (cell_width + 12) * 3, 1006), '#201f21')
    draw = ImageDraw.Draw(board)
    font = ImageFont.truetype('DejaVuSans.ttf', 21)
    small = ImageFont.truetype('DejaVuSans.ttf', 17)
    for i, (pose, label) in enumerate(zip(POSES, ('Abierto', 'Medio cierre', 'Cerrado'))):
        x = 16 + i * (cell_width + 12)
        draw.text((x, 10), label, fill='white', font=font)
        for lod in (0, 1):
            y = 70 + 475 * lod
            portrait = Image.fromarray(load_render(renders, f'retrato-lod{lod}-{pose}'))
            # Same native-resolution crop in the 85 mm portrait for each pose.
            portrait = portrait.crop((0, 130, 500, 405))
            board.paste(portrait, (x + (cell_width - portrait.width) // 2, y))
            board.paste(Image.fromarray(load_render(renders, f'lod{lod}-{pose}')), (x, y + 281))
    for y, label in ((43, 'Malla cercana'), (518, 'Malla lejana')):
        draw.text((16, y), label + ' · retrato de 85 mm y detalle de los ojos', fill='#ddd8cf', font=small)
    board.save(output / 'comparacion.webp', lossless=True)


def inspect(models, renders, previous, output):
    output.mkdir(parents=True, exist_ok=True)
    report = {'camera': {'width': 540, 'height': 160, 'widthMetres': .135, 'eyeLineMetres': 1.716},
              'eyeRectanglesXYXY': EYES, 'levels': []}
    portraits = {'portraitLensMm': 85, 'cropXYXY': [0, 130, 500, 405], 'levels': []}
    for lod in (0, 1):
        prefix = f'lod{lod}-'
        relative = Path(f'lod{lod}/residente-mercado-lod{lod}.glb')
        base = load_render(renders, prefix + 'abierto')
        old = load_render(renders, prefix + 'v037')
        np.testing.assert_array_equal(base, old)
        current_portrait, old_portrait = (crop(load_render(renders, 'retrato-' + prefix + pose), portraits['cropXYXY'])
                                          for pose in ('abierto', 'v037'))
        np.testing.assert_array_equal(current_portrait, old_portrait)
        portraits['levels'].append({'lod': lod, 'identicalPixels': int(old_portrait.size // 3),
                                    'rgbSha256': sha256(old_portrait.tobytes()).hexdigest()})
        outside = np.ones(base.shape[:2], dtype=bool)
        for center in (134, 406):
            outside[37:119, center - 96:center + 97] = False
        record = {'lod': lod, 'openFrameIdenticalToV037': True,
                  'v037GlbSha256': sha256((previous / relative).read_bytes()).hexdigest(), 'poses': {}}
        for pose in POSES:
            model = models / pose / relative
            digest = sha256(model.read_bytes()).hexdigest()
            validation = json.loads((model.parent / 'validator-report.json').read_text())
            assert validation['sha256'] == digest
            issues = validation['report']['issues']
            assert (issues['numErrors'], issues['numWarnings'], issues['truncated']) == (0, 0, False)
            frame = load_render(renders, prefix + pose)
            difference = delta(frame, base)
            assert not difference[outside].any(), (lod, pose, difference[outside].max())
            regions = [crop(difference, box) for box in EYES]
            record['poses'][pose] = {'sha256': digest, 'maxChannelOutsideEyes': int(difference[outside].max()),
                                     'lidBands': [lid_band(frame, center) for center in (134, 406)],
                                     'changedPixelsPerEye': [int(region.any(axis=2).sum()) for region in regions],
                                     'totalAbsoluteRgbPerEye': [int(region.sum()) for region in regions]}
        for index in range(2):
            amounts = [record['poses'][pose]['totalAbsoluteRgbPerEye'][index] for pose in POSES]
            assert amounts[0] == 0 < amounts[1] < amounts[2], (lod, index, amounts)
            opened, closed = (record['poses'][pose]['lidBands'][index] for pose in ('abierto', 'cerrado'))
            # Once covered, this part of the upper lid must read closer to the donor skin than to the donor lashes.
            assert closed['unfoldedLid'] > (opened['skinReference'] + opened['lashReference']) / 2, (lod, index, closed)
            # Allow one antialiasing pixel on either side of the moving lash line in this fixed camera.
            assert closed['maxDarkWidthPx'] <= opened['maxDarkWidthPx'] + 2, (lod, index, closed)
        seam = right_lid_seam(load_render(renders, prefix + 'cerrado'))
        reference_seam = right_lid_seam(projected_lid(base, models / 'cerrado'))
        assert reference_seam['columnsAbove10'] == 0, (lod, reference_seam)
        assert seam['columnsAbove10'] == 0, (lod, seam)
        record['closedLidUvSeam'] = seam
        record['closedLidBeforeUvBaking'] = reference_seam
        record['gazeResponse'] = {}
        for phase in ('abierto', 'cerrado'):
            record['gazeResponse'][phase] = [gaze_response(renders, lod, phase, box) for box in EYES]
        for i in range(2):
            assert record['gazeResponse']['abierto'][i]['pixels'] > 0
            assert record['gazeResponse']['cerrado'][i]['pixels'] == 0, (lod, i, record['gazeResponse'])
        report['levels'].append(record)
    report['crossLodApertures'] = {}
    for pose in POSES:
        near, far = (load_render(renders, f'lod{lod}-{pose}') for lod in (0, 1))
        for box in EYES:
            np.testing.assert_array_equal(crop(near, box), crop(far, box))
        report['crossLodApertures'][pose] = [int(crop(near, box).size // 3) for box in EYES]
    write_board(renders, output)
    (output / 'mediciones.json').write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n')
    (output / 'retrato-abierto.json').write_text(json.dumps(portraits, indent=2) + '\n')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('modelos', 'renders', 'v037', 'salida'):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    inspect(args.modelos, args.renders, args.v037, args.salida)
