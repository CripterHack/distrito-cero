"""Run blender -b -t 1 --python-exit-code 1 -P tests/check_player_jacket.py -- --sweep.

The default checks six builds. --sweep checks every integer on the slider.
Each build uses the eleven seat blends from 0 to 1 without hand targets.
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
    sleeves, torso = data['sleeves'], data['torso']
    assert (data['count'], len(sleeves), len(torso)) == (2797, 1576, 3514)
    assert data['steps'] == expected and data['seats'] == [i/10 for i in range(11)]
    # No shared vertices between the two pure panels, so no adjacent pairs.
    assert {j for face in sleeves for j in face}.isdisjoint(j for face in torso for j in face)
    for step in data['steps']:
        for seat in data['seats']:
            frame = proc.stdout.read(12 * data['count'])
            xyz = np.frombuffer(frame, dtype=np.float32).reshape(data['count'], 3)
            assert np.isfinite(xyz).all(), (step, seat)
            points = xyz.tolist()
            arms = BVHTree.FromPolygons(points, sleeves, all_triangles=True)
            body = BVHTree.FromPolygons(points, torso, all_triangles=True)
            pairs = arms.overlap(body)
            assert not pairs, (step, seat, len(pairs), pairs[:5])
        if step % 25 == 0:
            print(f'urban jacket build {step:+} passed all 11 poses', flush=True)
    assert not proc.stdout.read(1) and proc.wait() == 0
print(f'{len(expected)*11} urban jacket samples passed')
