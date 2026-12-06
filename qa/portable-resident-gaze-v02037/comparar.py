"""Check the six actual GLBs and their Blender renders, then assemble the two-LOD comparison."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import map_coordinates

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools'))
from export_market_resident import image, module_data, orbital_patches, orbital_sheet
from prepare_market_eyes import SOURCE, accessor, frontal_uv
from skinned_glb import read_glb, rgb_image

POSES = ('negativo', 'neutro', 'positivo')


def inspect(path):
    doc, data = read_glb(path)
    material = doc['materials'][doc['meshes'][0]['primitives'][0]['material']]
    base = material['pbrMetallicRoughness']['baseColorTexture']
    pigment = doc['images'][doc['textures'][base['index']]['source']]['bufferView']
    def view(i):
        v = doc['bufferViews'][i]
        start = v.get('byteOffset', 0)
        return data[start:start + v['byteLength']]
    common = [sha256(view(i)).hexdigest() for i in range(len(doc['bufferViews'])) if i != pigment]
    accessors = (doc['meshes'], doc['accessors'], doc['skins'], doc['animations'], doc['materials'])
    return doc, common, accessors, rgb_image(view(pigment))


def donor_reference():
    """Render the unsimplified donor's own UVs with the same neutral street pigment."""
    width, height, scale = 540, 160, 4000
    original, binary = read_glb(SOURCE)
    primitive = original['meshes'][0]['primitives'][0]
    pos = accessor(original, binary, primitive['attributes']['POSITION'])
    uv = accessor(original, binary, primitive['attributes']['TEXCOORD_0'])
    faces = accessor(original, binary, primitive['indices']).reshape(-1, 3)
    triangles = pos[faces]
    faces = faces[(triangles[:, :, 1].max(1) > 1.69) & (triangles[:, :, 1].min(1) < 1.74) &
                  (triangles[:, :, 2].max(1) > .015)]
    xy = pos[:, :2].astype(float)*[scale, -scale] + [width/2-.5, height/2+1.716*scale-.5]
    _, coordinates = frontal_uv(pos, uv, faces, xy, width, height)
    eyes = module_data('market-ped-eyes.js', 'DC.MarketPedEyes=Object.freeze(', ');')
    maps = module_data('player-outfit-materials.js', 'DC.PlayerOutfitMaps=Object.freeze(', ');')
    def sample(texture, pixels):
        return np.column_stack([map_coordinates(c.astype(float), pixels.T[::-1], order=1, mode='nearest')
                                for c in texture.transpose(2, 0, 1)])
    rgb = sample(image(maps['color']), coordinates.reshape(-1, 2)*1024-.5).reshape(height, width, 3)
    for origin, patch in orbital_patches(eyes, orbital_sheet(eyes)):
        local = coordinates*eyes['sourceSize'] - origin
        selected = ((local >= 0) & (local < eyes['extent'])).all(axis=2)
        sample_patch = patch.astype(float)
        sample_patch[:, :, :3] *= sample_patch[:, :, 3:]/255
        rgba = sample(sample_patch, local[selected]-.5)
        rgb[selected] = rgb[selected]*(1-rgba[:, 3:]/255) + rgba[:, :3]
    return np.rint(rgb).clip(0,255).astype(np.uint8)


def displacement(reference, moving, center):
    # Both iris interiors are sampled at the eye line, in the registered frontal view.
    # Search translation in the second photograph using a zero-mean RGB template.
    neutral = reference[75:85, center-22:center+22].astype(float)
    neutral -= neutral.mean(axis=(0, 1))
    costs = []
    for dx in range(-20, 21):
        other = moving[75:85, center-22+dx:center+22+dx].astype(float)
        other -= other.mean(axis=(0, 1))
        denom = np.linalg.norm(neutral) * np.linalg.norm(other)
        costs.append(float(np.sum(neutral * other) / denom))
    i = int(np.argmax(costs))
    return {'pixels': i - 20, 'correlation': round(costs[i], 5)}


def main(models, renders, historical, output):
    output.mkdir(parents=True, exist_ok=True)
    metrics = {'camera':{'width':540, 'height':160, 'widthMetres':.135, 'eyeLineMetres':1.716},
               'lods':[]}
    donor = donor_reference()
    board = Image.new('RGB', (5 * 540 + 64, 2 * 160 + 122), (33, 32, 33))
    draw = ImageDraw.Draw(board)
    regular = ImageFont.truetype('DejaVuSans.ttf', 19)
    for col, label in enumerate(('Donante · al frente', 'v0.20.36 · al frente', 'v0.20.37 · hacia −X', 'v0.20.37 · al frente', 'v0.20.37 · hacia +X')):
        draw.text((16 + col * 548, 10), label, font=regular, fill='white')
    for lod in (0, 1):
        name = f'residente-mercado-lod{lod}.glb'
        neutral_path = models / 'neutro' / f'lod{lod}' / name
        _, common, structure, neutral = inspect(neutral_path)
        source_old = historical / f'lod{lod}' / name
        old_doc, _, _, old = inspect(source_old)
        record = {'level':lod, 'unchangedOtherBufferViewsBetweenPoses':len(common),
                  'oldSha256':sha256(source_old.read_bytes()).hexdigest(),
                  'oldTriangles':sum(old_doc['accessors'][p['indices']]['count'] // 3
                                     for p in old_doc['meshes'][0]['primitives']),
                  'neutralAtlasIdenticalToV036':np.array_equal(old, neutral), 'poses':{}}
        reference = np.asarray(Image.open(renders / f'lod{lod}-neutro.png').convert('RGB'))
        yy, xx = np.mgrid[:160,:540]
        outside = np.ones((160,540), dtype=bool)
        for center in (134,406):
            outside &= (abs(yy - 80) > 35) | (abs(xx - center) > 91)
        top = 40 + lod * 204
        board.paste(Image.fromarray(donor), (16, top))
        original = Image.open(renders / f'lod{lod}-v036.png').convert('RGB')
        board.paste(original, (16 + 548, top))
        record['neutralAperturesAgainstDonor'] = []
        for center in (134, 406):
            roi = np.s_[60:99, center-46:center+46, :]
            source = donor[roi].astype(float)
            measure = {'area':[center-46, 60, 92, 39]}
            for version, target in (('v036', np.asarray(original)), ('v037', reference)):
                delta = target[roi].astype(float) - source
                measure[version] = {'meanAbsoluteRgb':round(float(abs(delta).mean()), 4),
                                 'correlation':round(float(np.corrcoef(source.ravel(), target[roi].ravel())[0,1]), 6)}
            assert measure['v037']['meanAbsoluteRgb'] < measure['v036']['meanAbsoluteRgb'], measure
            record['neutralAperturesAgainstDonor'].append(measure)
        for col, pose in enumerate(POSES):
            path = models / pose / f'lod{lod}' / name
            doc, views, layout, pixels = inspect(path)
            assert views == common and layout == structure
            pose_value = doc['extras']['gaze']['pose']
            assert pose_value == col - 1
            report = json.loads((path.parent / 'validator-report.json').read_text())
            assert report['sha256'] == sha256(path.read_bytes()).hexdigest()
            issues = report['report']['issues']
            assert (issues['numErrors'], issues['numWarnings'], issues['truncated']) == (0,0,False)
            render = Image.open(renders / f'lod{lod}-{pose}.png').convert('RGB')
            board.paste(render, (16 + (col + 2) * 548, top))
            frame = np.asarray(render)
            difference = np.max(abs(frame.astype(int) - reference), axis=2)
            # Texture filtering can reach slightly beyond individual texels, but
            # the registered regions leave 3 px around the shader's metric gate.
            assert np.max(difference[outside]) <= 1
            offsets = [displacement(reference, frame, center) for center in (134,406)]
            if pose_value:
                assert all(o['pixels'] * pose_value > 0 for o in offsets), offsets
            record['poses'][pose] = {'sha256':report['sha256'], 'colorTexelsChanged':int((pixels != neutral).any(axis=2).sum()),
                                     'framePixelsChanged':int((difference > 0).sum()), 'maxOutsideEyes':int(difference[outside].max()),
                                     'movingIris':offsets, 'rigBones':len(doc['skins'][0]['joints']), 'clips':len(doc['animations']),
                                     'meshTriangles':sum(doc['accessors'][p['indices']]['count'] // 3 for p in doc['meshes'][0]['primitives'])}
        draw.text((16, top + 165), ('LOD cercano' if lod == 0 else 'LOD lejano') + ' · pigmento en Blender', font=regular, fill='#e2dcce')
        metrics['lods'].append(record)
    metrics['crossLodApertures'] = {}
    for pose in POSES:
        near, far = (np.asarray(Image.open(renders / f'lod{lod}-{pose}.png').convert('RGB')) for lod in (0,1))
        counts = []
        for center in (134, 406):
            region = np.s_[60:99, center-46:center+46, :]
            np.testing.assert_array_equal(near[region], far[region])
            counts.append(int(near[region].size // 3))
        metrics['crossLodApertures'][pose] = {'identicalPixelsPerEye':counts}
    board.save(output / 'comparacion.webp', lossless=True)
    (output / 'mediciones.json').write_text(json.dumps(metrics, indent=2, ensure_ascii=False) + '\n')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ('modelos', 'renders', 'v036', 'output'):
        parser.add_argument(key, type=Path)
    args = parser.parse_args()
    main(args.modelos, args.renders, args.v036, args.output)
