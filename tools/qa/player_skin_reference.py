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


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--maps', type=Path, default=ROOT/'assets/native-face-atlas')
    args = parser.parse_args()
    print(json.dumps(measure(args.maps), indent=2))
