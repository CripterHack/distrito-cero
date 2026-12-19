"""Run blender -b -t 1 --python-exit-code 1 -P tests/check_player_jacket.py -- --sweep.

The default checks six builds. --sweep checks every integer on the slider.
Each build uses eleven seat blends without hand targets and eleven wheel poses.
"""
import json
from pathlib import Path
import subprocess
import sys

from mathutils.bvhtree import BVHTree
import numpy as np


geometry = Path(__file__).with_name('player_jacket_geometry.cjs')
sweep = '--sweep' in sys.argv
expected = list(range(-100, 101)) if sweep else [-100, -65, 0, 30, 70, 100]
with subprocess.Popen(['node', geometry] + (['--sweep'] if sweep else []), stdout=subprocess.PIPE) as proc:
    data = json.loads(proc.stdout.readline())
    sleeves, torso, mixed = data['sleeves'], data['torso'], data['mixed']
    assert (data['count'], len(sleeves), len(torso)) == (2797, 1584, 3510)
    assert len(mixed) == 70
    assert data['steering'] == [i/10 for i in range(-5, 6)]
    assert data['steps'] == expected and data['seats'] == [i/10 for i in range(11)]
    # No shared vertices between the two pure panels, so no adjacent pairs.
    assert {j for face in sleeves for j in face}.isdisjoint(j for face in torso for j in face)
    # All 5,164 non-degenerate faces, including the armhole and the inside
    # of each sleeve. Every pure sleeve/torso pair is also covered here.
    faces = sleeves + torso + mixed
    corners = [set(face) for face in faces]
    poses = [('seat', s) for s in data['seats']] + [('wheel', s) for s in data['steering']]
    for step in data['steps']:
        for pose, amount in poses:
            frame = proc.stdout.read(12 * data['count'])
            xyz = np.frombuffer(frame, dtype=np.float32).reshape(data['count'], 3)
            assert np.isfinite(xyz).all(), (step, pose, amount)
            tree = BVHTree.FromPolygons(xyz.tolist(), faces, all_triangles=True)
            pairs = [(a, b) for a, b in tree.overlap(tree) if a < b and corners[a].isdisjoint(faces[b])]
            assert not pairs, (step, pose, amount, len(pairs), pairs[:5])
        if step % 25 == 0:
            print(f'urban jacket build {step:+} passed all 22 poses', flush=True)
    assert not proc.stdout.read(1) and proc.wait() == 0
print(f'{len(expected)*22} urban jacket samples passed')
