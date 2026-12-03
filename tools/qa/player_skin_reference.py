"""Measure the native face atlas against recorded samples of the licensed Aksel maps."""
import argparse
import json
from pathlib import Path
import sys

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools'))
from prepare_native_face_atlas import face_data


def bilinear(image, uv):
    height, width = image.shape[:2]
    xy = uv * [width, -height] + [-.5, height - .5]
    xy = np.clip(xy, [0, 0], [width-1, height-1])
    ix, iy = np.floor(xy).astype(int).T
    fx, fy = (xy - np.floor(xy)).T[:, :, None]
    jx = np.minimum(ix+1, width-1)
    jy = np.minimum(iy+1, height-1)
    upper = image[iy, ix] * (1-fx) + image[iy, jx] * fx
    lower = image[jy, ix] * (1-fx) + image[jy, jx] * fx
    return upper * (1-fy) + lower * fy


def vectors(rgb):
    n = rgb / 127.5 - 1
    return n / np.linalg.norm(n, axis=1, keepdims=True)


def measure(maps):
    _, raw = face_data((ROOT/'src/hero-asset.js').read_bytes())
    uv = np.ndarray((len(raw)//24, 2), dtype='<u2', buffer=raw, offset=12, strides=(24, 2))
    centers = uv.reshape(-1, 3, 2).mean(1) / 65535
    pigment, normal = [np.asarray(Image.open(maps/(name+'.webp')).convert('RGB'), dtype=float)
                       for name in ('albedo', 'normal')]
    reference = json.loads((ROOT/'qa/player-skin-source/referencia.json').read_bytes())
    result = {}
    for region, rows in reference['samples'].items():
        samples = np.array(rows)
        coords = centers[samples[:, 0].astype(int)]
        color = bilinear(pigment, coords)
        measured = vectors(bilinear(normal, coords))
        expected = vectors(samples[:, 4:7])
        angle = np.degrees(np.arccos(np.clip((expected * measured).sum(1), -1, 1)))
        result[region] = {
            'sampleCount': len(rows),
            'meanAbsoluteColorErrorRgb8': float(np.abs(color-samples[:, 1:4]).mean()),
            'meanNormalAngleDeg': float(angle.mean()),
        }
    return result


def sample_original(reference, inputs):
    from recover_player_skin_uv import checked_file, recover
    from reproject_player_skin import SOURCE, derivatives, dot, image, tangent_frame, unit
    mapped = recover(reference, inputs/'base.obj', inputs/'adult.target')
    pos = mapped['position']
    source_uv = mapped['source_uv']
    native_uv = mapped['native_uv'][:len(pos)]
    normal = unit(mapped['native_normal'].mean(1))
    x, y, z = pos.mean(1).T
    u, v = source_uv.mean(1).T
    a, b = native_uv[:, 1]-native_uv[:, 0], native_uv[:, 2]-native_uv[:, 0]
    # Well-resolved triangles on the uninjured side. Use equal counts across
    # regions, sampling their original triangle order deterministically.
    area2 = abs(a[:, 0]*b[:, 1]-a[:, 1]*b[:, 0]) * 1024**2
    exterior = ((normal[:, 2] > .35) & (area2 > 3) & (u > .65) & (v > .25) & (v < .70)
                & (z > .06) & (x < -.0008) & (x > -.058))
    regions = {
        'ala_nasal': (x > -.023) & (x < -.003) & (y > 1.622) & (y < 1.638),
        'labio': (x > -.028) & (x < -.010) & (y > 1.589) & (y < 1.605),
        'mejilla': (x < -.022) & (y > 1.620) & (y < 1.653),
    }
    originals = {key: image(checked_file(inputs/name, digest)).astype(float)
                 for key, (name, digest) in SOURCE.items()}
    result = {'sourceSha256': dict(SOURCE.values()), 'samples': {}}
    for name, region in regions.items():
        indices = np.flatnonzero(region & exterior)
        if len(indices) < 56:
            raise ValueError('Insufficient original surface samples: '+name)
        indices = indices[np.linspace(0, len(indices)-1, 56, dtype=int)]
        coords = source_uv[indices].mean(1)
        rgb = bilinear(originals['albedo'], coords)
        local = bilinear(originals['normal'], coords) / 127.5 - 1
        n = normal[indices]
        t, b = tangent_frame(derivatives(source_uv, pos), indices, n)
        world = unit(.45*(t*local[:, :1]+b*local[:, 1:2]) + n*local[:, 2:3])
        t, b = tangent_frame(derivatives(native_uv, pos), indices, n)
        encoded = (np.concatenate((dot(world, t), dot(world, b), dot(world, n)), axis=1)+1)*127.5
        result['samples'][name] = [[int(i), *np.round(c, 2).tolist(), *np.round(n, 2).tolist()]
                                   for i, c, n in zip(indices, rgb, encoded)]
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--maps', type=Path, default=ROOT/'assets/native-face-atlas')
    parser.add_argument('--originals', type=Path, help='Reconstruct the reference from these four original files')
    parser.add_argument('--reference', type=Path, default=ROOT)
    parser.add_argument('--output', type=Path, help='Write a new reference JSON')
    args = parser.parse_args()
    if args.originals:
        if not args.output or args.output.exists():
            parser.error('Choose a new --output for the original surface samples')
        result = sample_original(args.reference, args.originals)
        args.output.write_text(json.dumps(result, separators=(',', ':'))+'\n')
    else:
        print(json.dumps(measure(args.maps), indent=2))
