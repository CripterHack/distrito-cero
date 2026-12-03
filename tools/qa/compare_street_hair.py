"""Compare registered street captures and isolate the two native player hair batches."""
import argparse
from hashlib import sha256
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from capture_street_hair import PROFILES, SAVES
from compare_face_cast import image
from compose_cast_lighting import changed
from compose_player_comparison import PAPER, label

# Native (left, top, right, bottom) coordinates in the 852 × 744 street framebuffer.
VIEWS = {
    'day-crown': ('Coronilla a tres cuartos', 'coronilla.webp', (160, 162, 668, 630)),
    'day-whorl': ('El remolino desde arriba', 'remolino.webp', (176, 124, 670, 658)),
    'raking-crown': ('Cabello con luz rasante', 'rasante.webp', (160, 162, 668, 630)),
    'day-street': ('El reparto del Mercado', 'calle.webp', (104, 68, 716, 694)),
}
MATCH = ('shot', 'light', 'look', 'time', 'player', 'resident', 'visits')
SWATCH = (4, 4, 52, 52)
WHORL = (356, 298, 476, 424)


def acquisitions(left, right):
    keys = [f'{profile}-{view}' for profile in PROFILES for view in VIEWS]
    names = {*keys, *(key+'-control' for key in keys), 'residente'}
    for key in ('stage', 'environment', 'chromium'):
        if left[key] != right[key]:
            raise ValueError('Capture conditions changed: ' + key)
    for report in (left, right):
        frames = report['frames']
        if set(frames) != names:
            raise ValueError('Street frame inventory differs')
        for profile in PROFILES:
            look = json.loads((SAVES/(profile+'.json')).read_bytes())['data']['identity']['look']
            for view in VIEWS:
                key = f'{profile}-{view}'
                frame, control = frames[key], frames[key+'-control']
                if (frame['look'] != look or frame['visits'] != {'player':1,'resident':1} or
                    control.get('colorControl') != {'hidden':'playerHair','instances':2} or
                    any(frame[field] != control[field] for field in MATCH)):
                    raise ValueError('Hair color pass or saved look differs: ' + key)
                expected = {f"groom_{look['hairStyle']}_0_{layer}" for layer in ('root', 'locks')}
                if set(n for n in frame['geometry']['player'] if n.startswith('groom_')) != expected:
                    raise ValueError('Unexpected native groom: ' + key)
    for name in sorted(names):
        if any(left['frames'][name][k] != right['frames'][name][k] for k in MATCH):
            raise ValueError('Camera, pose, identity or light changed: ' + name)
    return keys


def sheet(title, columns, versions, crop, path):
    x0, y0, x1, y1 = crop
    width, height = x1 - x0, y1 - y0
    gap, top, band, margin = 12,59,32,18
    size = (2 * margin + len(columns) * (width + gap) - gap,
            top + len(versions) * (band + height + gap) - gap + margin)
    out = Image.new('RGB', size, PAPER)
    draw = ImageDraw.Draw(out)
    label(draw,(margin,10),title,30,True)
    for col,(caption,pair) in enumerate(columns):
        for row,(version,photo) in enumerate(zip(versions,pair)):
            x = margin + col*(width+gap)
            y = top + row*(height+band+gap)
            label(draw,(x,y),f'{caption} · v{version}',17,True)
            out.paste(photo.crop(crop),(x,y+band))
    out.save(path, lossless=True, method=5)
    with Image.open(path) as saved:
        if not np.array_equal(np.asarray(saved.convert('RGB')), np.asarray(out)):
            raise ValueError('Lossless gallery pixels changed: ' + str(path))


def statistics(photos, controls):
    masks = [changed(np.asarray(p), np.asarray(c), 5) for p,c in zip(photos, controls)]
    # Compare exactly the same interior pixels in both releases. Keep the edge and skin
    # out of these swatches so a moved silhouette cannot inflate fine surface contrast.
    both = masks[0] & masks[1]
    interior = np.asarray(Image.fromarray(both.astype('uint8')*255).filter(ImageFilter.MinFilter(9))) > 0
    if interior.sum() < 50:
        raise ValueError('Not enough common interior hair pixels')
    material = []
    for photo, mask in zip(photos,masks):
        ys,xs = np.nonzero(mask)
        tone = photo.convert('L')
        high,low = [np.asarray(tone.filter(ImageFilter.GaussianBlur(radius)),dtype=float) for radius in (2,8)]
        luma = np.asarray(tone,dtype=float)
        material.append({
            'coverage': int(mask.sum()),
            'bounds': [int(xs.min()), int(ys.min()), int(xs.max()+1), int(ys.max()+1)],
            'interiorMeanY8': round(float(luma[interior].mean()), 3),
            'meanAbsY8MinusBlur2': round(float(np.abs(luma-high)[interior].mean()), 3),
            'meanAbsBlur2MinusBlur8': round(float(np.abs(high-low)[interior].mean()), 3),
        })
    return {'colorPassDifferenceThreshold':5,'interiorPixels':int(interior.sum()),
            'coverageIoU':round(float(both.sum()/(masks[0]|masks[1]).sum()),5),'samples':material}


def temple_coverage(photos, controls):
    """Keep the source-pixel columns and v0.20.34 temple margin fixed for both releases."""
    difference = [np.abs(np.asarray(photo, dtype=np.int16) - np.asarray(control, dtype=np.int16)).max(axis=2)
                  for photo, control in zip(photos, controls)]
    columns = np.arange(462, 520)
    # Search down toward the temple in each column of the original haircut.
    band = difference[0][330:550, columns] > 25
    if not np.all(band.any(axis=0)):
        raise ValueError('Temple reference edge missing')
    margin = 549 - band[::-1].argmax(axis=0)
    levels = (9, 19, 39)
    samples = []
    for delta in difference:
        fractions = []
        for height in levels:
            rows = margin[:, None] - np.arange(height, height + 4)
            fractions.append(round(float(np.mean(delta[rows, columns[:, None]] > 22)), 4))
        samples.append(fractions)
    return {'columns': [462, 520], 'referenceMarginThreshold': 25, 'threshold': 22,
            'bandHeight': 4, 'pixelsAboveMargin': levels, 'coverage': samples}


def compare(before, after, out):
    out.mkdir(parents=True,exist_ok=True)
    dirs = (before,after)
    reports = [json.loads((d/'report.json').read_bytes()) for d in dirs]
    keys = acquisitions(*reports)
    versions = [r['version'] for r in reports]
    photos = {k:[image(d,k,r['frames'][k]) for d,r in zip(dirs,reports)] for k in reports[0]['frames']}
    metrics = {}
    for name,pair in photos.items():
        if not np.array_equal(*[np.asarray(p.crop(SWATCH)) for p in pair]):
            raise ValueError('Unmatched background swatch: '+name)
        if name in keys:
            controls = photos[name+'-control']
            metrics[name] = statistics(pair,controls)
            if name.endswith('-day-crown'):
                metrics[name]['temple'] = temple_coverage(pair, controls)
            if name.endswith('-whorl'):
                exposed = []
                for photo, control in zip(pair, controls):
                    hair = changed(np.asarray(photo.crop(WHORL)), np.asarray(control.crop(WHORL)), 5)
                    y,x = np.nonzero(~hair)
                    bounds = None
                    if x.size:
                        bounds = [WHORL[0] + int(x.min()), WHORL[1] + int(y.min()),
                                  WHORL[0] + int(x.max()) + 1, WHORL[1] + int(y.max()) + 1]
                    exposed.append({'pixelsMatchingBareScalp':int(len(x)),'bounds':bounds})
                metrics[name]['whorlInterior'] = {'box':WHORL,'samples':exposed}
    resident = [np.asarray(photo) for photo in photos['residente']]
    resident_changed = int(changed(*resident, 0).sum())
    if resident_changed:
        raise ValueError(f'Resident reference has {resident_changed} changed pixels')
    products = []
    for view,(title,filename,box) in VIEWS.items():
        sheet(title,[(name,photos[f'{slug}-{view}']) for name,slug in zip(('Nómada','Aurora'),PROFILES)],
              versions,box,out/filename)
        products.append(filename)
    current = [('Nómada', [photos['nomada-urbano-day-crown'][1]]),
               ('Residente del Mercado', [photos['residente'][1]]),
               ('Aurora', [photos['aurora-entallado-day-crown'][1]])]
    sheet('El reparto a la luz del día',current,versions[1:],VIEWS['day-crown'][2],out/'reparto.webp')
    products.append('reparto.webp')
    output = {'builds':dict(zip(versions,reports)),'hair':metrics,'backgroundSwatch':SWATCH,
              'residentFrameSize':photos['residente'][0].size,'residentChangedPixels':resident_changed,
              'files':{name:sha256((out/name).read_bytes()).hexdigest() for name in products}}
    (out/'mediciones.json').write_text(json.dumps(output,separators=(',',':'))+'\n')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--before',type=Path,required=True)
    parser.add_argument('--after',type=Path,required=True)
    parser.add_argument('--output',type=Path,required=True)
    args = parser.parse_args()
    compare(args.before,args.after,args.output)
