"""Compare matched Blender portraits before and after the portable groom bake."""
import argparse
import hashlib
import json
from pathlib import Path
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'tools/qa'))
from compose_player_comparison import PAPER, label, load


def compare(before, after, out):
    box = (75, 35, 425, 228)
    width, height = box[2] - box[0], box[3] - box[1]
    sheet = Image.new('RGB', (2 * width + 54, 2 * height + 190), PAPER)
    draw = ImageDraw.Draw(sheet)
    label(draw, (18, 12), 'Cabello de los modelos editables', 26, True)
    data = {}
    for col, (name, profile) in enumerate((('nomada', 'Nómada'), ('aurora', 'Aurora'))):
        x = 18 + col * (width + 18)
        label(draw, (x, 54), profile, 20, True)
        images = []
        for row, (folder, caption) in enumerate(((before, 'GLB de v0.20.33'), (after, 'Con fibras del juego'))):
            crop = load(folder, name).crop(box)
            label(draw, (x, 89 + row * (height + 39)), caption, 16)
            sheet.paste(crop, (x, 114 + row * (height + 39)))
            images.append(np.asarray(crop).astype(np.int16))
        delta = np.abs(images[0] - images[1]).max(axis=2)
        data[name] = {'nativeCrop': list(box), 'pixels': int(delta.size), 'changedOver3': int((delta > 3).sum()),
                      'beforePngSha256': hashlib.sha256((before / (name + '.png')).read_bytes()).hexdigest(),
                      'afterPngSha256': hashlib.sha256((after / (name + '.png')).read_bytes()).hexdigest()}
    resident = [np.asarray(load(folder, 'residente')) for folder in (before, after)]
    assert np.array_equal(*resident), 'Resident changed in isolated hair export'
    sheet.save(out, lossless=True, method=6)
    return data


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('before', 'after', 'out'):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    print(json.dumps(compare(args.before, args.after, args.out), indent=2))
