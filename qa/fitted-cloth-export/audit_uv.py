"""Measure triangle overlap and occupied texel separation on the portable garment charts."""
import json
from pathlib import Path

import numpy as np

SIZE = 1024


def island_labels(uv, valid):
    roots = {i: i for i in valid}
    edges = {}

    def root(i):
        while roots[i] != i:
            roots[i] = roots[roots[i]]
            i = roots[i]
        return i

    for i in valid:
        corners = uv[i]
        for v, w in ((corners[0], corners[1]), (corners[1], corners[2]), (corners[2], corners[0])):
            edge = tuple(sorted((tuple(v), tuple(w))))
            if edge in edges:
                roots[root(i)] = root(edges[edge])
            else:
                edges[edge] = i
    return {i: 1 + root(i) for i in valid}


def minimum_texel_separation(grid):
    # Check nearest integer offsets first. One half-plane suffices by symmetry.
    offsets = sorted((dx * dx + dy * dy, dx, dy) for dx in range(16)
                     for dy in range(-15, 16) if (dx or dy > 0) and dx * dx + dy * dy <= 225)
    for squared, dx, dy in offsets:
        y0, y1 = max(0, -dy), min(SIZE, SIZE - dy)
        x1 = SIZE - dx
        left = grid[y0:y1, :x1]
        right = grid[y0 + dy:y1 + dy, dx:x1 + dx]
        if np.any((left > 0) & (right > 0) & (left != right)):
            return squared ** 0.5
    return None


def audit(uv):
    uv = uv.reshape(-1, 3, 2)
    triangles = uv.astype('f8') * SIZE / 65535
    ab = triangles[:, 1] - triangles[:, 0]
    ac = triangles[:, 2] - triangles[:, 0]
    det = ab[:, 0] * ac[:, 1] - ab[:, 1] * ac[:, 0]
    valid = np.flatnonzero(abs(det) > 1e-12)
    labels = island_labels(uv, valid)
    grid = np.zeros((SIZE, SIZE), 'i4')
    collisions = np.zeros((SIZE, SIZE), bool)
    for i in valid:
        triangle = triangles[i]
        lo = np.maximum(np.floor(triangle.min(0)).astype(int), 0)
        hi = np.minimum(np.ceil(triangle.max(0)).astype(int), SIZE)
        x, y = np.meshgrid(np.arange(lo[0], hi[0]) + 0.5, np.arange(lo[1], hi[1]) + 0.5)
        x -= triangle[0, 0]
        y -= triangle[0, 1]
        u = (x * ac[i, 1] - y * ac[i, 0]) / det[i]
        v = (ab[i, 0] * y - ab[i, 1] * x) / det[i]
        inside = (u > 1e-6) & (v > 1e-6) & (u + v < 1 - 1e-6)
        rect = np.s_[lo[1]:hi[1], lo[0]:hi[0]]
        view = grid[rect]
        collisions[rect] |= inside & (view > 0)
        view[inside] = labels[i]
    separation = minimum_texel_separation(grid)
    if collisions.any() or (separation is not None and separation < 6):
        raise ValueError('Overlapping islands or insufficient spacing')
    return dict(atlasSize=SIZE, strictCoveredTexels=int((grid > 0).sum()),
                strictMultiplyCoveredTexels=int(collisions.sum()), nonzeroUVAreaFaces=len(valid),
                positiveSignedAreaFaces=int((det > 0).sum()), negativeSignedAreaFaces=int((det < 0).sum()),
                collapsedSourceFaces=len(uv) - len(valid), edgeConnectedIslands=len(set(labels.values())),
                nearestDistinctIslandOccupiedTexelCentersPxWithin15=separation)


if __name__ == '__main__':
    archive = Path(__file__).resolve().parents[2] / 'tools/data/fitted-cloth-uv.npz'
    with np.load(archive, allow_pickle=False) as charts:
        print(json.dumps({name: audit(charts[name]) for name in ('jacket', 'pants')}, indent=2))
