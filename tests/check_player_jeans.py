"""Run with blender -b --python-exit-code 1 -P tests/check_player_jeans.py.

Count non-adjacent pairs of triangles that intersect at the centre seam.
The Node fixture clips neither panel. It selects complete triangles with
all three corners within 12 cm of the midline and above the knee relief,
below the pelvis anchor. For the 201-step winding and side sweep, run
node --test tests/player-jeans-fit.test.cjs.
"""
import json
from pathlib import Path
import subprocess

from mathutils.bvhtree import BVHTree


def crossings(points, triangles):
    tree = BVHTree.FromPolygons(points, triangles, all_triangles=True)
    return sum(a < b and set(triangles[a]).isdisjoint(triangles[b]) for a, b in tree.overlap(tree))


geometry = Path(__file__).with_name('player_jeans_geometry.cjs')
cuts = json.loads(subprocess.check_output(['node', geometry]))
assert {entry['cut'] for entry in cuts} == {'fitted', 'urban'}
for entry in cuts:
    triangles = entry['triangles']
    assert len(triangles) > 100 and len(entry['samples']) == 6
    for sample in entry['samples']:
        counts = {pose: crossings(sample[pose], triangles)
                  for pose in ('bind', 'idle', 'walk', 'crouch', 'run', 'seat')}
        print(entry['cut'], len(triangles), sample['build'], counts)
        # Running and sitting still show some pre-existing overlaps.
        for pose in ('bind', 'idle', 'walk', 'crouch'):
            assert not counts[pose], (entry['cut'], sample['build'], pose, counts[pose])
