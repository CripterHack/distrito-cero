"""Check the player's high-detail surface across the creator grid and eleven head poses."""
import itertools
import json
from pathlib import Path
import subprocess
import sys

from mathutils.bvhtree import BVHTree
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
LEVELS = {name: [-1, -.5, 0, .5, 1] for name in ('build', 'neck', 'face', 'neckLength')}

POSES = [{}, {'lookYaw': -.7}, {'lookYaw': .7},
         {'lookPitch': -.35, 'lookRoll': .15}, {'lookPitch': .35, 'lookRoll': -.15}]
AXES = [{'lookYaw': -.85}, {'lookYaw': .85}, {'lookPitch': -.34},
        {'lookPitch': .4}, {'lookRoll': -.22}, {'lookRoll': .22}]


# Fit each unique position once. Keep the UV splits and their weights when
# assembling the original index list for the intersection tests.
SAMPLE = r"""
const assert = require('node:assert/strict');
global.DC = {Renderer: class {}, Simulation: class {}};
for (const name of ['core', 'character-fit', 'character-motion', 'skin-rig', 'dual-quaternion', 'hero-asset', 'realism-renderer', 'appearance'])
  require('./src/' + name + '.js');
const part = DC.HeroAsset.parts.find(p => p.name === 'face');
const raw = DC.Realism.decode(part), data = raw.slice();
DC.Realism.fitFace?.(data);
const joints = [], weights = [];
const positions = new Map(), source = [], fitted = [], indices = [];
for (let i = 0; i < data.length; i += 16) {
  const base = raw.slice(i, i+3), p = data.slice(i, i+3), key = base.join();
  assert.deepEqual(raw.subarray(i+6, i+16), data.subarray(i+6, i+16));
  if (!positions.has(key)) {
    positions.set(key, source.length); source.push(base); fitted.push(p);
    joints.push(data.slice(i+8, i+12)); weights.push(data.slice(i+12, i+16));
  }
  const index = positions.get(key);
  assert.deepEqual(fitted[index], p);
  assert.deepEqual(joints[index], data.subarray(i+8, i+12));
  assert.deepEqual(weights[index], data.subarray(i+12, i+16));
  indices.push(index);
}
function emit(array) { process.stdout.write(Buffer.from(array.buffer)); }
emit(Uint32Array.of(source.length, indices.length));
emit(Uint32Array.from(indices));
const xyz = new Float32Array(source.length*3);
function write(points) {
  points.forEach((p, i) => xyz.set(p, i*3));
  emit(xyz.slice());
}
write(source);
write(fitted);
for (const {build, neck, face, neckLength, pose} of JSON.parse(process.argv[1])) {
  const drop = DC.CharacterFit.drop(neckLength);
  const points = fitted.map(p => DC.CharacterFit.point(DC.Appearance.shapePoint(p, 40, build, face, neck), drop));
  if (pose) {
    const rig = DC.SkinRig.pose({...pose, neckDrop:drop}, 1);
    const palette = DC.DualQuaternion.pack(rig.matrices);
    write(points.map((p, i) => DC.DualQuaternion.transform(palette, p, joints[i], weights[i])));
  } else write(points);
}
"""


def deform(looks, root=ROOT):
    data = subprocess.check_output(['node', '-e', SAMPLE, json.dumps(looks)], cwd=root)
    vertices, count = np.frombuffer(data, '<u4', 2).tolist()
    indices = np.frombuffer(data, '<u4', count, 8).reshape(-1, 3)
    xyz = np.frombuffer(data, '<f4', offset=8 + 4*count).reshape(len(looks) + 2, vertices, 3)
    assert np.isfinite(xyz).all() and indices.max() < vertices
    return indices, xyz


def intersections(points, triangles):
    tree = BVHTree.FromPolygons(points.tolist(), triangles, all_triangles=True)
    return sorted((i, j) for i, j in tree.overlap(tree)
                  if i < j and set(triangles[i]).isdisjoint(triangles[j]))


def areas(points, indices):
    a, b, c = points[indices].astype(float).transpose(1, 0, 2)
    return np.cross(b-a, c-a)


def head_poses(root, poses):
    # Nómada, Aurora and neutral, then all 16 combinations of extreme values.
    profiles = [(-.25, 0, -.24, 0), (-.1, 0, -.65, 0), (0, 0, 0, 0)]
    profiles.extend(itertools.product((-1, 1), repeat=4))
    looks = [dict(zip(LEVELS, profile), pose=pose) for profile in profiles for pose in poses]
    indices, xyz = deform(looks, root)
    triangles = indices.tolist()
    contacts = [intersections(points, triangles) for points in xyz[2:]]
    return {'samples': len(looks), 'withContacts': sum(bool(c) for c in contacts),
            'maxPairs': max(map(len, contacts)), 'uniquePairs': sorted(set(itertools.chain(*contacts)))}


def main(previous, output):
    looks = [dict(zip(LEVELS, row)) for row in itertools.product(*LEVELS.values())]
    indices, xyz = deform(looks)
    source, fitted = xyz[:2]
    triangles = indices.tolist()
    original = areas(source, indices)
    original_area = np.linalg.norm(original, axis=1)
    report = {'levels': LEVELS, 'combinations': len(looks), 'triangles': len(indices),
              'uniquePoints': len(source), 'originalContacts': intersections(source, triangles)}
    changes = np.flatnonzero(np.any(fitted != source, axis=1))
    report['repairs'] = [
        {'fromMM': np.round(source[i].astype(float)*1000, 2).tolist(),
         'toMM': np.round(fitted[i].astype(float)*1000, 2).tolist(),
         'corners': int((indices == i).sum())} for i in changes]
    assert len(changes) == 5 and not intersections(fitted, triangles)
    low, high, cosine = 1., 1., 1.
    for look, points in zip(looks, xyz[2:], strict=True):
        contacts = intersections(points, triangles)
        assert not contacts, (look, contacts)
        vectors = areas(points, indices)
        area = np.linalg.norm(vectors, axis=1)
        dot = (original * vectors).sum(axis=1)
        assert (dot > 0).all(), (look, np.where(dot <= 0))
        ratio = area / original_area
        low, high = min(low, ratio.min()), max(high, ratio.max())
        cosine = min(cosine, (dot / (area * original_area)).min())
    report.update(crossings=0, minAreaRatio=round(float(low), 6), maxAreaRatio=round(float(high), 6),
                  minNormalCosine=round(float(cosine), 6))
    for name, poses in (('headPoses', POSES), ('axisLimits', AXES)):
        report[name] = {'poses': poses, 'antes': head_poses(previous, poses), 'despues': head_poses(ROOT, poses)}
        assert report[name]['antes']['withContacts'] > 0
        assert report[name]['despues']['withContacts'] == 0, report[name]
    output.write_text(json.dumps(report, indent=2) + '\n')
    print(report)


if __name__ == '__main__':
    main(*map(Path, sys.argv[sys.argv.index('--') + 1:]))
