"""Inspect the near resident at −50° under the cast's 12° raking light."""
import argparse
import base64
from hashlib import sha256
import json
from pathlib import Path
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from captura import PHOTO, PREPARE, SCRIPT, SETUP, SHOT, launch_options, load_page, sync_playwright
from capture_cast_lighting import SET_LIGHT

PHASES = {'open': (0, 0), 'half': (.5, 0), 'closed': (1, 0), 'left': (1, -1), 'right': (1, 1)}
BANDS = {'supraorbitalSkin': (383, 395), 'openLash': (403, 411), 'unfoldedLid': (415, 426)}
PREFIX = '-50-lod0-'


def capture(html, out):
    raw = html.read_bytes()
    # Keep the same eye height, lens and distance as the frontal control.
    # Fix the player, pose and light when testing opposite gaze at full closure.
    assert PHOTO.count('optical?0:.23') == 1 and SHOT.count('a[6]=[a[6][0],1-opts.closure,a[6][2]]') == 1
    profile = SHOT.replace('optical?0:.23', 'optical?(-50*Math.PI/180):.23').replace(
        'a[6]=[a[6][0],1-opts.closure,a[6][2]]',
        'a[6]=[1+opts.gaze*DC.MarketPedEyes.gaze.maxShift,1-opts.closure,a[6][2]]')
    errors = []
    out.mkdir(parents=True, exist_ok=False)
    with sync_playwright() as pw, pw.chromium.launch(**launch_options()) as browser:
        page = load_page(browser, raw.decode(), errors)
        page.evaluate(SETUP)
        page.evaluate(PREPARE)
        page.evaluate(SCRIPT.read_text())
        page.evaluate(SET_LIGHT, 'raking')
        for name, (closure, gaze) in PHASES.items():
            frame = page.evaluate(profile, dict(view='detail0', angle=0, neutral=False, reset=True,
                                                closure=closure, gaze=gaze))
            (out / (PREFIX + name + '.png')).write_bytes(base64.b64decode(frame['png']))
    assert not errors, errors
    return measure(out, html)


def measure(directory, html):
    images = {}
    hashes = {}
    samples = {}
    for name in PHASES:
        source = directory / (PREFIX + name + '.png')
        hashes[name] = sha256(source.read_bytes()).hexdigest()
        images[name] = np.asarray(Image.open(source).convert('RGB')).astype('int16')
        luma = images[name] @ [.2126, .7152, .0722]
        samples[name] = {band: round(float(np.median(luma[top:bottom, 653:667])), 2)
                         for band, (top, bottom) in BANDS.items()}
    assert np.array_equal(images['left'], images['right']) and np.array_equal(images['closed'], images['right'])
    change = np.max(np.abs(images['closed'] - images['open']), axis=2)
    yy, xx = np.where(change)
    assert len(xx) > 0
    return {'htmlSha256': sha256(html.read_bytes()).hexdigest(), 'pngSha256': hashes, 'medianLuminance': samples,
            'openToClosed': {'changedPixels': len(xx), 'maxRGB': int(change.max()),
                             'boundsXYXYExclusive': [int(xx.min()), int(yy.min()), int(xx.max()+1), int(yy.max()+1)]},
            'oppositeClosedGazesMaxRGB': 0}


def compare(old, new, old_html, new_html, output):
    records = [measure(old, old_html), measure(new, new_html)]
    a, b = records
    assert a['pngSha256']['open'] == b['pngSha256']['open']
    reference = b['medianLuminance']['open']
    threshold = (reference['supraorbitalSkin'] + reference['openLash']) / 2
    assert a['medianLuminance']['closed']['unfoldedLid'] < threshold
    assert b['medianLuminance']['closed']['unfoldedLid'] > threshold
    info = {'cameraAzimuthDegrees': -50, 'rakingLightElevationDegrees': 12, 'imageSize': [852, 744],
            'columnsExclusive': [653, 667], 'rowsExclusive': BANDS,
            'originalLidStrip': a, 'exposedDonorSkin': b}
    output.mkdir(exist_ok=True, parents=True)
    (output / 'mediciones.json').write_text(json.dumps(info, indent=2) + '\n')
    crop = (540, 345, 785, 480)
    w, h = crop[2]-crop[0], crop[3]-crop[1]
    margin, gutter, caption = 14, 6, 27
    canvas = Image.new('RGB', (2*margin+3*w+2*gutter, 2*margin+2*(h+caption)+gutter), '#171a1f')
    draw = ImageDraw.Draw(canvas)
    font = ImageFont.truetype('DejaVuSans.ttf', 15)
    for row, (directory, label) in enumerate(((old, 'Primera prueba'), (new, 'Piel desplegada'))):
        for col, (name, title) in enumerate((('open', 'Abierto'), ('half', 'Medio cierre'), ('closed', 'Cerrado'))):
            x, y = margin+col*(w+gutter), margin+row*(h+caption+gutter)
            draw.text((x, y), label + ' · ' + title, font=font, fill='#edf0ef')
            image = Image.open(directory / (PREFIX + name + '.png')).convert('RGB')
            canvas.paste(image.crop(crop), (x, y+caption))
    canvas.save(output / 'rasante.webp', lossless=True, method=6)
    assert np.array_equal(np.asarray(canvas), np.asarray(Image.open(output / 'rasante.webp')))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    cmd = parser.add_subparsers(dest='action', required=True)
    shot = cmd.add_parser('capturar')
    shot.add_argument('html', type=Path)
    shot.add_argument('output', type=Path)
    comp = cmd.add_parser('comparar')
    for key in ('old', 'new', 'old_html', 'new_html', 'output'):
        comp.add_argument(key, type=Path)
    args = parser.parse_args()
    if args.action == 'capturar':
        record = capture(args.html, args.output)
        (args.output / 'mediciones.json').write_text(json.dumps(record, indent=2) + '\n')
    else:
        compare(args.old, args.new, args.old_html, args.new_html, args.output)
