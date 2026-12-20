"""Compare LOD0 arm, hand, clothing and binocular triangle sets with Blender."""
import hashlib
import itertools
import json
from pathlib import Path
import subprocess
import sys

import bpy
from mathutils.bvhtree import BVHTree
import numpy as np


def read_points(stream, count):
    data = stream.read(12 * count)
    xyz = np.frombuffer(data, dtype='<f4').reshape(count, 3)
    if not np.isfinite(xyz).all():
        raise ValueError('Non-finite point in BVH sample')
    return xyz


def groups(topology, urban):
    # Each entry is a list of triangle batches in the same part's vertex space.
    result = {}

    def add(name, key, mask=slice(None)):
        triangles = topology[key]['faces'][mask]
        if len(triangles):
            result.setdefault(name, []).append((key, triangles))

    for key in ('0skin', '0nails'):
        left = topology[key]['v'][topology[key]['faces'][:, 0], 0] < 0
        add('leftHand', key, left)
        add('rightHand', key, ~left)
    add('face', '40face')
    add('optics', 'optics')
    for key in (('54jacket', '55shirt') if urban else ('31jacket', '32pants')):
        mesh = topology[key]
        x, y, weight, lining = mesh['v'][mesh['faces']].transpose(2, 0, 1)
        # Keep the shared armhole seam out of both sets.
        arm = (weight > .75).all(axis=1)
        add('torso', key, (weight < .25).all(axis=1) & (y > .85).all(axis=1))
        add('leftSleeve', key, arm & (x < 0).all(axis=1))
        add('rightSleeve', key, arm & (x > 0).all(axis=1))
        add('forearm', key, arm & (y < 1.18).any(axis=1))
        add('upperArm', key, arm & (y >= 1.27).all(axis=1))
        cuff = arm & (y < .96).any(axis=1)
        # Count all cuff triangles against the prop. Only the outer layer
        # is expected to stay clear of the player's own skin (unit 023).
        add('cuff', key, cuff)
        add('sleeve', key, arm & ~cuff)
        if key == '54jacket':
            add('outerCuff', key, cuff & ~lining.any(axis=1))
        elif key == '31jacket':
            add('outerCuff', key, cuff & (y >= .884).all(axis=1))
        elif key == '32pants':
            add('trim', key, cuff & (np.ptp(y, axis=1) > .001))
    return result


def index_batches(batches):
    # Remap once. UV seams can share positions only when weights also match.
    vertices, triangles = [], []
    count = 0
    for key, faces in batches:
        ids, indices = np.unique(faces.ravel(), return_inverse=True)
        triangles.extend((indices.reshape(-1, 3) + count).tolist())
        vertices.append((key, ids))
        count += len(ids)
    return vertices, triangles


def tree(xyz, indexed):
    vertices, faces = indexed
    points = np.concatenate([xyz[key][ids] for key, ids in vertices])
    return BVHTree.FromPolygons(points.tolist(), faces, all_triangles=True)


def measure(meshes):
    def pairs(a, b):
        return len(meshes[a].overlap(meshes[b]))

    hands = ('leftHand', 'rightHand')
    sleeves = ('leftSleeve', 'rightSleeve')
    outer = ('outerCuff', 'trim') if 'trim' in meshes else ('outerCuff',)
    return {
        'opticsCuff': pairs('optics', 'cuff'),
        'opticsSleeve': pairs('optics', 'sleeve'),
        'opticsFace': pairs('optics', 'face'),
        'opticsTorso': pairs('optics', 'torso'),
        'handOuterCuff': sum(pairs(h, c) for h in hands for c in outer),
        'handSleeve': sum(pairs(h, 'sleeve') for h in hands),
        'handFace': sum(pairs(h, 'face') for h in hands),
        'handTorso': sum(pairs(h, 'torso') for h in hands),
        'handHand': pairs(*hands),
        'sleeveFace': sum(pairs(a, 'face') for a in sleeves),
        'sleeveTorso': sum(pairs(a, 'torso') for a in sleeves),
        'sleeveSleeve': pairs(*sleeves),
        'forearmUpperArm': pairs('forearm', 'upperArm'),
    }


# Check the mesh independently of the triangle stream. The offset eyecups
# in SPEC-027 add 512 triangles to the two earlier releases.
OPTICS_TRIANGLES = {
    '770f3012d84d10289fbdbdf10e2ab850b2694568575bd472da7d750f941295cb': 588,
    '52232f12ac52bf90d209c1b9f33d6f312d9f80e07d67550369e649ff596fce91': 1100,
}


def run(root, poses=None, evaluate=measure, optics_triangles=None):
    if optics_triangles is None:
        source = hashlib.sha256((Path(root) / 'src/equipment-geometry.js').read_bytes()).hexdigest()
        if source not in OPTICS_TRIANGLES:
            raise ValueError('Unknown equipment source, specify optics_triangles in brazos.run')
        optics_triangles = OPTICS_TRIANGLES[source]
    profiles = [('nomada', -.25), ('aurora', -.1)]
    if poses is None:
        poses = list(itertools.product([0, 1], [-.75, 0, .75], [1, .904, .75, .5, .25, 0]))
    stages = [[name, build, *pose] for name, build in profiles for pose in poses]
    command = ['node', Path(__file__).with_suffix('.cjs'), json.dumps(stages)]
    with subprocess.Popen(command, stdout=subprocess.PIPE, cwd=root) as proc:
        stream = proc.stdout
        report = json.loads(stream.readline())
        topology = report.pop('topology')
        for key, mesh in topology.items():
            mesh['faces'] = np.asarray(mesh.pop('f'))
            if key != 'optics':
                mesh['v'] = np.asarray(mesh['v'])
        report['blender'] = bpy.app.version_string
        report['samples'] = []
        for profile, build in profiles:
            urban = profile == 'nomada'
            regions = groups(topology, urban)
            counts = {k: sum(len(f) for _, f in batches) for k, batches in regions.items()}
            assert counts['leftHand'] == counts['rightHand'] == 8596
            assert counts['optics'] == optics_triangles
            keys = ['0skin', '0nails', '40face'] + (
                ['54jacket', '55shirt'] if urban else ['31jacket', '32pants'])
            indexed = {k: index_batches(batches) for k, batches in regions.items()}
            data, palettes = [], hashlib.sha256()
            for _ in poses:
                palette = stream.read(32)
                if len(palette) != 32:
                    raise EOFError('Missing pose matrices hash')
                palettes.update(palette)
                xyz = {'optics': read_points(stream, 3 * counts['optics'])}
                for key in keys:
                    xyz[key] = read_points(stream, len(topology[key]['v']))
                meshes = {k: tree(xyz, batches) for k, batches in indexed.items()}
                data.append(evaluate(meshes))
            report['samples'].append(dict(
                profile=profile, build=build, triangles=counts,
                palettesSha256=palettes.hexdigest(), pairs=[list(row.values()) for row in data]))
            report['columns'] = list(data[0])
            print(profile, {k: sum(row[k] > 0 for row in data) for k in data[0]}, flush=True)
        if stream.read() or proc.wait() != 0:
            raise RuntimeError('Incomplete or unexpected pose data')
    report['poses'] = poses
    return report


if __name__ == '__main__':
    source, output = sys.argv[sys.argv.index('--') + 1:]
    Path(output).write_text(json.dumps(run(source), allow_nan=False) + '\n')
