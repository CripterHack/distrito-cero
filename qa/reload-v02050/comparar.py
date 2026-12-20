"""Cotejo de capturas de ambas versiones sin modificar el juego."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import struct

from PIL import Image, ImageDraw, ImageFont

from capturar import PHASES, TICKS

FONT = ImageFont.truetype('DejaVuSans.ttf', 21)
BOLD = ImageFont.truetype('DejaVuSans-Bold.ttf', 24)
LABEL = ImageFont.truetype('DejaVuSans-Bold.ttf', 19)
SMALL = ImageFont.truetype('DejaVuSans.ttf', 18)
OLD, NEW, WHITE, MUTED = '#ffbd75', '#86ebcd', '#f5f9f8', '#bdcfcd'
BACK = '#10191c'


def panel(title, description, before, after):
    canvas = Image.new('RGB', (1488, 804), BACK)
    draw = ImageDraw.Draw(canvas)
    draw.text((16, 15), title, font=BOLD, fill=WHITE)
    draw.text((1471, 18), 'Distrito Cero    /    Nómada', font=LABEL, fill=MUTED, anchor='ra')
    draw.text((16, 52), description, font=SMALL, fill=MUTED)
    for x, label, color, pair in [(16, 'Antes    /    v0.20.49', OLD, before),
                                  (752, 'Ahora    /    v0.20.50', NEW, after)]:
        row, path = pair
        with Image.open(path) as im:
            assert im.size == (720, 624)
            canvas.paste(im, (x, 116))
        draw.rectangle((x, 82, x+719, 84), fill=color)
        draw.text((x, 88), label, font=LABEL, fill=color)
        releasing = row['section'] == 'cancel' and row['tick'] > 17
        digit, name = ('thumb', 'pulgar') if releasing else ('little', 'meñique')
        gap = row['distalMm'][digit]
        value = f"{abs(gap):.2f} mm".replace('.', ',')
        tag = 'Penetración' if gap < 0 else 'Separación'
        draw.text((x, 757), f'{tag} del {name} izquierdo', font=FONT, fill=WHITE)
        draw.text((x+719, 755), value, font=BOLD, fill=color, anchor='ra')
    return canvas


def read(path, version):
    r = json.loads((path/'report.json').read_text())
    assert r['version'] == version
    assert [f['key'] for f in r['frames']] == ([f'reload{n}' for n in PHASES]+
                                               [f'cancel{n}' for n in TICKS])
    return r


def check(row, directory):
    png = directory / (row['key']+'.png')
    assert sha256(png.read_bytes()).hexdigest() == row['sha256']
    row['palette'] = sha256(struct.pack('<784f', *row.pop('bones'))).hexdigest()
    return png


def recovery(first, second, dest, previous, current):
    raw = [json.loads((folder/'apoyo/report.json').read_text()) for folder in (first, second)]
    for parent, detail in zip((previous, current), raw, strict=True):
        for name in ('version', 'html', 'environment'):
            assert parent[name] == detail[name]
        assert [r['key'] for r in detail['frames']] == ['apoyo97', 'paso34', 'paso35']
    for folder, detail in zip((first, second), raw, strict=True):
        rifle = json.loads((folder/'apoyo/fusil.json').read_text())
        assert rifle['source'] == sha256((folder/'apoyo/report.json').read_bytes()).hexdigest()
        for row in detail['frames'][1:]:
            test = rifle['frames'][row['key']]
            assert test['closestMm'] <= test['palmMm']
            if folder == second:
                assert test['closestMm'] > 0, (row['key'], test)
            row['rifleMagazine'] = test
    canvas = Image.new('RGB', (1472, 1990), BACK)
    draw = ImageDraw.Draw(canvas)
    draw.text((16, 14), 'Recuperar el apoyo de la mano izquierda', font=BOLD, fill=WHITE)
    draw.text((1456, 17), 'Distrito Cero    /    Nómada', font=LABEL, fill=MUTED, anchor='ra')
    descriptions = [
        'Recarga al 97 %     /     El índice izquierdo se acerca a los dedos de la otra mano.',
        'Cambio a fusil     /     Paso 34 tras interrumpir la recarga al 52 %.',
        'Cambio a fusil     /     Paso 35, un instante después de la imagen anterior.',
    ]
    for column, (report, src, label, color) in enumerate(
            zip(raw, (first, second), ('Antes    /    v0.20.49', 'Ahora    /    v0.20.50'), (OLD, NEW), strict=True)):
        x = 16+column*728
        draw.rectangle((x, 60, x+711, 62), fill=color)
        draw.text((x, 69), label, font=LABEL, fill=color)
        for i, row in enumerate(report['frames']):
            ref = raw[0]['frames'][i]
            for field in ('case', 'camera', 'selected', 'visible', 'loaded', 'stage', 'tick', 'progress', 'rootY'):
                assert row[field] == ref[field]
            y = (102, 566, 1276)[i]
            if column == 0:
                draw.text((16, y), descriptions[i], font=FONT, fill=WHITE)
            with Image.open(check(row, src/'apoyo')) as im:
                assert im.size == (720, 624)
                crop = (4, 103, 716, 521) if i == 0 else (4, 0, 716, 624)
                canvas.paste(im.crop(crop), (x, y+34))
            if i > 0:
                gap = row['rifleMagazine']['palmMm']
                tag = ('Penetración de la palma en el cargador del fusil' if gap < 0
                       else 'Separación entre la palma y el cargador del fusil')
                value = f"{abs(gap):.2f} mm".replace('.', ',')
                draw.text((x, y+666), tag, font=FONT, fill=WHITE)
                draw.text((x+711, y+664), value, font=BOLD, fill=color, anchor='ra')
    canvas.save(dest/'apoyo.webp', quality=92)
    return dict(before=raw[0], after=raw[1])


def gallery(first, second, dest):
    a, b = read(first, '0.20.49'), read(second, '0.20.50')
    assert a['environment'] == b['environment']
    assert a['html'] != b['html']
    dest.mkdir(parents=True, exist_ok=True)
    sequences = {'reload': [], 'cancel': []}
    for left, right in zip(a['frames'], b['frames'], strict=True):
        for key in ('key', 'camera', 'case', 'visible', 'selected', 'loaded', 'glError',
                    'stage', 'tick', 'progress', 'section', 'magazine', 'rootY', 'skin'):
            assert left[key] == right[key], (left['key'], key)
        assert left['glError'] == 0
        pairs = []
        for row, directory in [(left, first), (right, second)]:
            assert set(row['distalMm']) == {'thumb', 'index', 'middle', 'ring', 'little'}
            pairs.append((row, check(row, directory)))
        pads = right['distalMm']
        assert min(pads.values()) > 0, (right['key'], pads)
        if right['magazine']['offsetMm'] > .001:
            assert max(pads.values()) < 1, (right['key'], pads)
        section = left['section']
        if section == 'reload':
            phase = round(left['progress']*100)
            title = f'Recarga de pistola     /     {phase} %'
            caption = 'Vista inferior a tres cuartos. Se mide la distancia entre la falange distal y el cargador.'
        else:
            tick = left['tick']
            title = f'Pistola a fusil     /     Paso {tick} a 60 Hz'
            state = ('La izquierda guía el cargador.' if tick <= 17
                     else 'Tras el asiento, se mide el pulgar al soltar la pieza.')
            caption = 'Vista de perfil. Se cambia al fusil al 52 % de la recarga. '+state
        picture = panel(title, caption, *pairs)
        if left['key'] == 'reload52':
            picture.save(dest/'contacto.webp', quality=94)
        sequences[section].append(picture.resize((1116, 603), Image.Resampling.LANCZOS))
    for section, (filename, pauses) in {
        'reload': ('recarga', [680, 440, 340, 940, 400, 440, 700]),
        'cancel': ('retorno', [720, 460, 460, 960, 460, 780]),
    }.items():
        frames = sequences[section]
        frames[0].save(dest/(filename+'.webp'), save_all=True, append_images=frames[1:],
                       duration=pauses, loop=0, quality=89)
    support = recovery(first, second, dest, a, b)
    checksums = {f: sha256((dest/f).read_bytes()).hexdigest()
                 for f in ('contacto.webp', 'recarga.webp', 'retorno.webp', 'apoyo.webp')}
    report = dict(before=a, after=b, support=support, webp=checksums)
    (dest/'mediciones.json').write_text(json.dumps(report, indent=2, allow_nan=False)+'\n')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before', type=Path)
    parser.add_argument('after', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    gallery(args.before, args.after, args.output)
