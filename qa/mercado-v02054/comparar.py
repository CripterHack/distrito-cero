"""Confront the native captures and package lossless metadata with compact previews."""
import argparse
from hashlib import sha256
import json
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFont

from vistas import VIEWS

TITLES = {
    'barrio': 'De paseo por el Mercado',
    'esquina': 'Esquina del Mercado',
    'vitrinas': 'Fachadas de noche',
    'avenida': 'La avenida al atardecer',
    'asfalto': 'Asfalto bajo la lluvia',
    'sedan': 'Sedán de frente',
    'freno': 'Marcha atrás y frenado',
    'nexo': 'Revólver Nexo',
    'retrato': 'Jugador en la calle',
    'residente': 'Residente del Mercado',
}
BEFORE = 'add98ee0de632fe976ea3001a6c90ad6a6576ac84ebd7b015b7d227a9052b7b8'
HEAD = ImageFont.truetype('DejaVuSans-Bold.ttf', 30)
LABEL = ImageFont.truetype('DejaVuSans.ttf', 23)


def sha(file):
    return sha256(file.read_bytes()).hexdigest()


def read(folder, version, digest):
    report = json.loads((folder/'report.json').read_text())
    env = report['environment']
    assert env['version'] == version and env['html'] == digest
    assert env['quality'] == 'high' and [env['width'], env['height']] == [960, 540]
    assert env['webgl'].startswith('WebGL 2.0')
    assert [row['key'] for row in report['frames']] == list(VIEWS)
    for row in report['frames']:
        key = row['key']
        spec = VIEWS[key]
        assert row['spec'] == spec and row['calls'] > 0 and row['triangles'] > 0
        assert row['stream']['pending'] == 0 and row['stream']['loaded'] > 0
        assert row['sha256'] == sha(folder/(key+'.png'))
        if spec.get('actor') == 'run':
            assert row['player'][-1] > 5.8
            assert abs(row['time'] - 1.25 - spec['ticks']/60) < 1e-7
        if spec.get('actor') == 'ped':
            assert row['cast']['marketPed'] == 1
        if key == 'nexo':
            assert row['equipment'] == 'revolver'
    return report


def pair(folders, key):
    frame = Image.new('RGB', (1936, 620), '#0C1318')
    draw = ImageDraw.Draw(frame)
    title = TITLES.get(key, 'Carrera')
    if key.startswith('carrera-'):
        title += '    /    paso ' + str(VIEWS[key]['ticks'])
    draw.text((18, 36), title, fill='#E6F0F3', font=HEAD, anchor='lm')
    frames = []
    for folder, x, label, color in zip(folders, (0, 976), ('Antes   /   v0.20.53', 'Ahora   /   v0.20.54'),
                                       ('#FFC992', '#95E8CA'), strict=True):
        draw.text((x+942, 37), label, fill=color, font=LABEL, anchor='rm')
        draw.rectangle((x, 76, x+959, 79), fill=color)
        with Image.open(folder/(key+'.png')) as src:
            assert src.size == (960, 540)
            image = src.convert('RGB')
            assert max(hi-lo for lo, hi in image.getextrema()) > 40
            frame.paste(image, (x, 80))
            frames.append(image)
    assert ImageChops.difference(*frames).getbbox(), key
    return frame


def compare(before, after, html, output):
    reports = [read(before, '0.20.53', BEFORE), read(after, '0.20.54', sha(html))]
    def settings(report):
        return {k:v for k,v in report['environment'].items() if k not in ('html', 'version')}

    assert settings(reports[0]) == settings(reports[1])
    output.mkdir(parents=True, exist_ok=True)
    run, files = [], {}
    for a, b in zip(*[r['frames'] for r in reports], strict=True):
        key = a['key']
        for field in ('key', 'spec', 'eye', 'target', 'time', 'player', 'actor', 'equipment', 'car'):
            assert a[field] == b[field], (key, field)
        frame = pair((before, after), key)
        if key.startswith('carrera-'):
            run.append(frame.resize((1452,465), Image.Resampling.LANCZOS))
        else:
            name = key+'.webp'
            frame.save(output/name, quality=90)
            files[name] = sha(output/name)
    run[0].save(output/'carrera.webp', save_all=True, append_images=run[1:], duration=260,
                quality=84, loop=0)
    files['carrera.webp'] = sha(output/'carrera.webp')
    for file in files:
        with Image.open(output/file) as image:
            assert image.n_frames == (len(run) if file == 'carrera.webp' else 1)
            for n in range(image.n_frames):
                image.seek(n)
                image.load()
    report = dict(before=reports[0], after=reports[1], webpSha256=files)
    (output/'mediciones.json').write_text(json.dumps(report, ensure_ascii=False, allow_nan=False)+'\n')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ['before', 'after', 'html', 'output']:
        parser.add_argument(name, type=Path)
    compare(**vars(parser.parse_args()))
