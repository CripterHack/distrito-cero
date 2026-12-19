"""Contrasta las dos versiones del juego, conserva métricas y compone la galería."""
import argparse
from hashlib import sha256
import json
from math import sin, cos
from pathlib import Path
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageSequence

from tomas import ROOT, MATRIX, PHASES, cases
sys.path.insert(0, str(ROOT / 'qa/sleeves-v02045'))
from galeria import pair, measure, RESIDENT, CAST_FACE
from comparar import difference
from compose_player_comparison import label, PAPER, MUTED

VERSIONS = ('0.20.45', '0.20.46')
PRIOR = ROOT / 'qa/sleeves-v02045/mediciones.json'
# Cajas de 512 píxeles de ancho para comparar las dos zonas sin reescalar.
CROPS = {'cuello': (78, 199, 590, 415), 'apoyo': (162, 288, 674, 612)}
TITLES = {'cuello': 'Vista posterior   /   Cuello y hombro izquierdo',
          'apoyo': 'Contrapicado   /   Muñeca de apoyo'}
DETAILS = {
    'nomada_dorso_2': ('Nómada   /   Hombro izquierdo', (86, 164, 598, 386)),
    'nomada_frente_2': ('Nómada   /   Vista frontal de la muñeca', (149, 280, 661, 502)),
    'light_apoyo_2': ('Nómada   /   Perfil ligero   ·   −65', (188, 244, 700, 466)),
    'extreme_apoyo_2': ('Nómada   /   Perfil extremo   ·   +100', (188, 244, 700, 466)),
    'aurora_apoyo_2': ('Aurora   /   Corte entallado   ·   −10', (188, 244, 700, 466)),
}
# Controles fuera de las dos zonas. Coordenadas desde la esquina superior izquierda.
STREET = (568, 438, 1080, 624)
# CAST_FACE, la caja histórica, abarca parte del cuello de tela a la altura de los hombros.
HEAD = (*CAST_FACE[:3], 230)
SEAMS = {'collar': (670, 230, 920, 288),
         'screenLeftCuff': (620, 520, 746, 616), 'screenRightCuff': (910, 520, 1045, 616)}
CONTROLS = {'cuello': (146, 33, 214, 95), 'dorso': (239, 125, 299, 187),
            'apoyo': (566, 230, 633, 262), 'frente': (45, 20, 117, 83)}


def frames(folder):
    return json.loads((folder / 'capturas.json').read_bytes())


def compare(before, after, prior):
    old, new = map(frames, (before, after))
    assert (old['version'], new['version']) == VERSIONS
    assert old['html'] == prior['htmlSha256'][VERSIONS[0]]
    assert new['html'] == sha256((ROOT / 'index.html').read_bytes()).hexdigest()
    assert old['env'] == new['env'] and old['env']['quality'] == 'high'
    assert old['env']['version'].startswith('WebGL 2.0') and old['env']['drawingBuffer'] == [732, 624]
    return dict(environment=old['env'], seed=MATRIX['seed'], time=MATRIX['time'],
                htmlSha256={VERSIONS[0]: old['html'], VERSIONS[1]: new['html']},
                cropBoxes=CROPS, controlBoxes=CONTROLS, detailBoxes={k: v[1] for k, v in DETAILS.items()},
                profiles={}, frames={})


def individual(stats, folders, fitted=False):
    versions = [frames(f) for f in folders]
    for version, report in zip(VERSIONS, versions):
        assert report['version'] == version and report['html'] == stats['htmlSha256'][version]
        assert report['env'] == stats['environment']
    before = versions[0]['frames']
    presets = dict(stats['profiles'])
    profile = 'aurora' if fitted else 'nomada'
    presets[profile] = before[f'{profile}_apoyo_2']['case']['look']
    if fitted:
        assert presets['aurora']['build'] == -.1 and presets['aurora']['outfit'] == 1
    expected = dict(cases(presets, fitted))
    assert len(expected) == (2 if fitted else 18)
    assert all(r['frames'].keys() == expected.keys() for r in versions)
    photos = {}
    for key, case in expected.items():
        profile, view, percent = key.split('_')
        rows = [report['frames'][key] for report in versions]
        a, b = rows
        assert a['case'] == b['case'] == case, key
        for field in ('palette', 'equipment', 'appearance', 'parts', 'rootY', 'camera'):
            assert a[field] == b[field], (key, field)
        look = case['look']
        assert stats['profiles'].setdefault(profile, look) == look
        attrs = [look[k] for k in ('build', 'face', 'hairStyle', 'neck', 'neckLength', 'hairVolume')]
        np.testing.assert_array_equal(a['appearance'], np.float32([*attrs, look['browMatch'], 0]))
        assert a['parts'] == (['hero_pants', 'hero_jacket'] if fitted
                              else ['playerOutfit_jeans', 'playerOutfit_jacket'])
        eq = a['equipment']
        assert eq['selected'] == 'rifle' and eq['phase'] == 'Recargar' and set(eq['palms']) == {'L', 'R'}
        assert eq['magazine']['attachedToHand'] is False
        center = [4+case['focusX'], case['height'], 36+case['focusZ']]
        yaw, distance = case['yaw'], case['distance']
        eye = [center[0]+distance*sin(yaw), center[1]+case['lift'], center[2]+distance*cos(yaw)]
        assert a['camera']['target'] == center and a['camera']['fov'] == .62
        np.testing.assert_allclose(a['camera']['eye'], eye, atol=1e-10, rtol=0)
        assert a['palette'] == before[f'{profile}_apoyo_{percent}']['palette']
        photos[key] = shots = pair([f / (key+'.png') for f in folders], rows, (732, 624))
        control = measure(shots, CONTROLS[view])
        assert not control['maxRgb'], (key, control)
        record = dict(profile=profile, percent=float(percent), sample=case['sample'], daylight=case['daylight'],
                      equipment=eq, rootY=a['rootY'], parts=a['parts'], camera=a['camera'],
                      paletteSha256=a['palette'], pngSha256=[r['png'] for r in rows],
                      control=control, **difference(*shots))
        if view in CROPS:
            record['crop'] = measure(shots, CROPS[view])
        if key in DETAILS:
            record['detail'] = measure(shots, DETAILS[key][1])
        stats['frames'][key] = record
    if not fitted:
        for view in CROPS:
            sequence = [before[f'nomada_{view}_{p:g}'] for p in PHASES]
            assert len({r['palette'] for r in sequence}) == len(PHASES)
            assert all(r['camera'] == sequence[0]['camera'] for r in sequence)
    return photos


def street(stats, paths, prior):
    reports = [json.loads((p / 'reparto.json').read_bytes()) for p in paths]
    old, new = reports
    for version, r in zip(VERSIONS, reports):
        assert r['version'] == version and r['htmlSha256'] == stats['htmlSha256'][version]
        assert r['chromium'] == stats['environment']['browser']
    assert old['stage'] == new['stage'] and old['environment'] == new['environment']
    assert old['frames'].keys() == new['frames'].keys() == {'frente', 'giro'}
    source = old['frames']['frente']
    assert source['look'] == prior['cast']['look'] and source['look']['build'] == 1
    assert source['visits'] == {'player': 1, 'resident': 1}
    assert source['geometry']['resident'] == ['marketPed0']
    assert 'playerOutfit_jacket' in source['geometry']['player']
    assert source['shaderPrograms']['player'] == source['shaderPrograms']['resident']
    cast = dict(cropBox=STREET, residentBox=RESIDENT, faceBox=HEAD, legacyFaceBox=CAST_FACE,
                seamBoxes=SEAMS, environment=old['environment'],
                frames={}, **{k: v for k, v in source.items() if k != 'png'})
    result = {}
    for view in ('frente', 'giro'):
        rows = [r['frames'][view] for r in reports]
        assert rows[0]['png'] == prior['cast']['frames'][view]['pngSha256'][1]
        for row in rows:
            assert row.keys() == source.keys()
            assert all(row[k] == source[k] for k in source if k != 'png')
        result[view] = shots = pair([f / (view+'.png') for f in paths], rows, (1080, 624))
        resident, face = measure(shots, RESIDENT), measure(shots, HEAD)
        seams = {key: measure(shots, box) for key, box in SEAMS.items()}
        # Verificar también el resto del fotograma, más allá de los dos controles.
        masked = [image.copy() for image in shots]
        for image in masked:
            for box in SEAMS.values():
                image.paste(0, box)
        outside = difference(*masked)
        assert resident['maxRgb'] == face['maxRgb'] == outside['maxRgb'] == 0, view
        assert all(m['pixelsOver8'] > 0 for m in seams.values()), view
        cast['frames'][view] = dict(pngSha256=[r['png'] for r in rows], resident=resident, face=face,
                                    legacyFace=measure(shots, CAST_FACE), seams=seams, outsideSeams=outside,
                                    crop=measure(shots, STREET), **difference(*shots))
    for frontal, turned in zip(result['frente'], result['giro']):
        assert measure((frontal, turned), HEAD)['pixelsOver8'] > 0
    stats['cast'] = cast
    return result


def columns(draw, y):
    for i, version in enumerate(VERSIONS):
        label(draw, (26 + 526*i, y), 'v'+version, 20, True)


def motion(photos, percent):
    page = Image.new('RGB', (1090, 744), PAPER)
    draw = ImageDraw.Draw(page)
    label(draw, (26, 17), 'Nómada   /   Inicio de la recarga', 28, True)
    label(draw, (26, 56), 'Corte urbano   ·   Complexión −25   ·   Cámara fija', 18, color=MUTED)
    label(draw, (736, 27), f'{percent:g} %'.replace('.', ','), 23, True)
    for i, step in enumerate(PHASES):
        x = 842 + 46*i
        draw.rounded_rectangle((x, 36, x+36, 50), 4, fill='#207261' if step == percent else '#c3d1cd')
    columns(draw, 91)
    y = 121
    for view, box in CROPS.items():
        label(draw, (26, y), TITLES[view], 18, color=MUTED)
        y += 30
        for i, shot in enumerate(photos[f'nomada_{view}_{percent:g}']):
            page.paste(shot.crop(box), (26+526*i, y))
        y += box[3]-box[1]+12
    return page


def details(photos):
    page = Image.new('RGB', (1090, 102+len(DETAILS)*270+20), PAPER)
    draw = ImageDraw.Draw(page)
    label(draw, (26, 18), 'Vestuario   /   Recarga al 2 %', 28, True)
    columns(draw, 63)
    for row, (key, (title, rect)) in enumerate(DETAILS.items()):
        y = 102+270*row
        label(draw, (26, y), title, 18, color=MUTED)
        for col, image in enumerate(photos[key]):
            page.paste(image.crop(rect), (26+526*col, y+31))
    return page


def cast_panel(photos):
    page = Image.new('RGB', (1090, 976), PAPER)
    draw = ImageDraw.Draw(page)
    label(draw, (26, 15), 'Mercado   /   Residente y Nómada', 28, True)
    label(draw, (864, 24), 'v'+VERSIONS[1]+'   ·   Día', 18, True)
    page.paste(photos['giro'][1], (5, 67))
    columns(draw, 710)
    for col, shot in enumerate(photos['giro']):
        page.paste(shot.crop(STREET), (26+526*col, 744))
    label(draw, (26, 942), 'Bordes de las mangas con el jugador en reposo y la mirada hacia el residente.', 17, color=MUTED)
    return page


def publish(path, pages):
    options = dict(save_all=True, append_images=pages[1:], loop=0, duration=400) if len(pages) > 1 else {}
    pages[0].save(path, lossless=True, **options)
    with Image.open(path) as saved:
        assert saved.n_frames == len(pages)
        for actual, source in zip(ImageSequence.Iterator(saved), pages):
            assert actual.size == source.size and actual.convert('RGB').tobytes() == source.tobytes(), path
            if len(pages) > 1:
                assert actual.info['duration'] == 400


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('before', 'after', 'fitted_before', 'fitted_after', 'cast_before', 'cast_after', 'out'):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    prior = json.loads(PRIOR.read_bytes())
    stats = compare(args.before, args.after, prior)
    photos = individual(stats, (args.before, args.after))
    photos.update(individual(stats, (args.fitted_before, args.fitted_after), fitted=True))
    cast = street(stats, (args.cast_before, args.cast_after), prior)
    args.out.mkdir(parents=True, exist_ok=False)
    publish(args.out / 'detalle.webp', [details(photos)])
    publish(args.out / 'reparto.webp', [cast_panel(cast)])
    publish(args.out / 'recarga.webp', [motion(photos, p) for p in PHASES])
    (args.out / 'mediciones.json').write_text(json.dumps(stats, indent=2)+'\n')


if __name__ == '__main__':
    main()
