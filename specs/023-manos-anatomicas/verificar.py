"""Blender QA for a single hand surface, including the forearm inside the cuff.

Run from the project root. See anatomia.md for coverage and the baseline command.
"""
import argparse
import json
from pathlib import Path
import subprocess
import sys

import bpy
from mathutils.bvhtree import BVHTree
import numpy as np


def frame(stream, count):
    data = stream.read(24 * count)
    rows = np.frombuffer(data, dtype=np.float32).reshape(count, 6).astype(float)
    if not np.isfinite(rows).all():
        raise ValueError("Nonfinite hand data")
    return rows[:, :3], rows[:, 3:]


def norm(x):
    return np.linalg.norm(x, axis=1)


def alignment(positions, normals, faces):
    a, b, c = positions[faces].transpose(1, 0, 2)
    cross = np.cross(b-a, c-a)
    shading = normals[faces].mean(1)
    return (cross*shading).sum(1) / np.maximum(norm(cross)*norm(shading), 1e-20)


class Surface:
    def __init__(self, stream, hand):
        self.count = hand['count']
        p, n = frame(stream, self.count)
        faces = np.asarray(hand['faces'])
        a, b, c = p[faces].transpose(1, 0, 2)
        self.faces = faces[norm(np.cross(b-a, c-a)) > 1e-12]
        self.stats = dict(triangles=len(self.faces), degenerate=len(faces)-len(self.faces))
        # Adjacent triangles include coincident corners across UV/material seams.
        ids = np.unique(p, axis=0, return_inverse=True)[1].ravel()
        self.corners = [set(row) for row in ids[self.faces]]
        self.base = alignment(p, n, self.faces)
        self.polygons = self.faces.tolist()
        web = (p[:, 1] > .790) & (p[:, 1] < .865) & (p[:, 2] > .005)
        edges = np.stack((self.faces, np.roll(self.faces, 1, axis=1)), axis=2).reshape(-1, 2)
        self.u, self.v = edges[web[edges].any(1)].T
        self.rest = norm(p[self.u]-p[self.v])

    def measure(self, stream):
        p, n = frame(stream, self.count)
        tree = BVHTree.FromPolygons(p.tolist(), self.polygons, all_triangles=True)
        pairs = sum(1 for a, b in tree.overlap(tree)
                    if a < b and self.corners[a].isdisjoint(self.corners[b]))
        # Facing away from the mean rotated vertex normal is a fold indicator,
        # not proof of self-intersection. Ignore already ambiguous bind normals.
        flips = np.count_nonzero((self.base > .3) & (alignment(p, n, self.faces) < 0))
        growth = 1000 * (norm(p[self.u]-p[self.v])-self.rest).max()
        return [pairs, int(flips), round(float(growth), 3)]


def run(root, items, phases):
    cmd = ['node', Path(__file__).resolve().with_name('poses.cjs')]
    cmd.append(json.dumps(dict(items=items, phases=phases)))
    with subprocess.Popen(cmd, cwd=root, stdout=subprocess.PIPE) as process:
        stream = process.stdout
        result = json.loads(stream.readline())
        hands = [Surface(stream, row) for row in result.pop('hands')]
        if len(hands) != 2:
            raise ValueError('Expected both hands')
        result['hands'] = dict(zip('LR', (hand.stats for hand in hands)))
        for item in items:
            rows = [[hand.measure(stream) for hand in hands] for _ in phases]
            result[item] = {side: list(values) for side, values in zip('LR', zip(*rows))}
        if stream.read(1) or process.wait():
            raise RuntimeError(f'Invalid pose stream from {root}')
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--sweep', action='store_true')
    parser.add_argument('--baseline', type=Path, help='Local v0.20.46 tree for comparison')
    parser.add_argument('--out', type=Path)
    args = parser.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
    items = ('rifle', 'pistol')
    phases = [2+2.5*i for i in range(40)] if args.sweep else [2, 17, 52, 94.5]
    report = dict(blender=bpy.app.version_string, preset='nomada', aimWeight=.2,
                  phasesPercent=phases, columns=['intersectionPairs', 'normalFlips', 'maxWebGrowthMm'])
    if args.baseline:
        report['baseline'] = run(args.baseline, items, phases)
    current = report['current'] = run(Path.cwd(), items, phases)
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(json.dumps(report, indent=2, allow_nan=False)+'\n')
    if current['materials'] != ['skin', 'nails'] or any(v['degenerate'] for v in current['hands'].values()):
        raise ValueError(f"Unexpected hand geometry {current['hands']}")
    for item in items:
        for side, rows in current[item].items():
            for phase, (pairs, flips, growth) in zip(phases, rows):
                if pairs or flips or growth >= 15:
                    raise ValueError((item, side, phase, pairs, flips, growth))
            print(f"{item} {side}: {len(rows)} phases, maximum web growth {max(r[2] for r in rows):.3f} mm")


if __name__ == '__main__':
    main()
