"""Cotejo de disparos preparados y composición de la lámina de revisión."""
import argparse
from hashlib import sha256
import json
from math import dist
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

FONTS = Path('/usr/share/fonts/truetype/open-sans')
COLORS = ('#ffc27b', '#8de0ce')
HEADINGS = {'calle': 'Calle despejada', 'cerca': 'Panel a 58 cm', 'bloqueo': 'Panel a 35 cm'}


def capture(folder):
    report = json.loads((folder/'capturas.json').read_text())
    assert report['env']['version'].startswith('WebGL 2') and list(report['frames']) == list(HEADINGS)
    photos = {}
    for name, frame in report['frames'].items():
        path = folder/(name+'.png')
        assert sha256(path.read_bytes()).hexdigest() == frame['png']
        assert not frame['glError'] and len(frame['muzzles']) == 1
        photos[name] = Image.open(path).convert('RGB')
        assert photos[name].size == (756, 403)
    return report, photos


def verify(old, new):
    assert [r['version'] for r in (old, new)] == ['0.20.48', '0.20.49']
    assert old['html'] != new['html'] and old['env'] == new['env']
    assert old['html'] == '232a8705827bb8219640e1856acd74f795837ca1867b463fb72f055dfb2ba959'
    for name, panel in [('calle', 0), ('cerca', .58), ('bloqueo', .35)]:
        a, b = [r['frames'][name] for r in (old, new)]
        for key in ('camera', 'case', 'palette', 'lift', 'muzzles', 'shot'):
            assert a[key] == b[key], (name, key)
        shot = a['shot']
        muzzle, = a['muzzles']
        assert a['case']['panel'] == panel and shot['aim'] == 0 and shot['ready'] == 1
        assert shot['before'] == 12 and shot['after'] == 11
        assert a['flashes'] == [muzzle]
        assert a['segments'] == [{'from':shot['from'], 'to':shot['to']}]
        if panel:
            assert shot['mark'] == shot['to'] and abs(shot['to'][2] - 36 - panel) < 1e-6
            assert shot['to'][2] < muzzle[2]
            assert b['flashes'] == b['segments'] == []
        else:
            delta = [m-s for m, s in zip(muzzle, shot['from'])]
            assert abs(a['lift'] + .042) < 1e-8
            assert dist(delta, [0, a['lift'], .146]) < 1e-6
            assert b['flashes'] == [muzzle]
            assert b['segments'] == [{'from':muzzle, 'to':shot['to']}]


def compose(pairs, destination):
    w, h = pairs[0]['calle'].size
    margin, gap, header, band = 28, 18, 122, 68
    width = 2*w + gap + 2*margin
    sheet = Image.new('RGB', (width, header + 3*(h+band)+margin), '#10181a')
    draw = ImageDraw.Draw(sheet)

    def label(x, y, text, size, color='#f5f5ef', weight='Bold'):
        font = ImageFont.truetype(str(FONTS/('OpenSans-'+weight+'.ttf')), size)
        draw.text((x, y), text, color, font=font, anchor='lt')

    label(margin, 26, 'Pistola en guardia baja', 34)
    label(width-345, 33, 'NÓMADA    /    VISTA LATERAL', 20, '#b2c6c6')
    for i, (tag, caption) in enumerate([('Antes', 'v0.20.48'), ('Después', 'v0.20.49')]):
        x = margin+i*(w+gap)
        col = COLORS[i]
        draw.line((x, 79, x+w-1, 79), fill=col, width=2)
        label(x, 95, tag+'     '+caption, 19, col)
        for row, (name, title) in enumerate(HEADINGS.items()):
            y = header+row*(h+band)
            label(x, y+24, title, 24)
            if row == 0:
                note = ('146 mm atrás y 42 mm por encima', 'Traza unida al destello')[i]
            else:
                note = ('Destello detrás del panel', 'Impacto sin destello ni traza')[i]
            label(x+263, y+26, note, 22, col, 'Semibold')
            sheet.paste(pairs[i][name], (x, y+band))
    sheet.save(destination/'comparacion.webp', quality=92, method=5)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before', type=Path)
    parser.add_argument('after', type=Path)
    parser.add_argument('out', type=Path)
    args = parser.parse_args()
    old, left = capture(args.before)
    new, right = capture(args.after)
    verify(old, new)
    args.out.mkdir(parents=True, exist_ok=False)
    compose([left, right], args.out)
    (args.out/'mediciones.json').write_text(json.dumps([old, new], indent=2, ensure_ascii=False)+'\n')


if __name__ == '__main__':
    main()
