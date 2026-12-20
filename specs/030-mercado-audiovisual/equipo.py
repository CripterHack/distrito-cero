"""Blender 4.3.2. Intersect new equipment triangles with the posed LOD0 skin and clothes."""
from collections import Counter
from pathlib import Path
import hashlib
import json
import struct
import subprocess
import sys

import bpy
from mathutils.bvhtree import BVHTree
import numpy as np

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path.cwd()/'specs/028-recarga-cargadores'))
from superficies import CONFIG, regions, brazos

items = ['pistol','revolver','smg','rifle','sniper','shotgun']
cases = [dict(**case, items=items) for case in CONFIG['cases']]
cases += [dict(items=items, crouch=0, aim=1, pitch=0, pressure=True, phases=[i/10 for i in range(11)])]
cfg = dict(profiles=CONFIG['profiles'], cases=cases)


def bodies(path):
    data = Path(path).read_bytes()
    size, = struct.unpack_from('<I', data, 12)
    g = json.loads(data[20:20+size])
    result = {}
    for i in g['scenes'][0]['nodes']:
        top = g['nodes'][i]
        groups = []
        for j in top['children']:
            node = g['nodes'][j]
            if node['extras']['role'] != 'body':
                continue
            part = g['meshes'][node['mesh']]['primitives'][0]
            acc = g['accessors'][part['attributes']['POSITION']]
            view = g['bufferViews'][acc['bufferView']]
            assert view['byteStride']==32 and acc['componentType']==5126
            groups.append(np.frombuffer(data, '<f4', count=acc['count']*8,
                          offset=28+size+view['byteOffset']).reshape(-1,3,8)[:,:,:3])
        result[top['name']] = np.concatenate(groups).copy()
    return result


def collect(stream, changes, new):
    report = json.loads(stream.readline())
    topology = report['topology']
    for mesh in topology.values():
        mesh['v'] = np.asarray(mesh['v'])
        mesh['faces'] = np.asarray(mesh.pop('f'))
    result = {}
    for name,_,outfit in cfg['profiles']:
        indexed = regions(topology,outfit==0)
        keys = ['0skin','0nails','40face']+(['54jacket','55shirt','56jeans'] if not outfit else ['31jacket','32pants'])
        for n,case in enumerate(cases):
            for item in case['items']:
                sizes = report['equipment'][item]['sizes']
                assert sizes['body'] == len(new[item])
                ids = changes[item]
                triangles = np.arange(len(ids)*3).reshape(-1,3).tolist()
                for phase in case['phases']:
                    assert len(stream.read(32))==32
                    props = {k:brazos.read_points(stream,3*v) for k,v in sizes.items() if v}
                    xyz = {k:brazos.read_points(stream,len(topology[k]['v'])) for k in keys}
                    points = props['body'].reshape(-1,3,3)[ids].reshape(-1,3)
                    shell = BVHTree.FromPolygons(points.tolist(),triangles,all_triangles=True)
                    hits = Counter()
                    for k in ['L','R','torso','waist','face','cuff','sleeve']:
                        pairs = shell.overlap(brazos.tree(xyz,indexed[k]))
                        if pairs:
                            hits[k]=len(pairs)
                            print('HIT',name,n,item,phase,k,len(pairs),np.round(new[item][ids[pairs[0][0]]].mean(axis=0)*1000,1).tolist(),flush=True)
                    result[name,item,n,phase] = hits
            print(name,n,len(result),flush=True)
    assert not stream.read(1)
    return result


old, target = sys.argv[sys.argv.index('--')+1:]
before, after = bodies(old), bodies('assets/dc019-equipment.glb')
changes = {}
for item in items:
    ref = {t.tobytes() for t in before[item]}
    changes[item] = [i for i,t in enumerate(after[item]) if t.tobytes() not in ref]
    assert changes[item]
cmd = ['node', 'specs/029-indice-derecho/superficies.cjs', json.dumps(cfg)]
with subprocess.Popen(cmd,stdout=subprocess.PIPE) as proc:
    rows = collect(proc.stdout, changes, after)
    assert not proc.wait()
report = dict(blender=bpy.app.version_string, poses=len(rows),
              changes={k:len(v) for k,v in changes.items()},
              crossings=dict(sum(rows.values(),Counter())),
              geometry=hashlib.sha256(Path('src/equipment-geometry.js').read_bytes()).hexdigest())
Path(target).write_text(json.dumps(report,indent=2)+'\n')
print(report, flush=True)
assert not report['crossings']
