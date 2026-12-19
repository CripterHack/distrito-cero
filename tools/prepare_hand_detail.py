#!/usr/bin/env python3
"""Compile relative hand pigment from the licensed HM08/Aksel inputs.

python3 tools/prepare_hand_detail.py INPUT_DIR --output artifacts/hand-preview
The output follows the repository tree. Compare regenerated files before updating.
No runtime dependencies. The chart belongs to joint-l-hand in source coordinates,
the positive-X hand remapped to the player's right hand and mirrored on the left.
Source UV stays in native OBJ orientation, with V increasing upwards.
"""
from collections import defaultdict
from pathlib import Path
import argparse
import base64
import hashlib
import json

import numpy as np
from PIL import Image
from scipy.ndimage import distance_transform_edt, gaussian_filter, map_coordinates
from scipy.spatial import cKDTree

EXPECTED = {
    'base.obj': '8e761e6624b8f54536409135d1636da63b32486a90d4897f84e121d144f6fb4c',
    'adult.target': '70e228ba7164737dae664454394536fc5935fa48d333c1a97d77e2dc6eacc5f5',
    'Aksel_Skin_diffuse.png': '268ee6d1ea9665f8050d040c7b47971884428628021418ae52f68912859f5e60',
}
SIZE, LEFT, TOP, WIDTH, HEIGHT = 2048, 1158, 1636, 416, 400
OFFSET = (LEFT, SIZE - TOP - HEIGHT)


def digest(file):
    return hashlib.sha256(file.read_bytes()).hexdigest()


def chart(path):
    # Grow the UV component of a dorsal index fingernail across shared VT.
    faces, coords, positions, neighbors = [], [], [], defaultdict(list)
    body = False
    for line in path.read_text('utf-8').splitlines():
        if line.startswith('v '):
            positions.append([float(n) for n in line.split()[1:4]])
        elif line.startswith('vt '):
            u, v = map(float, line.split()[1:3])
            coords.append((u * SIZE - LEFT, (1 - v) * SIZE - TOP))
        elif line.startswith('g '):
            body = line.strip() == 'g body'
        elif body and line.startswith('f '):
            face = [tuple(int(t) - 1 for t in p.split('/')[:2]) for p in line.split()[1:]]
            for _, vt in face:
                neighbors[vt].append(len(faces))
            faces.append(face)
    seen = set()
    todo = [9085]
    while todo:
        i = todo.pop()
        if i not in seen:
            seen.add(i)
            for _, vt in faces[i]:
                todo.extend(neighbors[vt])
    v, t = np.array(faces)[sorted(seen)].transpose(2, 0, 1)
    assert v.shape == (1598, 4) and len(np.unique(t)) == 1817
    return v, t, np.asarray(coords), np.asarray(positions)


def dorsal_mask(positions, v, target):
    # Evaluate the source in adult rest pose, before either hand is fitted.
    # This axis is the cross product of middle MCP to wrist and little MCP
    # to index MCP, normalised in the pinned HM08 source coordinate system.
    delta = np.loadtxt(target)
    positions[delta[:, 0].astype(int)] += delta[:, 1:]
    a, b, c, d = positions[v].transpose(1, 0, 2)
    normal = np.cross(c - a, d - b)
    normal /= np.linalg.norm(normal, axis=1, keepdims=True)
    return smoothstep(-.55, .30, normal @ [.74661101, .66501679, -.01801852])


def coverage(quads, dorsal):
    # Pixel centres only, so neighbouring UV charts cannot leak into the bake.
    valid = np.zeros((HEIGHT, WIDTH), dtype=bool)
    mask = np.zeros((HEIGHT, WIDTH))
    for quad, amount in zip(quads, dorsal):
        lo = np.ceil(quad.min(0) - .5).astype(int)
        hi = np.floor(quad.max(0) - .5).astype(int) + 1
        if np.any(lo >= hi):
            continue
        y, x = np.mgrid[lo[1]:hi[1], lo[0]:hi[0]]
        p = np.stack((x + .5, y + .5), axis=-1)
        for tri in (quad[[0, 1, 2]], quad[[0, 2, 3]]):
            e = np.roll(tri, -1, axis=0) - tri
            r = p[:, :, None] - tri
            z = r[..., 0] * e[:, 1] - r[..., 1] * e[:, 0]
            inside = (z.min(-1) >= -1e-8) | (z.max(-1) <= 1e-8)
            valid[y[inside], x[inside]] = True
            mask[y[inside], x[inside]] = amount
    assert valid.sum() == 59211
    return valid, mask


def seam_samples(v, t, coord):
    # Align each UV split in increasing vertex ID order. The 20 uncoupled edges
    # form the wrist loop. Its other side lies on the forearm, off this chart.
    segments = defaultdict(set)
    for a, b in zip(v, t):
        for k in range(4):
            i, j = (k - 1, k) if a[k - 1] < a[k] else (k, k - 1)
            segments[(a[i], a[j])].add((b[i], b[j]))
    uv_edges = defaultdict(list)
    for a in t:
        for i in range(4):
            uv_edges[tuple(sorted((a[i - 1], a[i])))].append(i)
    split, wrist = [], []
    for edges in segments.values():
        if len(edges) == 2:
            split.append(coord[np.array(sorted(edges))])
        else:
            pair = next(iter(edges))
            if len(uv_edges[tuple(sorted(pair))]) == 1:
                wrist.append(coord[list(pair)])
    assert len(wrist) == 20 and len(split) == 208
    q = np.linspace(0, 1, 49)
    def sample(lines):
        lines = np.asarray(lines)
        return lines[..., 0, None, :] * (1 - q[:, None]) + lines[..., 1, None, :] * q[:, None]
    return sample(split).transpose(1, 0, 2, 3).reshape(2, -1, 2), sample(wrist).reshape(-1, 2)


def smoothstep(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t*t*(3 - 2*t)


def sample(matrix, pts):
    return map_coordinates(matrix, (pts[:, 1] - .5, pts[:, 0] - .5), order=1, mode='nearest')


def bake(inputs, dest):
    for name, sha in EXPECTED.items():
        if digest(inputs / name) != sha:
            raise ValueError(f'Unrecognised source {name}')
    v, t, uv, positions = chart(inputs / 'base.obj')
    dorsal = dorsal_mask(positions, v, inputs / 'adult.target')
    valid, mask = coverage(uv[t], dorsal)
    split, wrist = seam_samples(v, t, uv)
    dist, nearest = distance_transform_edt(~valid, return_indices=True)

    def read_chart(name):
        with Image.open(inputs / name) as im:
            assert im.size == (SIZE, SIZE) and im.mode == 'RGBA'
            box = im.crop((LEFT, TOP, LEFT + WIDTH, TOP + HEIGHT))
            raw = np.asarray(box)[:, :, :3]
            return raw[tuple(nearest)].astype(np.float64)

    # Retain small creases and a little of the broad palm variation, without
    # imposing Aksel's original complexion on the player's selectable skin tone.
    srgb = read_chart('Aksel_Skin_diffuse.png') / 255
    rgb = np.where(srgb <= .04045, srgb / 12.92, ((srgb + .055) / 1.055)**2.4)
    log_luma = np.log(rgb @ [.2126, .7152, .0722])
    detail = log_luma - .62 * gaussian_filter(log_luma, 10)
    gain = np.exp(detail - np.mean(detail[valid]))
    pigment = np.clip(gain / gain[valid].mean() - 1, -.28, .32)
    # Dorsal mottling is too strong under direct light. Roll off gradually
    # over the sides of the fingers without attenuating the palm folds.
    back = gaussian_filter(mask[tuple(nearest)], 3.)
    pigment *= 1 - .40 * back
    pigment -= pigment[valid].mean()

    # Pair duplicated UV edges by physical vertex ID. Share the slowly varying
    # tone on both copies, and return to a neutral gain across the wrist.
    points = np.argwhere(valid)[:, ::-1] + .5
    seam_dist, index = cKDTree(split.reshape(-1, 2)).query(points)
    wrist_dist = cKDTree(wrist).query(points)[0]
    tone = gaussian_filter(pigment, 1.3)
    shared = .5 * (sample(tone, split[0]) + sample(tone, split[1]))
    local = smoothstep(.7, 3.0, seam_dist)
    seam = shared[index % len(shared)]
    wrist_fade = smoothstep(1.8, 9., wrist_dist)
    pigment[valid] = (seam + local * (pigment[valid] - seam)) * wrist_fade

    # Align bilinear samples across the shared UV boundary, even where
    # the two sides have slightly different texel densities.
    # Each stencil addresses the nearest covered texel used by the bleed.
    flat = pigment.ravel()
    def stencil(points):
        indices = np.floor(points - .5).astype(int)
        frac = points - .5 - indices
        x, y = indices.T
        u, w = frac.T
        fx = np.stack([x, x+1, x, x+1])
        fy = np.stack([y, y, y+1, y+1])
        refs = np.ravel_multi_index(tuple(nearest[:, fy, fx]), pigment.shape)
        return refs, np.stack([(1-u)*(1-w), u*(1-w), (1-u)*w, u*w])
    a, aw = stencil(split[0])
    c, cw = stencil(split[1])
    refs = np.vstack((a,c))
    weights = np.vstack((aw,-cw))
    mass = np.bincount(refs.ravel(), abs(weights).ravel(), minlength=flat.size)
    for _ in range(16):
        diff = (weights * flat[refs]).sum(axis=0)
        step = np.bincount(refs.ravel(), (weights*diff).ravel(), minlength=flat.size)
        flat -= .47 * step / (mass + .1)

    # Bleed the selected chart only. Out-of-bounds sampling by the forearm
    # resolves to exact neutral with the CLAMP_TO_EDGE sampler on both axes.
    values = (pigment * 256)[tuple(nearest)]
    values *= 1 - smoothstep(5., 9., dist)
    result = np.clip(np.rint(values) + 128, 0, 255).astype(np.uint8)
    assert (result[[0, -1]] == 128).all() and (result[:, [0, -1]] == 128).all()
    gain = (result.astype(float) - 128) / 256 + 1
    assert abs(gain[valid].mean() - 1) < .003
    assert np.max(abs(sample(gain, wrist) - 1)) < .005
    differences = abs(sample(gain, split[0]) - sample(gain, split[1]))
    if np.max(differences) > .02:
        raise ValueError('Excessive contrast across the finger UV seams')
    out = dest / 'assets/hand-detail'
    out.mkdir(parents=True, exist_ok=True)
    path = out / 'pigment.png'
    Image.fromarray(result).save(path, optimize=True)
    assert np.array_equal(np.array(Image.open(path)), result)
    data = dict(width=WIDTH, height=HEIGHT, sha256=digest(path),
                uri='data:image/png;base64,' + base64.b64encode(path.read_bytes()).decode('ascii'))
    js = dest / 'src/hand-detail.js'
    js.parent.mkdir(parents=True, exist_ok=True)
    js.write_text('/* Relative hand pigment. CC0 HM08 and Aksel Skin by Mindfront. See assets/hand-detail. */\n'
                  'DC.HandDetail=Object.freeze(' + json.dumps(data, separators=(',', ':')) + ');\n')
    report = {
        'license': 'CC0 · MakeHuman HM08 and adult target, Aksel Skin by Mindfront',
        'credit': 'See assets/ATTRIBUTION-v09.md for original sources and license terms.',
        'recipe': 'tools/prepare_hand_detail.py',
        'inputSha256': EXPECTED, 'sha256': digest(path), 'bytes': path.stat().st_size,
        'originTopLeftPx': [LEFT, TOP], 'originBottomLeftPx': OFFSET,
        'sizePx': [WIDTH, HEIGHT], 'sourcePx': [SIZE, SIZE],
        'neutral': 128, 'pigmentDivisor': 256, 'dorsalContrast': .60,
        'quads': len(v), 'chartTexels': int(valid.sum()),
        'wristEdges': 20, 'splitEdgePairs': 208,
        'gainMean': gain[valid].mean(), 'gainStd': gain[valid].std(),
        'gainPercentiles0_5_50_95_100': np.percentile(gain[valid], [0, 5, 50, 95, 100]).tolist(),
        'pairedBilinearDifferencesP95_Max': np.percentile(differences, [95, 100]).tolist(),
        'wristBilinearMaxError': float(np.max(abs(sample(gain, wrist) - 1))),
    }
    # Keep the attribution manifest portable across numerical library versions.
    report = json.loads(json.dumps(report), parse_float=lambda n: round(float(n), 8))
    (out / 'manifest.json').write_text(json.dumps(report, indent=2, ensure_ascii=False)+'\n')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('inputs', type=Path)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    bake(args.inputs, args.output)
