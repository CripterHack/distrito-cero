"""Regenerate the offline glTF garment charts. Optional authoring dependency: xatlas==0.0.11.

The game uses rest-space procedural fabric. Its original UVs overlap and are not
suitable for a glTF texture. The stored per-corner chart coordinates belong only
to the two named source meshes and are checked against their original bytes.
"""
import argparse
import hashlib
import subprocess
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
DEFAULT = ROOT / 'tools/data/fitted-cloth-uv.npz'


def quantize_charts(uv, valid):
    # Some very thin native triangles have positive 3D area but collapse during
    # charting or 16-bit conversion. Give each a separate padded island rather
    # than allowing its samples to come from another surface. Reserve the strip
    # first, since changing scale can itself change rounding on a thin triangle.
    size, cell = 1024, 16
    cols = size // cell
    rows = 1
    while True:
        chart = uv.copy()
        chart[:, :, 1] *= (size - rows * cell - 4) / size
        coords = np.rint(chart * 65535).astype('<u2')
        ab = coords[:, 1].astype('i8') - coords[:, 0]
        ac = coords[:, 2].astype('i8') - coords[:, 0]
        tiny = np.flatnonzero(valid & (ab[:, 0] * ac[:, 1] == ab[:, 1] * ac[:, 0]))
        needed = max(1, (len(tiny) + cols - 1) // cols)
        if needed <= rows:
            break
        rows = needed
    cells = np.arange(len(tiny))
    origins = np.column_stack((cell * (cells % cols), size - rows * cell + cell * (cells // cols)))
    corners = origins[:, None, :] + np.array([[4, 4], [12, 4], [4, 12]])
    coords[tiny] = np.rint(corners / size * 65535).astype('<u2')
    return coords


def prepare(root, output):
    import xatlas
    if xatlas.__version__ != '0.0.11':
        raise ValueError('Regenerate with xatlas==0.0.11')
    arrays = {}
    for name in ('jacket', 'pants'):
        script = """global.DC = {}; require(process.argv[1]);
          const part = DC.HeroAsset.parts.find(p => p.name === process.argv[2]);
          process.stdout.write(Buffer.from(part.data, 'base64'));"""
        source = subprocess.check_output(['node', '-e', script, str(root / 'src/hero-asset.js'), name])
        packed = np.frombuffer(source, '<i2').reshape(-1, 12)
        # Preserve hard normal splits while recovering adjacency from native triangle corners.
        vertices, indices = np.unique(packed[:, :6], axis=0, return_inverse=True)
        pos = np.ascontiguousarray(vertices[:, :3] / 10000, dtype=np.float32)
        normals = np.ascontiguousarray(vertices[:, 3:6] / 32767, dtype=np.float32)
        faces = indices.reshape(-1, 3).astype(np.uint32)
        area = np.cross(pos[faces[:, 1]] - pos[faces[:, 0]], pos[faces[:, 2]] - pos[faces[:, 0]])
        valid = np.any(area != 0, axis=1)
        atlas = xatlas.Atlas()
        atlas.add_mesh(pos, faces[valid], normals)
        options = xatlas.PackOptions()
        options.resolution = 1024
        options.padding = 6
        options.bilinear = True
        atlas.generate(pack_options=options)
        mapping, new_indices, uv = atlas[0]
        if atlas.atlas_count != 1 or not np.array_equal(mapping[new_indices], faces[valid]):
            raise ValueError('Atlas changed source triangle order')
        face_uv = np.zeros((len(faces), 3, 2))
        face_uv[valid] = uv[new_indices]
        arrays[name] = quantize_charts(face_uv, valid).reshape(-1, 2)
        arrays[name + '_source'] = hashlib.sha256(source).hexdigest()
        print(f'{name}: {len(faces)} faces, {atlas.chart_count} charts, '
              f'{atlas.width}×{atlas.height} packing, {sum(~valid)} collapsed faces', flush=True)
    output.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(output, **arrays)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--project', type=Path, default=ROOT)
    parser.add_argument('--output', type=Path, default=DEFAULT)
    args = parser.parse_args()
    prepare(args.project.resolve(), args.output)
