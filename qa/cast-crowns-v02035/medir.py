"""Measure the registered Blender crown render without resampling or changing exposure."""
import argparse
from hashlib import sha256
import json
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter

CROP = (125, 185, 355, 285)
ACTORS = (('nomada', 'Nómada'), ('residente', 'Residente'), ('aurora', 'Aurora'))


def read_rgb(folder, stem):
    with Image.open(folder / (stem + '.png')) as image:
        return np.asarray(image.convert('RGB'))


def luminance_bands(image):
    rgb = image / 255
    linear = np.where(rgb <= .04045, rgb / 12.92, ((rgb + .055) / 1.055) ** 2.4)
    luminance = linear @ np.array([.2126, .7152, .0722])
    x0, y0, x1, y1 = CROP
    crop = np.s_[y0:y1, x0:x1]
    fine, medium, broad = (gaussian_filter(luminance, sigma)[crop] for sigma in (1, 4, 12))
    mean = luminance[crop].mean()
    return dict(meanLinearY=round(float(mean), 5),
                contrastSigma1to4=round(float(np.sqrt(np.mean((fine - medium) ** 2)) / mean), 5),
                contrastSigma4to12=round(float(np.sqrt(np.mean((medium - broad) ** 2)) / mean), 5))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ('before', 'after', 'before_studio', 'after_studio', 'output'):
        parser.add_argument(arg, type=Path)
    args = parser.parse_args()
    before_studio, after_studio = (json.loads(p.read_bytes()) for p in (args.before_studio, args.after_studio))
    cameras = before_studio['cameraAndLights']
    if after_studio['cameraAndLights'] != cameras:
        raise ValueError('Camera, light or rendering registration differs')
    report = {'cropXYXY': CROP, 'cameraAndLights': cameras, 'actors': {}}
    for stem, label in ACTORS:
        before, after = read_rgb(args.before, stem), read_rgb(args.after, stem)
        if before.shape != (620, 500, 3) or after.shape != before.shape:
            raise ValueError('Unexpected native capture dimensions')
        delta = np.abs(after.astype(np.int16) - before.astype(np.int16)).max(axis=2)
        # This margin is above every head in the registered framing.
        if delta[:45].max():
            raise ValueError(f'{label}: exposure of the studio background changed')
        if stem == 'residente' and delta.max():
            raise ValueError('The unchanged resident has a different render')
        report['actors'][label] = {
            'before': {**luminance_bands(before), 'glb': before_studio['actors'][label]['glbSha256'],
                       'rgb': sha256(before.tobytes()).hexdigest()},
            'after': {**luminance_bands(after), 'glb': after_studio['actors'][label]['glbSha256'],
                      'rgb': sha256(after.tobytes()).hexdigest()},
            'changedPixels': int(np.count_nonzero(delta)), 'pixelsOver8': int(np.count_nonzero(delta > 8)),
        }
    args.output.write_text(json.dumps(report, indent=2, ensure_ascii=False) + '\n')


if __name__ == '__main__':
    main()
