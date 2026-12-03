"""Compare registered native hair captures and keep the moving pixels at capture size."""
import argparse
from hashlib import sha256
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from compose_player_comparison import PAPER, INK, MUTED, label


def pixels(folder, filename, digest):
    data = (folder / filename).read_bytes()
    if sha256(data).hexdigest() != digest:
        raise ValueError(f'Capture fingerprint mismatch: {filename}')
    with Image.open(folder / filename) as image:
        return np.asarray(image.convert('RGB'), dtype=np.int16)


def frame(folder, name, metadata):
    arrays = [pixels(folder, name+'-'+key+'.png', metadata[key+'Sha256']) for key in ('visible', 'control')]
    colour, control = arrays
    mask = np.max(np.abs(colour-control), axis=2) > 6
    if not mask.any():
        raise ValueError(f'Groom invisible in {name}')
    return colour, mask


def bounds(mask):
    y, x = np.nonzero(mask)
    return [int(x.min()), int(y.min()), int(x.max())+1, int(y.max())+1]


def shared_orbit_interior(builds):
    # Sample the exact same screen pixels in all fourteen views and trim two pixels
    # around every edge to keep the changed hairline out of the luminance comparison.
    masks = [frames[f'orbit-{i:02}'][1] for frames in builds for i in range(7)]
    common = np.logical_and.reduce(masks)
    inner = np.asarray(Image.fromarray(common.astype('uint8') * 255).filter(ImageFilter.MinFilter(5))) > 0
    if not inner.any():
        raise ValueError('No shared interior of the crown in the two sweeps')
    return inner


def appearance(metadata, frames, inner):
    walking = [frames[f'walk-{i:02}'] for i in range(8)]
    orbit = [frames[f'orbit-{i:02}'] for i in range(7)]
    luma = np.array([.2126, .7152, .0722])
    changes = np.concatenate([np.abs((a[inner]-b[inner]) @ luma) for (a,_), (b,_) in zip(orbit[1:], orbit)])
    if metadata['frames']['walk-07']['visibleSha256'] != metadata['frames']['orbit-00']['visibleSha256']:
        raise ValueError('Same pose and camera did not produce the same pixels')
    if len({tuple(metadata['frames'][f'walk-{i:02}']['head']) for i in range(8)}) != 8:
        raise ValueError('The head did not move through all eight poses')
    lod = []
    for a,b in [('lod-00', 'lod-01'), ('lod-02', 'lod-03')]:
        data_a, data_b = metadata['frames'][a], metadata['frames'][b]
        if data_a['head'] != data_b['head'] or data_a['camera'] != data_b['camera']:
            raise ValueError('Distance control changed pose or optics')
        (_,mask_a), (_,mask_b) = frames[a], frames[b]
        lod.append({'levels':[data_a['lod'],data_b['lod']], 'distanceBeforeAfterM':[data_a['playerRange'],data_b['playerRange']],
                    'visiblePixels':[int(mask_a.sum()),int(mask_b.sum())],
                    'silhouetteXorPixels':int((mask_a ^ mask_b).sum()), 'boxes':[bounds(mask_a),bounds(mask_b)]})
    return {'htmlSha256':metadata['html'], 'walkingPixels':[int(mask.sum()) for _, mask in walking],
            'walkingBounds':[bounds(mask) for _, mask in walking], 'poseAndCameraRepeatIdentical':True,
            'orbitCommonPixels':int(inner.sum()), 'orbitSteps':len(orbit)-1,
            'orbitLumaDeltaP95':round(float(np.percentile(changes,95)),3), 'orbitLumaDeltaAbove8Percent':round(float((changes>8).mean()*100),3),
            'uploadedHeadWeightedVertices':metadata['boundVertices'], 'levelChanges':lod}


def movie(frames, destination):
    source = [f'walk-{i:02}' for i in range(8)] + [f'orbit-{i:02}' for i in range(7)]
    pages = []
    for name in source:
        page = Image.new('RGB', (574, 361), PAPER)
        draw = ImageDraw.Draw(page)
        label(draw,(15,9), 'Nómada en el Mercado',21,True,INK)
        label(draw,(15,39),'Marcha' if name.startswith('walk') else 'Giro de cámara con el personaje en pausa',14,False,MUTED)
        for column, version in enumerate(['v0.20.34','v0.20.35']):
            x = 15+276*column
            label(draw,(x,68),version,14,True)
            raw = Image.fromarray(frames[column][name][0].astype('uint8'))
            page.paste(raw.crop((106,126,374,388)), (x,91))
        pages.append(page)
    pages[0].save(destination, save_all=True, append_images=pages[1:], duration=[100]*8+[175]*6+[350], loop=0, lossless=True, method=4)
    with Image.open(destination) as check:
        if check.n_frames != len(pages) or any(not equal_frame(check, i, page) for i,page in enumerate(pages)):
            raise ValueError('Animated webp lost one or more native pixels')


def equal_frame(image, index, expected):
    image.seek(index)
    return np.array_equal(np.asarray(image.convert('RGB')), np.asarray(expected))


def compare(before, after, output):
    output.mkdir(parents=True, exist_ok=True)
    records = [json.loads((path/'capture.json').read_text()) for path in (before,after)]
    if any(records[0][key] != records[1][key] for key in ('renderer','chromium','save','stage')):
        raise ValueError('Stage, equipment or browser changed between builds')
    frames = []
    for path, record in zip((before,after),records):
        captures = {name:frame(path,name,metadata) for name,metadata in record['frames'].items()}
        frames.append(captures)
    inner = shared_orbit_interior(frames)
    summaries = [appearance(record, build, inner) for record, build in zip(records, frames)]
    for name, meta in records[0]['frames'].items():
        other = records[1]['frames'][name]
        for key in ('camera','groom','lod','slot','head','time','pos','phase','yaw','playerRange'):
            if meta[key]!=other[key]:
                raise ValueError(f'{name} differs in {key}')
        if name.startswith(('walk','orbit')) and not np.array_equal(frames[0][name][0][25:65,40:80], frames[1][name][0][25:65,40:80]):
            raise ValueError('Background registration changed in '+name)
    movie(frames,output/'movimiento.webp')
    result = {'stage':records[1]['stage'], 'renderer':records[1]['renderer'], 'chromium':records[1]['chromium'],
              'saveSha256':records[1]['save'], 'before':summaries[0], 'after':summaries[1],
              'walkPositions':[r['pos'] for n,r in records[1]['frames'].items() if n.startswith('walk')],
              'orbitCameras':[r['camera'] for n,r in records[1]['frames'].items() if n.startswith('orbit')]}
    (output/'mediciones.json').write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n')


if __name__ == '__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ['before','after','output']:
        parser.add_argument('--'+name,required=True,type=Path)
    args=parser.parse_args()
    compare(args.before,args.after,args.output)
