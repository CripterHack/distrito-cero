"""Galería comparable de la mano izquierda en la recarga larga."""
import argparse
from hashlib import sha256
import json
from math import dist
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from medir import read
from recarga import IDS, TICKS

NAMES = dict(rifle='Fusil Horizonte', smg='Subfusil Kestrel', sniper='Precisión Faro',
             gauss='Cañón Gauss', emp='Emisor EMP')
BEFORE, AFTER = '0.20.51', '0.20.52'
PAPER, INK, MUTED = '#10191c', '#f8f8f4', '#b9ccd0'
OLD, NEW = '#ffbf79', '#84e8c8'
TITLE = ImageFont.truetype('DejaVuSans-Bold.ttf', 28)
LABEL = ImageFont.truetype('DejaVuSans-Bold.ttf', 22)
BODY = ImageFont.truetype('DejaVuSans.ttf', 20)
NOTE = ImageFont.truetype('DejaVuSans.ttf', 18)
COLUMNS = [(20, OLD, 'Antes   /   v'+BEFORE), (764, NEW, 'Ahora   /   v'+AFTER)]


def label(row, digit):
    gap = row['distalMm'][digit]
    return f'{gap:.2f} mm'.replace('.', ',')


def sheet(title, right, subtitle, height):
    image = Image.new('RGB', (1504, height), PAPER)
    draw = ImageDraw.Draw(image)
    draw.text((20, 15), title, font=TITLE, fill=INK)
    draw.text((1484, 21), right, anchor='ra', font=LABEL, fill=MUTED)
    draw.text((20, 54), subtitle, font=BODY, fill=MUTED)
    for x, color, heading in COLUMNS:
        draw.rectangle((x, 94, x+719, 96), fill=color)
        draw.text((x, 105), heading, font=LABEL, fill=color)
    return image, draw


def paste(image, folder, key, xy, small=False):
    with Image.open(folder/(key+'.png')) as shot:
        frame = shot.convert('RGB')
        if small:
            frame = frame.resize((356, 309), Image.Resampling.LANCZOS)
        image.paste(frame, xy)


def inset(image, draw, x, y):
    # Amplía los mismos 96 × 88 píxeles alrededor del objetivo de la cámara.
    center = image.crop((x+312, y+268, x+408, y+356))
    corner = (x+512, y+432)
    draw.rectangle((x+509, y+401, x+706, y+610), fill=PAPER)
    image.paste(center.resize((192, 176), Image.Resampling.BICUBIC), corner)
    draw.text((x+520, y+404), 'Centro    × 2', font=NOTE, fill=INK)


def detail(columns):
    image, draw = sheet('La mano al sostener el cargador', 'Fusil Horizonte    /    Nómada',
                        'Recarga al 52 %    ·    La distancia es el mínimo entre los vértices distales y la caja del cargador.',
                        2200)
    for y, view, digit, name in [(144, 'menique', 'little', 'Meñique   /   vista inferior'),
                                 (822, 'anular', 'ring', 'Anular   /   vista inferior oblicua'),
                                 (1500, 'borde', 'middle', 'Medio   /   de canto')]:
        key = 'rifle_'+view
        for (x, color, _), (folder, rows) in zip(COLUMNS, columns, strict=True):
            paste(image, folder, key, (x, y))
            if view != 'borde':
                inset(image, draw, x, y)
            draw.text((x, y+632), name, font=BODY, fill=INK)
            draw.text((x+720, y+631), label(rows[key], digit), font=LABEL, fill=color, anchor='ra')
    draw.text((20, 2170), 'El signo negativo indica penetración. La perspectiva puede ocultar la separación.', font=NOTE, fill=MUTED)
    return image


def equipment(columns):
    image, draw = sheet('Cinco equipos, dos personajes', 'Distrito Cero    /    Recarga al 52 %',
                        'En cada pareja, Aurora a la izquierda y Nómada en detalle a la derecha. Las cifras corresponden al meñique izquierdo.',
                        2116)
    for i, item in enumerate(IDS):
        y = 136+394*i
        for (x, color, _), (folder, rows) in zip(COLUMNS, columns, strict=True):
            draw.text((x, y), NAMES[item], font=LABEL, fill=INK)
            for j, (view, name) in enumerate([('plano', 'Aurora'), ('frente', 'Nómada')]):
                key = item+'_'+view
                offset = x + j*364
                paste(image, folder, key, (offset, y+36), True)
                draw.text((offset, y+352), name, font=BODY, fill=MUTED)
                draw.text((offset+356, y+351), label(rows[key], 'little'), font=LABEL, fill=color, anchor='ra')
    return image


def step(columns, tick):
    key = f'paso{tick}'
    percentage = f'{tick/114:.1%}'.replace('.', ',').replace('%', ' %')
    image, draw = sheet('Recarga del fusil Horizonte', 'Nómada    /    '+percentage,
                        f'Paso {tick} de 114    ·    Simulación a 60 Hz con la mira activada    ·    Reproducción ralentizada por muestras',
                        828)
    for (x, color, _), (folder, rows) in zip(COLUMNS, columns, strict=True):
        paste(image, folder, key, (x, 143))
        row = rows[key]
        draw.text((x, 780), 'Meñique', font=BODY, fill=MUTED)
        draw.text((x+314, 778), label(row, 'little'), anchor='ra', font=LABEL, fill=color)
        draw.text((x+402, 780), 'Anular', font=BODY, fill=MUTED)
        draw.text((x+720, 778), label(row, 'ring'), anchor='ra', font=LABEL, fill=color)
    return image


def camera_point(row, point):
    # El centro de la pieza aún está en el espacio anterior a la elevación de la calle.
    magazine = row['magazine']
    lift = row['skin'][1]-row['rootY']
    delta = [c-p-h for c, p, h in zip(row['camera'][point], magazine['center'], (0, lift, 0), strict=True)]
    return [sum(x*y for x, y in zip(delta, axis, strict=True)) for axis in magazine['axes']]


def check_camera(a, b):
    key = a['key']
    heavy = a['selected'] in ('gauss', 'emp')
    assert a['camera']['fov'] == b['camera']['fov'] == .62, key
    if heavy:
        assert a['magazine']['offsetMm'] == b['magazine']['offsetMm'], key
        assert a['magazine']['center'][2] < b['magazine']['center'][2], key
    else:
        assert a['magazine'] == b['magazine'], key
    if heavy and a['section'] in ('frente', 'borde'):
        for point in ('eye', 'target'):
            assert dist(camera_point(a, point), camera_point(b, point)) < 1e-7, (key, point)
    else:
        assert a['camera'] == b['camera'], key


def compare(before, after, output):
    reports = [read(before, BEFORE), read(after, AFTER)]
    assert reports[0]['environment'] == reports[1]['environment']
    assert reports[0]['html'] != reports[1]['html']
    columns = [(folder, {r['key']: r for r in report['frames']})
               for folder, report in zip((before, after), reports, strict=True)]
    for a, b in zip(*(r['frames'] for r in reports), strict=True):
        key = a['key']
        for field in ['key', 'case', 'section', 'tick', 'progress', 'progressActual',
                      'selected', 'visible', 'stage', 'loaded', 'aim', 'time', 'skin', 'rootY']:
            assert a[field] == b[field], (key, field)
        check_camera(a, b)
        if a['tick'] is None or 30 <= a['tick'] <= 91:
            assert a['palette'] != b['palette'] and a['sha256'] != b['sha256'], key
            assert all(0 <= gap <= 1.5 for gap in b['distalMm'].values()), key
            for digit in ('index', 'middle', 'ring', 'little'):
                assert 0 <= b['distalMm'][digit] < a['distalMm'][digit], (key, digit)
    output.mkdir(parents=True, exist_ok=True)
    detail(columns).save(output/'detalle.webp', quality=94)
    equipment(columns).save(output/'equipos.webp', quality=92)
    frames = [step(columns, t) for t in TICKS]
    delays = [(b-a)*60 for a, b in zip(TICKS, TICKS[1:])]+[900]
    frames[0].save(output/'recarga.webp', save_all=True, append_images=frames[1:], duration=delays, quality=90, loop=0)
    hashes = {}
    for name, count in [('detalle.webp', 1), ('equipos.webp', 1), ('recarga.webp', len(TICKS))]:
        path = output/name
        with Image.open(path) as im:
            assert im.n_frames == count
            for i in range(count):
                im.seek(i)
                im.load()
        hashes[name] = sha256(path.read_bytes()).hexdigest()
    data = dict(before=reports[0], after=reports[1], durationMs=delays, webpSha256=hashes)
    (output/'mediciones.json').write_text(json.dumps(data, ensure_ascii=False, allow_nan=False, indent=2)+'\n')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before', type=Path)
    parser.add_argument('after', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    compare(args.before, args.after, args.output)
