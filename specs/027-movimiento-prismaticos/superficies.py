"""Run the optical arm, sleeve and face checks with the actual prop triangles."""
import hashlib
import itertools
import json
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
PREVIOUS = HERE.parent / '026-contacto-manos'
sys.dont_write_bytecode = True
sys.path.insert(0, str(PREVIOUS))
import brazos


def measure(meshes):
    counts = brazos.measure(meshes)
    for side in ('leftHand', 'rightHand'):
        hand = meshes[side]
        counts[side + 'Optics'] = len(hand.overlap(meshes['optics']))
    return counts


# Five-field stages repeat the fixed poses of SPEC-026. The additional
# stages start with aim weight zero and run equipmentStep up to a given tick.
FIXED = list(itertools.product([0, 1], [-.75, 0, .75], [1, .904, .75, .5, .25, 0]))
# Check the reduced eyebrow clearance near the observer when crouching.
FIXED.extend(itertools.product([1], [.5, .75], [.8, .85]))
MOVING = list(itertools.product([0, 1], [-.75, 0, .75], [0], [1, 2, 3, 4, 5, 76, 77, 78, 79, 80, 81]))


def run(root):
    source = hashlib.sha256((root / 'src/equipment-geometry.js').read_bytes()).hexdigest()
    poses = [list(pose) for pose in FIXED + MOVING]
    geometry = brazos.run(root, poses, measure)
    motion = json.loads(subprocess.check_output(['node', PREVIOUS / 'brazos.cjs', '--motion'], cwd=root))
    if len(motion) != 6 or len(geometry['samples']) != 2:
        raise ValueError('Expected six optical motion cycles and two surface profiles')
    return dict(version=json.loads((root / 'version.json').read_text())['version'],
                equipmentSha256=source, geometry=geometry, motion=motion)


if __name__ == '__main__':
    root, out, *reference = sys.argv[sys.argv.index('--') + 1:]
    result = run(Path(root))
    report = dict(despues=result)
    if reference:
        baseline = json.loads(Path(reference[0]).read_text())['despues']
        for key in ['columns', 'poses', 'blender']:
            if baseline['geometry'][key] != result['geometry'][key]:
                raise ValueError('Non-comparable results: ' + key)
        report = dict(antes=baseline, despues=result)
    Path(out).write_text(json.dumps(report, allow_nan=False) + '\n')
    if reference:
        for sample in result['geometry']['samples']:
            for pose, row in zip(result['geometry']['poses'], sample['pairs'], strict=True):
                if any(row):
                    raise ValueError((sample['profile'], pose, dict(zip(result['geometry']['columns'], row))))
