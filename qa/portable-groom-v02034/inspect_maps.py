"""Measure the exported scalp and lock maps, including the scalp's native tip cutout."""
import argparse
from io import BytesIO
import json
from pathlib import Path
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'tools'))
from skinned_glb import read_glb


def pixels(doc, blob, texture):
    image = doc['images'][doc['textures'][texture['index']]['source']]
    view = doc['bufferViews'][image['bufferView']]
    start = view.get('byteOffset', 0)
    return np.array(Image.open(BytesIO(blob[start:start + view['byteLength']])))


def inspect(path):
    doc, blob = read_glb(path)
    stats = {}
    for name in ('root', 'locks'):
        mat = next(m for m in doc['materials'] if m['name'] == name)
        pbr = mat['pbrMetallicRoughness']
        rgba = pixels(doc, blob, pbr['baseColorTexture'])
        orm = pixels(doc, blob, pbr['metallicRoughnessTexture'])
        visible = rgba[:, :, 3] == 255
        assert rgba.shape == (512, 512, 4) and np.array_equal(np.unique(rgba[:, :, 3]), [0, 255])
        assert np.all(orm[:, :, 2] == 0)
        # UV v increases from crown to hairline, opposite the PNG row index.
        if name == 'root':
            assert np.all(visible[20:]), 'The shader cutout must be confined to the hairline'
        if name == 'locks':
            assert np.all(visible[:, 32:-32]), 'The centre of each lock must be opaque'
        color_span = np.ptp(rgba[visible, :3], axis=0)
        rough_span = int(np.ptp(orm[visible, 1]))
        assert np.max(color_span) > 3 and rough_span > 10, 'Hair requires spatially varying color and roughness'
        stats[name] = {'visibleTexels': int(visible.sum()), 'discardedTexels': int((~visible).sum()),
                       'colorMin': rgba[visible, :3].min(axis=0).tolist(), 'colorMax': rgba[visible, :3].max(axis=0).tolist(),
                       'roughnessMin': int(orm[visible, 1].min()), 'roughnessMax': int(orm[visible, 1].max())}
    return stats


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('profiles', type=Path)
    args = p.parse_args()
    print(json.dumps({name: inspect(args.profiles / (name + '.glb'))
                      for name in ('aurora-entallado', 'nomada-urbano')}, indent=2))
