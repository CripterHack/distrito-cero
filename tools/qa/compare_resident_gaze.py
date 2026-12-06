"""Measure eye pigment against matched neutral controls and assemble the Mercado gaze comparison."""
import argparse
from hashlib import sha256
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import median_filter

from compose_player_comparison import BOLD, SANS

# The production LOD0 neutral from v0.20.36 supplies the registration of the intact
# eyes. Both restored eye surfaces must fall in those same apertures in the optical camera.
INTACT = ((215, 404, 375, 453), (478, 400, 622, 453))
ORBIT = {
    'detail0': INTACT,
    'detail1': INTACT,
    'street': ((413, 310, 440, 339),),
}
PIGMENT = (
    # x search interval, y scan interval, maximum dark-iris luminance and seed in the iris.
    (239, 346, 431, 440, 11.0, 290),
    (497, 593, 426, 436, 12.0, 547),
)
CUT = (193, 350, 652, 480)
DIRECTIONS = (('negative', 'Izquierda'), ('center', 'Centro'), ('positive', 'Derecha'))


def text(draw, x, y, value, size=16, bold=False, fill='#23312d'):
    draw.text((x, y), value, fill=fill, font=ImageFont.truetype(BOLD if bold else SANS, size))


def rgb(data):
    return np.asarray(data.convert('RGB'), dtype=np.int16)


def boxes_mask(shape, boxes):
    mask = np.zeros(shape, dtype=bool)
    for x0, y0, x1, y1 in boxes:
        mask[y0:y1, x0:x1] = True
    return mask


def measure_iris(image):
    """Centre of the continuous dark iris between the two lighter crescents of sclera."""
    luminance = image @ np.array([.2126, .7152, .0722])
    luminance = median_filter(luminance, size=(1, 3))
    centers = []
    for x0, x1, y0, y1, ceiling, seed in PIGMENT:
        spans = []
        for row in luminance[y0:y1, x0:x1]:
            dark = row < ceiling
            edges = np.flatnonzero(np.diff(np.r_[0, dark, 0])).reshape(-1, 2) + x0
            inside = [(a, b) for a, b in edges if a <= seed < b]
            if len(inside) != 1 or inside[0][1] - inside[0][0] < 14:
                raise ValueError(f'Cannot distinguish the iris from the sclera in scan at x={seed}')
            a, b = inside[0]
            spans.append((int(a), int(b)))
        centers.append({'centerX': float(np.median([(a + b - 1) / 2 for a, b in spans])),
                        'scanIntervals': spans})
    return centers


def checked_images(folder, report):
    images = {}
    for name, frame in report['frames'].items():
        png = folder / f'{name}.png'
        if sha256(png.read_bytes()).hexdigest() != frame['pngSha256']:
            raise ValueError('PNG integrity mismatch for ' + name)
        with Image.open(png) as im:
            if im.size != (852, 744):
                raise ValueError('Unexpected capture dimensions')
            images[name] = im.convert('RGB')
    return images


def material_delta(image, control, view):
    delta = np.max(np.abs(rgb(image) - rgb(control)), axis=-1)
    union = boxes_mask(delta.shape, ORBIT[view])
    yy, xx = np.nonzero(delta)
    outside = delta[~union]
    return {'changed': len(xx), 'maxRgb8': int(delta.max()),
            'outsideRegions': int(np.count_nonzero(outside)), 'maxOutsideRgb8': int(outside.max()),
            'bounds': [int(xx.min()), int(yy.min()), int(xx.max()) + 1, int(yy.max()) + 1] if len(xx) else None,
            'perRegion': [int(np.count_nonzero(delta[boxes_mask(delta.shape, [box])])) for box in ORBIT[view]]}


def check(before, after, out):
    reports = [json.loads((folder / 'captures.json').read_text()) for folder in (before, after)]
    old, new = [checked_images(folder, report) for folder, report in zip((before, after), reports)]
    frames = [rep['frames'] for rep in reports]
    if set(old) != set(new):
        raise ValueError('Missing comparison images')
    for name in new:
        for field in ('actor', 'view', 'angle', 'yaw', 'time', 'player', 'eye', 'target', 'fov',
                      'light', 'poseSha256', 'neutralControl'):
            if frames[0][name][field] != frames[1][name][field]:
                raise ValueError(f'Unregistered frames at {name}: {field}')
    out.mkdir(parents=True, exist_ok=True)
    results = {'versions': [r['version'] for r in reports], 'htmlSha256': [r['htmlSha256'] for r in reports],
               'browser': reports[1]['browser'], 'environment': reports[1]['environment'],
               'boxes': ORBIT, 'irisScan': PIGMENT, 'cameras': {}, 'views': {}, 'iris': {}, 'lod1Iris': {}, 'motion': []}
    for view in ORBIT:
        neutral = f'{view}-center'
        ref = frames[1][neutral]
        results['cameras'][view] = {key: ref[key] for key in ('eye', 'target', 'fov', 'light', 'calls')}
        results['cameras'][view]['previousDraw'] = frames[0][neutral]['calls']
        for name, image in new.items():
            if not name.startswith(view + '-'):
                continue
            previous_call, current_call = (f[name]['calls'][0] for f in frames)
            if previous_call['lod'] != current_call['lod'] or previous_call['instances'] != current_call['instances']:
                raise ValueError(f'LOD or instance count changed for {name}')
            if name.endswith('control') or name.endswith('repeat') or name == neutral:
                # Both new street meshes preserve the donor's original orbital triangles.
                # Compare their replacement separately from the attention signal.
                if view != 'street' and image.tobytes() != new[neutral].tobytes():
                    raise ValueError(f'Neutral shader control differs among player positions at {name}')
                if name == neutral:
                    mesh_delta = material_delta(image, old[name], view)
                    results['cameras'][view]['neutralMeshChange'] = mesh_delta
                    if view == 'street' and mesh_delta['outsideRegions']:
                        raise ValueError('Neutral mesh replacement changed the street beyond the resident’s head')
        if new[neutral].tobytes() != new[view + '-repeat'].tobytes():
            raise ValueError('Repeat of the centered gaze changed')
        for direction, _ in DIRECTIONS:
            name = f'{view}-{direction}'
            if view != 'street' and old[name].tobytes() != old[neutral].tobytes():
                raise ValueError('The v0.20.36 eye camera changed with target')
            if name != neutral:
                control = name + '-control'
                if ref['poseSha256'] != frames[1][name]['poseSha256'] or frames[1][name]['poseSha256'] != frames[1][control]['poseSha256']:
                    raise ValueError('Changing attention changed the head pose')
                diff = material_delta(image=new[name], control=new[control], view=view)
                results['views'][name] = diff
                if diff['maxOutsideRgb8'] or (view != 'street' and not all(diff['perRegion'])):
                    raise ValueError(f'Effect outside the two apertures or absent in one eye at {name}: {diff}')
            if view == 'detail0':
                results['iris'][direction] = [measure_iris(rgb(ims[name])) for ims in (old, new)]
            if view == 'detail1':
                results['lod1Iris'][direction] = measure_iris(rgb(new[name]))
    for index in range(2):
        close = [results['iris'][key][1][index]['centerX'] for key, _ in DIRECTIONS]
        distant = [results['lod1Iris'][key][index]['centerX'] for key, _ in DIRECTIONS]
        for centers in (close, distant):
            if not centers[0] + 2 < centers[1] < centers[2] - 2:
                raise ValueError(f'Iris {index} did not follow the player both ways: {centers}')
    for direction, _ in DIRECTIONS:
        near, far = (new[f'{view}-{direction}'] for view in ('detail0', 'detail1'))
        for box in INTACT:
            if near.crop(box).tobytes() != far.crop(box).tobytes():
                raise ValueError(f'LOD switch changed the protected source eye at {direction}, {box}')
    results['identicalPixelsAcrossLodsPerFixation'] = sum((x1 - x0) * (y1 - y0) for x0, y0, x1, y1 in INTACT)
    seq = sorted(name for name in new if name.startswith('seq-') and name != 'seq-pause')
    for name in seq:
        frame = frames[1][name]
        results['motion'].append({'angle': frame['angle'], 'time': frame['time'],
                                  'encodedShiftM': frame['instance'][8] - 1,
                                  'poseSha256': frame['poseSha256'],
                                  'pngSha256': [rec[name]['pngSha256'] for rec in frames]})
    if new['seq-pause'].tobytes() != new[seq[-1]].tobytes():
        raise ValueError('Repeated draw during pause moved the iris')
    if len({s['poseSha256'] for s in results['motion']}) != len(seq):
        raise ValueError('Expected distinct production idle poses')
    if not (results['motion'][2]['encodedShiftM'] > 0 > results['motion'][8]['encodedShiftM']):
        raise ValueError('Time sequence failed to change direction')
    results['pause'] = frames[1]['seq-pause']['pngSha256']
    results['sourcePngSha256'] = {name: [f[name]['pngSha256'] for f in frames] for name in sorted(new)}
    results['errors'] = [r['errors'] for r in reports]
    make_gallery(old, new, results, out, seq)
    (out / 'mediciones.json').write_text(json.dumps(results, ensure_ascii=False, indent=2) + '\n')


def make_gallery(old, new, results, out, seq):
    paper = '#eff1ec'
    cell_w, cell_h = CUT[2] - CUT[0], CUT[3] - CUT[1]
    margin, gutter, head = 26, 110, 97
    board = Image.new('RGB', (2 * margin + gutter + 2 * cell_w + 10, head + 3 * (cell_h + 20) + 43), paper)
    draw = ImageDraw.Draw(board)
    text(draw, margin, 11, 'La mirada del residente', 30, True)
    for col, version in enumerate(results['versions']):
        text(draw, margin + gutter + col * (cell_w + 10), 64, f'v{version}', 19, True)
    for i, (key, label) in enumerate(DIRECTIONS):
        y = head + i * (cell_h + 20)
        text(draw, margin, y + cell_h // 2 - 10, label, 17, True)
        for j, images in enumerate((old, new)):
            x = margin + gutter + j * (cell_w + 10)
            board.paste(images[f'detail0-{key}'].crop(CUT), (x, y))
            for iris in results['iris'][key][j]:
                marker = x + round(iris['centerX']) - CUT[0]
                bottom = y + cell_h
                draw.polygon([(marker, bottom + 1), (marker + 4, bottom + 8), (marker - 4, bottom + 8)],
                             fill='#19755c')
    text(draw, margin, board.height - 32, 'Las marcas indican la posición horizontal de cada iris, medida en el fotograma.', 16)
    board.save(out / 'mirada.webp', lossless=True, method=6)
    new['street-positive'].save(out / 'calle.webp', lossless=True, method=6)
    levels = Image.new('RGB', (board.width, head + 2 * (cell_h + 12) + 12), paper)
    draw = ImageDraw.Draw(levels)
    text(draw, margin, 11, 'Las dos mallas del residente en la misma pose', 27, True)
    for j, version in enumerate(results['versions']):
        text(draw, margin + gutter + j * (cell_w + 10), 64, f'v{version}', 19, True)
    for i, view in enumerate(('detail0', 'detail1')):
        y = head + i * (cell_h + 12)
        text(draw, margin, y + cell_h // 2 - 10, f'LOD {i}', 18, True)
        for j, images in enumerate((old, new)):
            levels.paste(images[view + '-center'].crop(CUT), (margin + gutter + j * (cell_w + 10), y))
    levels.save(out / 'niveles.webp', lossless=True, method=6)
    animation = []
    for name in seq:
        panel = Image.new('RGB', (2 * cell_w + 20, cell_h + 35), paper)
        draw = ImageDraw.Draw(panel)
        for j, (version, images) in enumerate(zip(results['versions'], (old, new))):
            x = 4 + j * (cell_w + 10)
            text(draw, x, 4, f'v{version}', 18, True)
            panel.paste(images[name].crop(CUT), (x, 32))
        animation.append(panel)
    animation[0].save(out / 'movimiento.webp', lossless=True, method=5, save_all=True,
                      append_images=animation[1:], duration=150, loop=0)
    # Reopen the delivered images. Compare the actual panels, excluding captions and markers.
    with Image.open(out / 'mirada.webp') as gallery:
        for i, (key, _) in enumerate(DIRECTIONS):
            y = head + i * (cell_h + 20)
            for j, images in enumerate((old, new)):
                x = margin + gutter + j * (cell_w + 10)
                panel = gallery.crop((x, y, x + cell_w, y + cell_h)).convert('RGB')
                if panel.tobytes() != images['detail0-' + key].crop(CUT).tobytes():
                    raise ValueError('The comparison plate changed captured pixels')
    with Image.open(out / 'movimiento.webp') as clip:
        if clip.n_frames != len(seq):
            raise ValueError('The WebP sequence dropped frames')
        for i, name in enumerate(seq):
            clip.seek(i)
            for j, images in enumerate((old, new)):
                x = 4 + j * (cell_w + 10)
                panel = clip.crop((x, 32, x + cell_w, 32 + cell_h)).convert('RGB')
                if panel.tobytes() != images[name].crop(CUT).tobytes():
                    raise ValueError('The motion clip changed captured pixels')
    with Image.open(out / 'calle.webp') as street:
        if street.convert('RGB').tobytes() != new['street-positive'].tobytes():
            raise ValueError('The street view differs from the captured frame')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--before', required=True, type=Path)
    parser.add_argument('--after', required=True, type=Path)
    parser.add_argument('--out', required=True, type=Path)
    args = parser.parse_args()
    check(args.before, args.after, args.out)
