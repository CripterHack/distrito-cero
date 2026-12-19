"""Check the folded panel below the right pocket with both skinning methods."""
import json
from pathlib import Path
import subprocess

from mathutils.bvhtree import BVHTree
import numpy as np


fixture = Path(__file__).with_name('player_jeans_geometry.cjs')
data = json.loads(subprocess.check_output(['node', fixture, '--hip']))
panel, patch = np.asarray(data['panel']), data['patch']
assert (len(panel), len(patch), len(data['samples'])) == (20, 55, 79)
adjacent = [set(t) for t in patch]
# A fixed pose is affine in the build slider for both skinning methods.
steps = np.linspace(0, 1, 201).reshape(-1, 1, 1)
results = {}
for method, name in enumerate(['DQ', 'LBS']):
    flips = contacts = 0
    for frame in data['samples']:
        low, mid, high = np.asarray(frame)[:, method]
        np.testing.assert_allclose((low+high)/2, mid, atol=1e-10, rtol=0)
        points = low + steps*(high-low)
        assert np.isfinite(points).all()
        a, b, c = panel.T
        flips += np.count_nonzero(np.cross(points[:, b]-points[:, a], points[:, c]-points[:, a])[:, :, 0] <= 0)
        for xyz in points:
            tree = BVHTree.FromPolygons(xyz.tolist(), patch, all_triangles=True)
            contacts += sum(i < j and adjacent[i].isdisjoint(adjacent[j]) for i, j in tree.overlap(tree))
    print(name, '201 builds x 79 poses', 'turned faces', flips, 'crossings', contacts)
    results[name] = (int(flips), contacts)
assert results == {"DQ": (0, 0), "LBS": (0, 0)}, results
