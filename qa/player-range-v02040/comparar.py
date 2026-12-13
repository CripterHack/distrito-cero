"""Audit registered native photographs, then produce the gallery and the face-control sweep."""
import argparse
from hashlib import sha256
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

from captura import cases
from compare_face_cast import FACE_SAMPLES
from compose_cast_lighting import luma
from compose_player_comparison import label, LANCZOS, MUTED, PAPER

# Same crops in both builds. Upper-left inclusive, lower-right exclusive.
HEAD = (166, 28, 686, 708)
FACE = (266, 296, 586, 584)
BACKGROUND = (8, 8, 56, 56)
HAIR = (365, 175, 487, 275)
DETAILS = {'leftEye': (331, 338, 402, 363), 'rightEye': (446, 338, 517, 363),
           'hairline': (320, 130, 529, 273), 'mouthAndJaw': (300, 436, 552, 572),
           'nose': (387, 372, 465, 437)}
SLIDER = [f'forma-{i}' for i in range(9)]
COLUMNS = ('nomada', 'residente', 'aurora')
STRESS = ('ebano-0', 'marfil-0', 'ebano-2', 'marfil-2')


def load(folder):
    report = json.loads((folder/'capturas.json').read_bytes())
    frames, photos = report['frames'], {}
    assert not report['errors'] and set(frames) == {case[0] for case in cases()}
    assert report['environment']['canvas'] == [852, 744]
    for key, _, _, options, _, mode in cases():
        frame = frames[key]
        assert all(frame['look'][k] == v for k, v in options.items())
        assert frame['time'] == report['stage']['simTime']
        assert frame['visits'] == dict(resident=1, player=1)
        assert 'hero_face' in frame['geometry']['player'] and 'marketPed0' in frame['geometry']['resident']
        assert abs(frame['light']['day'] - (.055 if mode == 'night' else .83)) < 1e-6
        if mode == 'raking':
            assert abs(np.degrees(np.arcsin(frame['light']['sun'][1])) - 12) < .01
        path = folder / (key+'.png')
        assert sha256(path.read_bytes()).hexdigest() == frame['pngSha256']
        with Image.open(path) as image:
            assert image.size == (852, 744)
            photos[key] = image.convert('RGB')
    # Only the face setting changes along this sweep. Check the complete bone palette.
    first = frames[SLIDER[0]]
    for key in SLIDER:
        frame = frames[key]
        assert frame['look'] == {**first['look'], 'face': frame['look']['face']}
        assert all(frame[k] == first[k] for k in ('paletteSha256', 'player', 'resident', 'light', 'shot'))
    for key in frames:
        if key.startswith('ebano-'):
            a, b = frames[key], frames[key.replace('ebano-', 'marfil-')]
            assert b['look'] == {**a['look'], 'skin': 5}
            assert all(a[k] == b[k] for k in ('paletteSha256', 'player', 'resident', 'light', 'shot'))
            assert a['pngSha256'] != b['pngSha256']
    return report, photos


def delta(left, right, box):
    diff = np.abs(np.asarray(left.crop(box), dtype='i2') - np.asarray(right.crop(box), dtype='i2'))
    return dict(meanRgb=round(float(diff.mean()), 5), maxRgb=int(diff.max()),
                pixelsOver8=int((diff.max(axis=2) > 8).sum()))


def spread(photos, box):
    # Measure every position, including changes that cancel out at the endpoints.
    samples = np.stack([np.asarray(photos[key].crop(box)) for key in SLIDER])
    extent = np.ptp(samples, axis=0).max(axis=2)
    return dict(maxRgb=int(extent.max()), pixelsOver8=int((extent > 8).sum()))


def check_anchors(regions):
    for key in ('leftEye', 'rightEye', 'hairline'):
        assert regions[key]['pixelsOver8'] == 0, (key, regions[key])
    for key in ('mouthAndJaw', 'nose'):
        assert regions[key]['pixelsOver8'] > 0, (key, regions[key])


def orbital_samples(photos):
    """Reuse the orbital and cheek windows of the Mercado light benchmark."""
    results = {}
    for actor in COLUMNS:
        photo = photos[actor+'-front']
        boxes = FACE_SAMPLES['resident' if actor == 'residente' else 'player']
        avg = {k: float(luma(np.asarray(photo.crop(b))).mean()) for k, b in boxes.items()}
        results[actor] = {side: round(avg[side+'Eye']/avg[side+'Cheek'], 5) for side in ('left', 'right')}
    return results


def fringe(photo):
    """Trace the dark cut on a light forehead at three independent color thresholds."""
    red = np.asarray(photo.crop(HAIR))[:, :, 0]
    results = {}
    for threshold in (90, 105, 120):
        dark = red < threshold
        assert dark.any(axis=0).all() and not dark[-1].any()
        edge = HAIR[3]-1 - np.argmax(dark[::-1], axis=0)
        local = np.median(np.lib.stride_tricks.sliding_window_view(edge, 11), axis=1)
        depth = edge[5:-5]-local
        results[str(threshold)] = dict(columns=len(depth), maxDepth=int(depth.max()),
                                       columnsPast8=int((depth > 8).sum()))
    return results


def compare(folders):
    (before, old), (after, new) = map(load, folders)
    assert (before['version'], after['version']) == ('0.20.39', '0.20.40')
    assert before['htmlSha256'] != after['htmlSha256']
    assert all(before[k] == after[k] for k in ('stage', 'environment', 'browser'))
    runs = []
    for report, photos in [(before, old), (after, new)]:
        changes = [delta(photos[a], photos[b], FACE) for a, b in zip(SLIDER, SLIDER[1:])]
        assert all(diff['pixelsOver8'] > 0 for diff in changes)
        ends = [photos[SLIDER[0]], photos[SLIDER[-1]]]
        runs.append(dict(version=report['version'], htmlSha256=report['htmlSha256'],
                         eyeToCheek=orbital_samples(photos), stepDifferences=changes,
                         fringe={k: fringe(photos[k]) for k in ('marfil-0-front', 'marfil-2-front')},
                         fullRange=delta(*ends, FACE),
                         spread={k: spread(photos, b) for k, b in DETAILS.items()},
                         details={key: delta(*ends, box) for key, box in DETAILS.items()}))
    check_anchors(runs[1]['spread'])
    for name, thresholds in runs[1]['fringe'].items():
        for threshold, measured in thresholds.items():
            assert not measured['columnsPast8'], (name, threshold, measured)
    stats = dict(browser=after['browser'], environment=after['environment'], stage=after['stage'],
                 sweepBox=FACE, controlBox=BACKGROUND, portraitBox=HEAD, fringeBox=HAIR,
                 detailBoxes=DETAILS, orbitalSamples=FACE_SAMPLES, builds=runs, frames={})
    for name in old:
        a, b = (r['frames'][name] for r in (before, after))
        for key in ('look', 'player', 'resident', 'shot', 'light', 'time', 'geometry', 'paletteSha256'):
            assert a[key] == b[key], (name, key)
        assert delta(old[name], new[name], BACKGROUND)['maxRgb'] == 0, name
        box = (0, 0, 852, 744) if name.endswith('-calle') else HEAD
        stats['frames'][name] = dict(look=b['look'], paletteSha256=b['paletteSha256'], shot=b['shot'],
                                     day=b['light']['day'], sun=b['light']['sun'],
                                     pngSha256=[a['pngSha256'], b['pngSha256']],
                                     change=delta(old[name], new[name], box))
    return [old, new], stats


def sheet(title, headers, rows, box=HEAD, scale=.70):
    width, height = round((box[2]-box[0])*scale), round((box[3]-box[1])*scale)
    pad, gap, top, side = 20, 10, 92, 99
    w = 2*pad + side + len(headers)*(width+gap) - gap
    h = top + len(rows)*(height+gap) - gap + pad
    page = Image.new('RGB', (w, h), PAPER)
    draw = ImageDraw.Draw(page)
    label(draw, (pad, 12), title, 27, True)
    for col, text in enumerate(headers):
        x = pad + side + col*(width+gap)
        label(draw, (x, 59), text, 18, True)
        for i, (row, photos) in enumerate(rows):
            y = top + i*(height+gap)
            if not col and row:
                label(draw, (pad, y+5), row, 16, True, MUTED)
            page.paste(photos[col].crop(box).resize((width, height), LANCZOS), (x, y))
    return page


def gallery(builds, versions, out):
    out.mkdir(parents=True, exist_ok=False)
    for view, target, title in [('front', 'frente', 'De frente'), ('threeQuarter', 'oblicua', 'Tres cuartos'),
                                ('profile', 'perfil', 'Perfil a 75°')]:
        rows = [(v, [p[name+'-'+view] for name in COLUMNS]) for v, p in zip(versions, builds)]
        box = (140, 28, 660, 708) if view == 'profile' else HEAD
        sheet(title+'  ·  Mercado de día', ['Nómada', 'Residente', 'Aurora'], rows, box).save(
            out/(target+'.webp'), lossless=True, method=5)
    rows = [(v, [p['nomada-calle'], p['aurora-calle']]) for v, p in zip(versions, builds)]
    sheet('Encuentro en la acera', ['Nómada y el residente', 'Aurora y el residente'], rows,
          box=(0, 0, 852, 744), scale=.65).save(out/'calle.webp', quality=95, method=5)
    for version, images in zip(versions, builds):
        rows = [(light, [images[n+'-'+v] for n in STRESS]) for light, v in
                [('Día', 'front'), ('Perfil', 'profile'), ('Rasante', 'rasante'), ('Noche', 'noche')]]
        sheet('Proporciones combinadas  ·  '+version,
              ['Ébano · A', 'Marfil · A', 'Ébano · B', 'Marfil · B'], rows, scale=.52).save(
            out/('extremos-'+version+'.webp'), quality=95, method=5)
    rows = [(v, [p['marfil-0-front'], p['marfil-2-front']]) for v, p in zip(versions, builds)]
    sheet('Nacimiento del pelo  ·  Corte asimétrico', ['Marfil · A', 'Marfil · B'], rows,
          box=(285, 122, 567, 306), scale=1).save(out/'frente-pelo.webp', lossless=True)
    sweep = []
    for i, name in enumerate(SLIDER):
        value = (i-4)*25
        sweep.append(sheet('Contorno facial de Nómada', versions,
                           [(f'{value:+d}' if value else '0', [p[name] for p in builds])],
                           box=FACE, scale=1))
    path = out/'contorno.webp'
    sweep[0].save(path, save_all=True, append_images=sweep[1:]+sweep[-2:0:-1],
                  duration=360, lossless=True, loop=0, method=5, minimize_size=True)
    with Image.open(path) as movie:
        assert movie.n_frames == 16
        for index, image in enumerate(sweep+sweep[-2:0:-1]):
            movie.seek(index)
            assert movie.convert('RGB').tobytes() == image.tobytes()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before', type=Path)
    parser.add_argument('after', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    photos, stats = compare([args.before, args.after])
    gallery(photos, ['v'+run['version'] for run in stats['builds']], args.output)
    (args.output/'mediciones.json').write_text(json.dumps(stats, indent=2, ensure_ascii=False)+'\n')
