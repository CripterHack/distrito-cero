"""Check the free gait against the same hand, cuff and torso regions as SPEC-028."""
from collections import Counter
import json
from pathlib import Path
import subprocess
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE.parent / '028-recarga-cargadores'))
from superficies import regions, brazos

rig, output = sys.argv[sys.argv.index('--') + 1:]
config = dict(profiles=[['nomada', -.25, 0], ['aurora', -.10, 1]],
              conditions=[['reposo', 0, 0], ['marcha', 1.4, 0], ['trote', 3.3, 0],
                          ['carrera', 6.2, 0], ['agachado', 1.4, 1]], frames=16)
pairs = [(arm, area) for arm in ('L', 'R') for area in ('torso', 'waist', 'outerCuff', 'sleeve', 'face')]
pairs.extend([('sleeve', 'torso'), ('sleeve', 'waist'), ('cuff', 'torso'), ('cuff', 'waist')])

command = ['node', HERE / 'movimiento-ropa.cjs', rig, json.dumps(config)]
with subprocess.Popen(command, stdout=subprocess.PIPE) as proc:
    stream = proc.stdout
    report = json.loads(stream.readline())
    topology = {k: {'v': np.asarray(v['v']), 'faces': np.asarray(v['f'])}
                for k, v in report.pop('topology').items()}
    result = {}
    for preset, build, outfit in config['profiles']:
        groups = regions(topology, not outfit)
        keys = ['0skin', '0nails', '40face'] + (
            ['31jacket', '32pants'] if outfit else ['54jacket', '55shirt', '56jeans'])
        for name, *_ in config['conditions']:
            hits = []
            for j in range(config['frames']):
                xyz = {k: brazos.read_points(stream, len(topology[k]['v'])) for k in keys}
                meshes = {k: brazos.tree(xyz, v) for k, v in groups.items()}
                hits.append({a+'-'+b: len(hit) for a, b in pairs if (hit := meshes[a].overlap(meshes[b]))})
            result[preset+'-'+name] = hits
            print(preset, name, sum((Counter(d) for d in hits), Counter()), flush=True)
    if stream.read(1) or proc.wait():
        raise RuntimeError('Invalid free-gait vertex stream')
    report.update(hits=result, config=config)
    Path(output).write_text(json.dumps(report)+'\n')
