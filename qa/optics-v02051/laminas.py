"""Láminas y animaciones comparadas de los prismáticos."""
from argparse import ArgumentParser
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

from medicion import GESTURES, TICKS, VERSIONS, compare, reference
from galeria import AMBER, INK, LIME, LINE, MUTED, PAPER, PROFILES, label

VIEWS = {'perfil': 'Perfil', 'alto': 'Desde arriba'}
MOTIONS = {'bajar': ('Al soltar el apuntado', 'Nómada de pie'),
           'subir': ('Al acercar los prismáticos', 'Aurora en cuclillas')}
PAD, GAP = 23, 16


def number(value):
    return f'{value:.2f}'.replace('.', ',').replace('-', '−')


def canvas(w, h, title, note):
    page = Image.new('RGB', (2*(w+PAD)+GAP, h), PAPER)
    draw = ImageDraw.Draw(page)
    label(draw, PAD, 14, 'DISTRITO CERO    /    PRISMÁTICOS', 16, True, MUTED)
    label(draw, page.width-PAD, 14, note, 17, True, MUTED, 'ra')
    label(draw, PAD, 42, title, 28, True)
    return page, draw


def pair(page, draw, images, w, y, values, note=''):
    for i, (image, version, metrics) in enumerate(zip(images, VERSIONS, values)):
        tile = image.resize((w, round(image.height*w/image.width)), Image.Resampling.LANCZOS)
        x = PAD+i*(w+GAP)
        page.paste(tile, (x, y))
        color = (AMBER, LIME)[i]
        draw.rectangle((x, y-38, x+w-1, y-36), fill=color)
        label(draw, x, y-31, ('Antes', 'Después')[i]+'    /    v'+version, 18, True, color)
        label(draw, x+w, y-29, note, 17, True, MUTED, 'ra')
        for j, (name, value) in enumerate(metrics):
            cx = x+round((j+.5)*w/len(metrics))
            label(draw, cx, y+tile.height+12, name, 15, False, MUTED, 'ma')
            label(draw, cx, y+tile.height+36, value, 20, True, color, 'ma')


def eyes(photos, stats, view):
    w = 660
    page, draw = canvas(w, 1464, 'Ojos y oculares', VIEWS[view]+'   ·   Apuntado completo')
    label(draw, PAD, 90, 'Desvío respecto al eje del ocular y distancia en profundidad, en milímetros.', 19, color=MUTED)
    for row, (name, profile) in enumerate(PROFILES.items()):
        key = name+'_'+view
        ocular = stats['frames'][key]['ocular']
        values = []
        for i in range(2):
            values.append([(label+' '+side, number(ocular[k][i][field]))
                           for k, side in [('L', 'izq.'), ('R', 'der.')]
                           for label, field in [('Desvío', 'radialMm'), ('Profundidad', 'depthMm')]])
        pair(page, draw, photos[key], w, 169+row*667, values, profile)
    return page


def motion(photos, stats, gesture, tick):
    title, profile = MOTIONS[gesture]
    key = gesture+str(tick)
    row = stats['frames'][key]
    page, draw = canvas(550, 694, title, profile+'   ·   Lado izquierdo')
    elapsed = row.get('elapsedTicks', 0)
    measure = f'Pasos {tick-elapsed} → {tick}    /    {number(1000*elapsed/60)} ms' if elapsed else 'Postura inicial'
    label(draw, page.width-PAD, 49, measure, 18, False, MUTED, 'ra')
    values = []
    for i in range(2):
        def metric(field, unit):
            return number(row['fromPrevious']['L'][i][field])+unit if elapsed else '—'
        values.append([('Giro de la mano', metric('handStepDeg', '°')),
                       ('Distancia del codo', metric('elbowStepMm', ' mm')),
                       ('Distancia de la muñeca', metric('wristStepMm', ' mm'))])
    pair(page, draw, photos[key], 550, 126, values, f'Apuntado   {number(100*row["aimWeight"])} %')
    label(draw, PAD, 660, f'Paso {tick} de {TICKS[-1]}   /   60 Hz', 16, True, MUTED)
    x, right = PAD+244, page.width-PAD
    draw.line((x, 671, right, 671), fill=LINE, width=3)
    here = x+round((right-x)*tick/TICKS[-1])
    draw.line((x, 671, here, 671), fill=LIME, width=3)
    for t in TICKS:
        pos = x+round((right-x)*t/TICKS[-1])
        draw.ellipse((pos-4, 667, pos+4, 675), fill=INK if t <= tick else LINE)
    return page


def main():
    parser = ArgumentParser(description=__doc__)
    for key in ('old', 'before', 'after', 'out'):
        parser.add_argument(key, type=Path)
    args = parser.parse_args()
    stats, photos = compare(args.old, [args.before, args.after])
    args.out.mkdir(exist_ok=False)
    for view in VIEWS:
        reference.save(args.out/(view+'.webp'), [eyes(photos, stats, view)])
    durations = [(b-a)*125 for a, b in zip(TICKS, TICKS[1:])] + [1100]
    durations[0] += 650
    for gesture in GESTURES:
        pages = [motion(photos, stats, gesture, tick) for tick in TICKS]
        clip = args.out/(gesture+'.webp')
        pages[0].save(clip, save_all=True, append_images=pages[1:], duration=durations, loop=0, quality=90, method=4)
        with Image.open(clip) as saved:
            assert saved.n_frames == len(pages)
            for i, expected in enumerate(pages):
                saved.seek(i)
                delta = np.abs(np.asarray(saved.convert('RGB'), dtype='i2') - np.asarray(expected, dtype='i2'))
                assert saved.info['duration'] == durations[i] and np.mean(delta) < 4
    stats['durationMs'] = durations
    stats['webpSha256'] = {p.name: reference.digest(p) for p in sorted(args.out.glob('*.webp'))}
    (args.out/'mediciones.json').write_text(json.dumps(stats, indent=2, ensure_ascii=False)+'\n')


if __name__ == '__main__':
    main()
