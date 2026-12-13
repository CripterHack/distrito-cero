"""Run with blender -b --python-exit-code 1 -P tests/check_player_jeans.py.

Count non-adjacent pairs of triangles that intersect at the centre seam.
The Node fixture selects complete triangles with all corners within 12 cm
of the midline, above the knee relief and below the pelvis anchor. Append
"-- --sweep" to test the intervening slider steps for every pose.
"""
import json
from pathlib import Path
import subprocess
import sys

from mathutils.bvhtree import BVHTree
import numpy as np


def crossings(points, triangles):
    tree = BVHTree.FromPolygons(points, triangles, all_triangles=True)
    return sum(a < b and set(triangles[a]).isdisjoint(triangles[b]) for a, b in tree.overlap(tree))


geometry = Path(__file__).with_name('player_jeans_geometry.cjs')
cuts = json.loads(subprocess.check_output(['node', geometry]))
assert {entry['cut'] for entry in cuts} == {'fitted', 'urban'}
poses = ['bind', 'idle', 'walk', 'crouch', 'run', 'seat']
poses += [f'stride{i}' for i in range(16)] + [f'sit{i}' for i in range(10)]

for entry in cuts:
    triangles, cut = entry['triangles'], entry['cut']
    assert len(triangles) == {'urban': 232, 'fitted': 2572}[cut]
    samples = {round(100*s['build']): s for s in entry['samples']}
    assert sorted(samples) == [-100, -65, 0, 30, 70, 100]
    for step, sample in samples.items():
        counts = {pose: crossings(sample[pose], triangles) for pose in poses}
        print(cut, len(triangles), step, counts, flush=True)
        for pose, count in counts.items():
            assert not count, (cut, step, pose, count)

    if '--sweep' in sys.argv:
        for pose in poses:
            # Here the build morph is affine in the slider and each vertex
            # has a fixed rigid transform for the pose. Check the identity
            # against all six production samples before filling the gaps.
            lo, hi = (np.asarray(samples[k][pose]) for k in (-100, 100))
            for step in range(-100, 101):
                points = lo + (hi-lo)*((step+100)/200)
                if step in samples:
                    np.testing.assert_allclose(points, samples[step][pose], rtol=0, atol=1e-10)
                    continue
                count = crossings(points.tolist(), triangles)
                assert not count, (cut, step, pose, count)
            print(cut, pose, '201 builds passed', flush=True)
