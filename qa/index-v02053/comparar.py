"""Compara las tomas de perfil y la pulsación del índice derecho."""
import argparse
from hashlib import sha256
import json
from math import isfinite
from pathlib import Path
import struct

from PIL import Image, ImageDraw, ImageFont
from indice import IDS, TICKS

OLD, NEW = '0.20.52', '0.20.53'
HTML = {
    OLD: '4b92ae38ecc3d6c2edf67911d87e5d8b140824b6f5c2ec3badd1e1f9296082a8',
    NEW: 'add98ee0de632fe976ea3001a6c90ad6a6576ac84ebd7b015b7d227a9052b7b8',
}
LABELS = dict(rifle='Horizonte y Kestrel', sniper='Precisión Faro',
              gauss='Cañón Gauss', emp='Emisor EMP')
PAPER, INK, MUTED = '#10191c', '#f8f8f4', '#b9ccd0'
COLUMNS = [(20, '#ffbf79', 'Antes   /   v'+OLD), (764, '#84e8c8', 'Ahora   /   v'+NEW)]
TITLE = ImageFont.truetype('DejaVuSans-Bold.ttf', 28)
LABEL = ImageFont.truetype('DejaVuSans-Bold.ttf', 22)
BODY = ImageFont.truetype('DejaVuSans.ttf', 20)


def read(folder, version):
    report = json.loads((folder/'report.json').read_text())
    assert report['version'] == version
    assert report['environment']['quality'] == 'high' and report['environment']['drawingBuffer'] == [720, 624]
    assert report['environment']['version'].startswith('WebGL 2.0')
    assert report['html'] == HTML[version]
    for extra in ('-revolver', '-apoyo'):
        additional = json.loads((folder.with_name(folder.name+extra)/'report.json').read_text())
        for field in ('version', 'environment', 'html'):
            assert report[field] == additional[field]
        report['frames'].extend(additional['frames'])
    expected = [f'{item}_perfil' for item in IDS] + ['rifle_plano', 'rifle_bajo', 'rifle_13']
    expected += [f'paso{tick}' for tick in TICKS] + ['revolver_0', 'revolver_5', 'tambor_52']
    assert [r['key'] for r in report['frames']] == expected
    for row in report['frames']:
        key = row['key']
        revolver = row['selected'] == 'revolver'
        if revolver:
            assert abs(row['drumY']-(-.025 if version == OLD else 0)) < 1e-7
        else:
            assert row.pop('drumY', None) is None
        file = shot(folder, key)
        assert row['sha256'] == sha256(file.read_bytes()).hexdigest(), key
        with Image.open(file) as im:
            assert im.size == (720, 624)
            im.verify()
        case = row['case']
        assert not row['glError'] and row['camera']['fov'] == .62
        assert row['selected'] == row['visible'] == case['sample']['weapon']
        assert abs(row['progress']-case['sample']['reload']) < 1e-8
        assert abs(row['skin'][1]-row['rootY']+.042) < 1e-8
        assert row['tick'] == case['tick'] and 0 <= row['trigger'] <= 1
        if row['tick'] is None:
            assert row['stage'] == 'Recargar' and row['reloadId'] == row['selected']
            assert abs(row['progress']-(.13 if key == 'rifle_13' else .52)) < 1e-8
        else:
            assert row['shots'] == int(row['tick'] > 0)
            assert row['loaded'] + row['shots'] == (6 if revolver else 30)
        assert set(row['gaps']) == set(row['points']) == {'guard', 'trigger', 'drum' if revolver else 'magazine'}
        assert all(map(isfinite, row['gaps'].values())) and all(map(isfinite, row['bones']))
        row['palette'] = sha256(struct.pack('<784f', *row['bones'])).hexdigest()
    return report


def shot(folder, key):
    if key == 'tambor_52':
        folder = folder.with_name(folder.name+'-apoyo')
    if key.startswith('revolver'):
        folder = folder.with_name(folder.name+'-revolver')
    return folder/(key+'.png')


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


def distance(row, metric):
    return f"{row['gaps'][metric]:.2f} mm".replace('.', ',').replace('-', '−')


def pair(image, draw, guides, y, key, title, metric, label, trim=None):
    for (x, color, _), (folder, rows) in zip(COLUMNS, guides, strict=True):
        row = rows[key]
        with Image.open(shot(folder, key)) as photo:
            frame = photo.convert('RGB')
            if trim:
                frame = frame.crop((0, trim[0], frame.width, trim[1]))
            image.paste(frame, (x, y))
        text = title or 'Guardamonte   '+distance(row, 'guard')
        draw.text((x, y+frame.height+9), text, font=BODY, fill=INK)
        draw.text((x+720, y+frame.height+8), label+'   '+distance(row, metric), font=LABEL, fill=color, anchor='ra')


def reloads(guides):
    image, draw = sheet('El índice al recargar', 'Fusil Horizonte    /    Mano derecha',
                        'La primera pareja mide el cruce con el cargador. Las dos siguientes muestran la retirada de la pieza al 52 %.',
                        2180)
    for i, (key, title) in enumerate([('rifle_13', 'Nómada   /   13 %'), ('rifle_bajo', 'Nómada   /   52 %'),
                                      ('rifle_plano', 'Aurora   /   52 %')]):
        metric, label = ('magazine', 'Cargador') if i == 0 else ('guard', 'Guardamonte')
        pair(image, draw, guides, 144+682*i, key, title, metric, label)
    return image


def profiles(guides):
    image, draw = sheet('El índice y el guardamonte', 'Cinco equipos    /    Recarga al 52 %',
                        'Distancia mínima de los vértices del índice derecho a la barra inferior. El signo negativo indica penetración.',
                        2014)
    # La misma zona de agarre de Horizonte y Kestrel comparte cámara y postura.
    for _, rows in guides:
        for field in ('camera', 'mount', 'gaps', 'palette'):
            assert rows['rifle_perfil'][field] == rows['smg_perfil'][field], field
    for i, item in enumerate(LABELS):
        actor = 'Aurora' if item in ('gauss', 'emp') else 'Nómada'
        pair(image, draw, guides, 144+470*i, item+'_perfil', LABELS[item]+'   /   '+actor,
             'guard', 'Guardamonte', (125, 535))
    return image


def revolver(guides):
    image, draw = sheet('Las dos manos y el tambor', 'Revólver Nexo    /    Nómada',
                        'La medida corresponde al tambor de dieciséis caras. El cambio del dedo y el de la pieza se ven juntos.',
                        2188)
    for i, title in enumerate(['Apuntado   /   paso 0', 'Pulsación   /   paso 5']):
        pair(image, draw, guides, 144+682*i, 'revolver_'+str(5*i), title, 'drum', 'Tambor')
    pair(image, draw, guides, 1508, 'tambor_52', 'Recarga al 52 %   /   mano izquierda', 'drum', 'Tambor')
    return image


def sequence(guides, tick):
    phase = 'Apuntar' if not tick else 'Pulsar' if tick <= 5 else 'Soltar'
    image, draw = sheet('El índice al disparar', 'Fusil Horizonte    /    Nómada',
                        f'Paso {tick} de 18    ·    {phase}    ·    Un disparo    ·    Simulación a 60 Hz y reproducción ralentizada por muestras',
                        854)
    pair(image, draw, guides, 144, f'paso{tick}', None, 'trigger', 'Gatillo')
    draw.rectangle((20, 825, 1484, 828), fill='#36494c')
    for n in TICKS:
        x = 20+round(1464*n/TICKS[-1])
        r = 7 if n == tick else 4
        draw.ellipse((x-r, 827-r, x+r, 827+r), fill=INK if n == tick else MUTED)
    return image


def compare(before, after, output):
    reports = [read(before, OLD), read(after, NEW)]
    assert reports[0]['environment'] == reports[1]['environment']
    guides = [(folder, {row['key']: row for row in report['frames']})
              for folder, report in zip((before, after), reports, strict=True)]
    for a, b in zip(*(r['frames'] for r in reports), strict=True):
        key = a['key']
        for field in ['key', 'case', 'camera', 'tick', 'trigger', 'time', 'stage', 'progress', 'shots',
                      'loaded', 'visible', 'skin', 'rootY', 'magazine']:
            assert a[field] == b[field], (key, field)
        for field in ['origin', 'axes']:
            assert a['mount'][field] == b['mount'][field], (key, field)
        changed = [n for n in range(49) if a['bones'][16*n:16*n+16] != b['bones'][16*n:16*n+16]]
        expected = [34, 35, 36, 46, 47, 48]  # Índice y pulgar derechos.
        if key == 'tambor_52':
            expected = [5, 6, 7, *range(19, 34), *expected]  # También el brazo y la mano izquierdos.
        assert changed == expected, (key, changed)
        b['changedBones'] = changed
        for row in (a, b):
            del row['bones']
        assert a['sha256'] != b['sha256'] and min(b['gaps'].values()) >= 0, key
        if key in ('paso5', 'revolver_5'):
            assert a['gaps']['trigger'] < 0 and b['gaps']['trigger'] <= 1.5, key
            assert b['points']['trigger']['bone'] == 'index2R', key
        if key == 'tambor_52':
            assert b['gaps']['drum'] <= 1.5 and b['points']['drum']['bone'].endswith('L')
        elif a['tick'] in (None, 0):
            assert a['gaps']['guard'] < 0 and b['gaps']['guard'] <= 1.5, key
            assert b['points']['guard']['bone'] == 'index2R', key
            assert b['gaps']['trigger'] > 10, key
        if key == 'rifle_13':
            assert a['gaps']['magazine'] < 0, key
    output.mkdir(parents=True, exist_ok=True)
    reloads(guides).save(output/'recarga.webp', quality=92)
    profiles(guides).save(output/'equipos.webp', quality=92)
    revolver(guides).save(output/'revolver.webp', quality=92)
    frames = [sequence(guides, t) for t in TICKS]
    delays = [(b-a)*160 for a, b in zip(TICKS, TICKS[1:])]+[900]
    frames[0].save(output/'pulsacion.webp', save_all=True, append_images=frames[1:],
                   duration=delays, quality=91, loop=0)
    hashes = {}
    for name in ['recarga.webp', 'equipos.webp', 'revolver.webp', 'pulsacion.webp']:
        path = output/name
        with Image.open(path) as im:
            assert im.n_frames == (len(TICKS) if name == 'pulsacion.webp' else 1)
            for i in range(im.n_frames):
                im.seek(i)
                im.load()
        hashes[name] = sha256(path.read_bytes()).hexdigest()
    data = dict(before=reports[0], after=reports[1], durationMs=delays, webpSha256=hashes)
    (output/'mediciones.json').write_text(json.dumps(data, ensure_ascii=False, allow_nan=False)+'\n')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before', type=Path)
    parser.add_argument('after', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    compare(args.before, args.after, args.output)
