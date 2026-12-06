"""Compare the same street poses and measure only the visible tailored jacket and trousers."""
import argparse
from hashlib import sha256
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import binary_erosion, gaussian_filter

from compose_player_comparison import PAPER, label

# Native canvas coordinates fixed on the v0.20.35 reference before preparing the new cloth.
PATCHES = {
    'frente': {'hombros': [(164, 196, 290, 365), (559, 196, 688, 365)],
               'codos': [(124, 442, 243, 590), (606, 442, 722, 590)],
               'pechera': [(333, 320, 396, 444)]},
    'manga': {'hombro': [(463, 133, 635, 330)], 'codo': [(481, 447, 652, 593)]},
    'rodilla': {'rodillas': [(235, 313, 589, 502)]},
}
KNEE_FLEX = [(10, 290, 565, 550)]
ARM_FLEX = [(455, 110, 685, 620)]
POSES = ('rodilla', 'flexion-3', 'flexion-6', 'flexion-12', 'flexion-24')


def read_frame(folder, frame, key, draw):
    path = folder / (key + ('-control' if draw == 'control' else '') + '.png')
    if sha256(path.read_bytes()).hexdigest() != frame['sha256']:
        raise ValueError(f'Frame hash mismatch: {path}')
    with Image.open(path) as opened:
        if opened.size != (852, 744):
            raise ValueError(f'Unexpected native size: {path}')
        return opened.convert('RGB')


def same(a, b, fields):
    if any(a[f] != b[f] for f in fields):
        raise ValueError('Unmatched capture: ' + ', '.join(f for f in fields if a[f] != b[f]))


def linear_luma(rgb):
    rgb = rgb.astype(np.float32) / 255
    lin = np.where(rgb <= 0.04045, rgb / 12.92, ((rgb + 0.055) / 1.055) ** 2.4)
    return lin @ np.array([0.2126, 0.7152, 0.0722], dtype=np.float32)


def weave_band(rgb, cloth):
    # Normalize the two Gaussian kernels over garment texels so background colours
    # or flesh under a moving sleeve cannot manufacture a fold contrast.
    y = linear_luma(rgb)
    w = cloth.astype(np.float32)
    def masked_blur(sigma):
        return gaussian_filter(y * w, sigma) / np.maximum(gaussian_filter(w, sigma), 1e-6)
    return y, masked_blur(2) - masked_blur(9)


def measurements(images, controls, regions):
    colors = [np.asarray(im).astype(np.int16) for im in images]
    visible = [np.max(np.abs(im - np.asarray(control, dtype=np.int16)), axis=2) > 6
               for im, control in zip(colors, controls)]
    common = binary_erosion(visible[0] & visible[1], iterations=8)
    delta = np.max(np.abs(colors[1] - colors[0]), axis=2)
    bands = [weave_band(im, mask) for im, mask in zip(colors, visible)]
    samples = {}
    for name, rects in regions.items():
        area = np.zeros_like(common)
        for x, y, right, bottom in rects:
            area[y:bottom, x:right] = True
        use = common & area
        if np.count_nonzero(use) < 1000:
            raise ValueError(f'Missing shared cloth patch: {name}')
        contrast = [float(np.sqrt(np.mean(band[use] ** 2)) / np.mean(luma[use])) for luma, band in bands]
        samples[name] = dict(rectangles=rects, interiorPixels=int(use.sum()),
                             changedOver8=int((delta[use] > 8).sum()),
                             meanMaxChannelChange=round(float(delta[use].mean()), 3),
                             relativeLumaBandRms=[round(n, 5) for n in contrast])
    return {'visibleGarmentPixels': [int(a.sum()) for a in visible], 'regions': samples}


def draw_plate(frames, versions, columns, heading):
    margin, gap, top, band = 18, 12, 55, 34
    widths = [box[2] - box[0] for _, _, box in columns]
    heights = [box[3] - box[1] for _, _, box in columns]
    row = max(heights) + band
    board = Image.new('RGB', (2 * margin + sum(widths) + (len(columns) - 1) * gap,
                              top + 2 * row + gap + margin), PAPER)
    draw = ImageDraw.Draw(board)
    label(draw, (margin, 9), heading, 29, True)
    for idx, version in enumerate(versions):
        x, y = margin, top + idx * (row + gap)
        for (key, name, box), width in zip(columns, widths):
            label(draw, (x, y), f'{name} · v{version}', 16, True)
            board.paste(frames[key][idx].crop(box), (x, y + band))
            x += width + gap
    return board


def compare(before, after, output):
    folders = [before, after]
    reports = [json.loads((p / 'capture.json').read_bytes()) for p in folders]
    same(*reports, ('saveSha256', 'environment', 'chromium', 'stage'))
    versions = [r['version'] for r in reports]
    colors, measures, records = {}, {}, {}
    expected = {'calle', 'residente', 'frente', 'manga', *POSES, 'manga-flexion', 'manga-rasante', 'rodilla-rasante'}
    if any(set(r['frames']) != expected for r in reports):
        raise ValueError('Missing camera or crouch phase')
    for name in sorted(expected):
        entries = [r['frames'][name] for r in reports]
        fields = ('shot', 'time', 'player', 'resident', 'look', 'light', 'poseSha256', 'visits', 'crouch')
        a, b = [e['color'] for e in entries]
        same(a, b, fields)
        colors[name] = [read_frame(p, e['color'], name, 'color') for p, e in zip(folders, entries)]
        records[name] = {f: a[f] for f in fields}
        records[name]['pngSha256'] = [a['sha256'], b['sha256']]
        if name in ('calle', 'residente'):
            continue
        controls = []
        for p, e in zip(folders, entries):
            same(e['color'], e['control'], fields)
            if e['control']['colorControl'] != {'hidden': 'tailored', 'instances': 2}:
                raise ValueError('Wrong diagnostic garment pass')
            controls.append(read_frame(p, e['control'], name, 'control'))
        records[name]['controlSha256'] = [e['control']['sha256'] for e in entries]
        regions = PATCHES.get(name, {'manga': ARM_FLEX} if name.startswith('manga') else {'rodillas': KNEE_FLEX})
        measures[name] = measurements(colors[name], controls, regions)
    if len({records[name]['poseSha256'] for name in POSES}) != len(POSES):
        raise ValueError('Static crouch sequence')
    ref = [np.asarray(im) for im in colors['residente']]
    control_box = (125, 135, 713, 631)
    x, y, r, b = control_box
    ref_delta = np.any(ref[0][y:b,x:r] != ref[1][y:b,x:r], axis=2)
    output.mkdir(parents=True, exist_ok=True)
    detail = [('frente', 'Hombro de frente', (101, 155, 395, 645)),
              ('manga', 'Manga de costado', (400, 127, 694, 617)),
              ('flexion-24', 'Rodilla flexionada', (0, 174, 326, 664))]
    rake = [('manga-rasante', 'Manga', (245, 95, 682, 605)),
            ('rodilla-rasante', 'Pantalón', (0, 145, 437, 655))]
    wide = [('calle', 'Acera del Mercado', (82, 62, 761, 722))]
    for name, columns, heading in [('pliegues', detail, 'Hombro, codo y rodilla de Aurora'),
                                   ('rasante', rake, 'Aurora bajo luz rasante'),
                                   ('calle', wide, 'Aurora y el residente del Mercado')]:
        draw_plate(colors, versions, columns, heading).save(output / (name+'.webp'), lossless=True, method=5)
    # Each subject was drawn with the same frontal camera offset in metres.
    # Keep both upper arms at source scale and place the reference beside the revisions.
    margin, gap, band = 18, 10, 82
    box = (112, 105, 742, 695)
    width, height = box[2] - box[0], box[3] - box[1]
    cast = Image.new('RGB', (2 * margin + 3 * width + 2 * gap, band + height + margin), PAPER)
    ink = ImageDraw.Draw(cast)
    label(ink, (margin, 8), 'Chaquetas en la acera del Mercado', 29, True)
    for i, (who, img) in enumerate([(f'Aurora · v{versions[0]}', colors['frente'][0]),
                                    (f'Aurora · v{versions[1]}', colors['frente'][1]),
                                    ('Residente · Higgsfield', colors['residente'][1])]):
        x = margin + i * (width + gap)
        label(ink, (x, 50), who, 18, True)
        cast.paste(img.crop(box), (x, band))
    cast.save(output / 'reparto.webp', lossless=True, method=5)
    motion = []
    for pose in POSES:
        title = 'Entrada de agacharse · ' + f"{100 * records[pose]['crouch']:.0f} %"
        motion.append(draw_plate(colors, versions, [(pose, 'Rodillas', (0, 153, 620, 593))], title))
    motion[0].save(output / 'flexion.webp', lossless=True, method=5, save_all=True, append_images=motion[1:],
                   duration=[700, 350, 350, 350, 850], loop=0)
    out = dict(versions=versions, htmlSha256=[r['htmlSha256'] for r in reports], saveSha256=reports[0]['saveSha256'],
               environment=reports[0]['environment'], chromium=reports[0]['chromium'],
               residentControl={'box': control_box, 'pixels': int(ref_delta.size), 'changed': int(ref_delta.sum()),
                                'framePixels': int(ref[0].shape[0] * ref[0].shape[1]),
                                'frameChanged': int(np.count_nonzero(np.any(ref[0] != ref[1], axis=2)))},
               measurements=measures, frames=records)
    (output / 'mediciones.json').write_text(json.dumps(out, ensure_ascii=False, indent=2)+'\n')


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    for arg in ('before', 'after', 'output'):
        p.add_argument('--' + arg, type=Path, required=True)
    args = p.parse_args()
    compare(args.before, args.after, args.output)
