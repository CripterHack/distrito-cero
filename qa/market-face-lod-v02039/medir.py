"""Measure the difference between LODs in the same WebGL camera, in both releases."""
import argparse
from hashlib import sha256
import json
import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

from captura import PORTRAITS, SWEEP
from compose_player_comparison import PAPER, MUTED, label, load

REGIONS = {
    'frente': (70, 0, 780, 700),
    'oblicua': (140, 0, 850, 640),
    'perfil': (0, 0, 710, 640),
}
# The nape repair also affects the hair behind the ear and the jacket.
# Verify the face against the previous LOD0 independently of those changes.
FACE = {
    'frente': REGIONS['frente'],
    'oblicua': (300, 0, 852, 744),
    'perfil': (0, 0, 500, 744),
}
# The v0.20.38 jacket rises as high as row 348. Keep the visible nape
# separate from the garment that partly occludes it in this rear view.
NAPE = (190, 280, 662, 340)
COLLAR = (80, 52, 772, 552)
FEATURES = {
    'temple': (110, 60, 320, 340),
    'bridge': (390, 175, 450, 640),
    'cheeks': (190, 470, 650, 620),
}
REGISTER = ('eye', 'target', 'fov', 'player', 'instance', 'actor', 'time', 'yaw', 'light', 'poseSha256')


def read(folder):
    report = json.loads((folder / 'capturas.json').read_text())
    frames = report['frames']
    assert not report['errors'] and report['environment']['canvas'] == [852, 744]
    assert [frames[f'calle-{i:02}']['distance'] for i in range(len(SWEEP))] == list(SWEEP)
    pictures = {}
    for name, frame in frames.items():
        assert sha256((folder / (name + '.png')).read_bytes()).hexdigest() == frame['pngSha256']
        assert frame['actor'] == 'ped:38' and frame['poseSha256'] == frames['frente-0']['poseSha256']
        assert len(frame['calls']) == 1 and frame['calls'][0]['instances'] == 1
        pictures[name] = load(folder, name)
        assert pictures[name].size == (852, 744)
    return report, pictures


def difference(a, b, box):
    delta = np.abs(np.asarray(a.crop(box), dtype=np.int16) - np.asarray(b.crop(box), dtype=np.int16))
    y, x = np.nonzero(delta.max(axis=2))
    bounds = None
    if len(x):
        left, top = box[:2]
        bounds = [left + int(x.min()), top + int(y.min()), left + int(x.max()) + 1, top + int(y.max()) + 1]
    return dict(pixels=len(x), bounds=bounds, maximum=int(delta.max()),
                meanAbsRGB=round(float(delta.mean()), 4))


def near_change(a, b, face):
    return dict(fullFrame=difference(a, b, (0, 0, *a.size)), faceBox=face, face=difference(a, b, face))


def street_row(distance, height):
    # Project a height above the pavement into the native vertical field of view.
    # Aim point at 1 m, camera at 1.55 m. LOD reference point at 0.90 m.
    horizontal = math.sqrt(distance**2 - .65**2)
    depth = horizontal**2 - .55 * (height - 1.55)
    return round(372 - 372 * (height - 1) * horizontal / (math.tan(.18 * math.pi) * depth))


def street_window(distance):
    y = street_row(distance, 1.71)
    return (419, y - 7, 434, y + 8)


def measures(report, images):
    frames = report['frames']

    def pair(a, b, box):
        for field in REGISTER:
            assert frames[a][field] == frames[b][field], (a, b, field)
        assert [frames[key]['calls'][0]['lod'] for key in (a, b)] == [0, 1]
        return difference(images[a], images[b], box)

    portraits = {key: pair(key + '-0', key + '-1', box) for key, box in REGIONS.items()}
    features = {key: pair('frente-0', 'frente-1', box) for key, box in FEATURES.items()}
    street = []
    for i in range(1, len(SWEEP) // 2):
        distance = SWEEP[i]
        box = street_window(distance)
        # The magnified view includes the shoulder seams, which still use
        # the different torso meshes. Also isolate the face at every scale.
        face = (box[0], street_row(distance, 1.85), box[2], street_row(distance, 1.63))
        keys = f'calle-{i:02}', f'calle-{len(SWEEP)-1-i:02}'
        street.append(dict(distance=distance, box=box, window=pair(*keys, box),
                           faceBox=face, face=pair(*keys, face)))
    draws = [frames[f'frente-{lod}']['calls'][0] for lod in (0, 1)]
    for frame in frames.values():
        call = frame['calls'][0]
        assert call == draws[call['lod']]
    hashes = {key: frame['pngSha256'] for key, frame in frames.items()}
    return dict(draws=draws, portraits=portraits, features=features, street=street,
                nape=pair('nuca-0', 'nuca-1', NAPE), collar=pair('nuca-0', 'nuca-1', COLLAR), pngSha256=hashes)


def gallery(before, after, versions, out):
    sheet = Image.new('RGB', (1346, 1340), PAPER)
    draw = ImageDraw.Draw(sheet)
    label(draw, (22, 14), 'El rostro del residente en la calle', 29, True)
    columns = [(f'v{versions[0]} · LOD 1', before, 1), (f'v{versions[1]} · LOD 1', after, 1),
               (f'v{versions[1]} · LOD 0 de referencia', after, 0)]
    for i, (caption, images, lod) in enumerate(columns):
        x = 22 + i * 438
        label(draw, (x, 64), caption, 19, True, MUTED)
        y = 98
        for key, box in REGIONS.items():
            crop = images[f'{key}-{lod}'].crop(box)
            tile = crop.resize((426, round(.6 * crop.height)), Image.Resampling.LANCZOS)
            sheet.paste(tile, (x, y))
            y += tile.height + 12
    sheet.save(out / 'rostro.webp', lossless=True, method=6)


def nape_gallery(before, after, versions, out):
    # The nape was repaired on both meshes. Keep each before/after pair at 1:1.
    sheet = Image.new('RGB', (1436, 1138), PAPER)
    draw = ImageDraw.Draw(sheet)
    label(draw, (18, 12), 'La nuca en reposo', 24, True)
    for j, images in enumerate((before, after)):
        x = 18 + 708 * j
        for lod in (0, 1):
            y = 55 + lod * 536
            label(draw, (x, y), f'v{versions[j]} · LOD {lod}', 17, True, MUTED)
            sheet.paste(images[f'nuca-{lod}'].crop(COLLAR), (x, y + 28))
    sheet.save(out / 'nuca.webp', lossless=True, method=6)


def movement(before, after, versions, frames, out):
    strip = []
    for i, d in enumerate(SWEEP):
        frame = Image.new('RGB', (910, 305), PAPER)
        draw = ImageDraw.Draw(frame)
        name = f'calle-{i:02}'
        lod = frames[name]['calls'][0]['lod']
        label(draw, (18, 15), 'Barrio del Mercado', 22, True)
        shot = 'Alejamiento' if i <= len(SWEEP) // 2 else 'Acercamiento'
        label(draw, (507, 17), f'{shot}   ·   {d:.1f} m   ·   LOD {lod}'.replace('.', ','), 19, True)
        for j, images in enumerate((before, after)):
            x = 18 + 448 * j
            image = images[name]
            label(draw, (x, 62), f'v{versions[j]}   ·   1×', 16, True, MUTED)
            label(draw, (x + 248, 62), 'Detalle   ·   12×', 16, True, MUTED)
            frame.paste(image.crop((303, 273, 539, 453)), (x, 94))
            zoom = image.crop(street_window(d)).resize((180, 180), Image.Resampling.NEAREST)
            frame.paste(zoom, (x + 248, 94))
        strip.append(frame)
    strip[0].save(out / 'calle.webp', save_all=True, append_images=strip[1:], loop=0,
                  duration=300, lossless=True, method=6)


def compare(before, after, out):
    a, old = read(before)
    b, new = read(after)
    for key in ('environment', 'browser', 'stage'):
        assert a[key] == b[key], key
    for name, frame in b['frames'].items():
        for key in REGISTER:
            assert frame[key] == a['frames'][name][key], (name, key)
    base = measures(a, old)
    final = measures(b, new)
    versions = [a['version'], b['version']]
    data = dict(versions=versions, htmlSha256=[a['htmlSha256'], b['htmlSha256']], browser=b['browser'],
                environment=b['environment'], actor=b['stage']['resident'], time=b['stage']['simTime'],
                poseSha256=b['frames']['frente-0']['poseSha256'], regions=REGIONS, features=FEATURES,
                napeBox=NAPE, collarBox=COLLAR,
                nearPortraitChanges={key: near_change(old[key+'-0'], new[key+'-0'], FACE[key])
                                     for key in REGIONS},
                napeChangeByLod=[difference(old[f'nuca-{i}'], new[f'nuca-{i}'], NAPE) for i in (0, 1)],
                collarChangeByLod=[difference(old[f'nuca-{i}'], new[f'nuca-{i}'], COLLAR) for i in (0, 1)],
                portraitCameras={name: {k: b['frames'][name+'-0'][k] for k in ('eye', 'target', 'fov', 'light')}
                                 for name in PORTRAITS},
                sweep=[{'distance': f['distance'], 'lod': f['calls'][0]['lod']} for f in b['frames'].values()
                       if 'distance' in f],
                before=base, after=final, errors=[])
    out.mkdir(parents=True, exist_ok=True)
    (out / 'mediciones.json').write_text(json.dumps(data, indent=2) + '\n')
    for key in REGIONS:
        assert data['nearPortraitChanges'][key]['face']['pixels'] == 0, key
        assert new[key + '-0'].tobytes() == new[key + '-1'].tobytes(), key
        assert base['portraits'][key]['pixels'] > 0 and final['portraits'][key]['pixels'] == 0, key
    for old_shot, new_shot in zip(base['street'], final['street'], strict=True):
        for crop in ('window', 'face'):
            assert new_shot[crop]['pixels'] < old_shot[crop]['pixels']
            assert new_shot[crop]['meanAbsRGB'] < old_shot[crop]['meanAbsRGB']
    assert final['nape']['pixels'] == 0
    assert final['collar']['meanAbsRGB'] < base['collar']['meanAbsRGB']
    gallery(old, new, versions, out)
    nape_gallery(old, new, versions, out)
    movement(old, new, versions, b['frames'], out)


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    for argument in ('before', 'after', 'out'):
        cli.add_argument(argument, type=Path)
    args = cli.parse_args()
    compare(args.before, args.after, args.out)
