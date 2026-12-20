"""Measure the actual LOD0 surfaces and arms during a staged reload with Blender."""
from collections import Counter
from pathlib import Path
import hashlib
import json
import subprocess
import sys

import bpy
from mathutils.bvhtree import BVHTree
import numpy as np

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE.parent/'026-contacto-manos'))
import brazos

CONFIG = {
    'profiles': [['nomada', -.25, 0], ['aurora', -.10, 1]],
    'items': ['smg', 'rifle', 'sniper', 'gauss', 'emp'],
    'cases': [
        dict(crouch=0, aim=0, pitch=0, phases=[
            0,6,8,10,13,16,18,20,22,23,24,25,26,27,30,32,40,46,52,
            62,72,78,80,81,82,83,84,85,86,88,90,94,97,100]),
        dict(crouch=1, aim=1, pitch=.3, phases=[0,13,20,24,27,32,40,52,72,80,82,84,88,90,94,100]),
        dict(crouch=1, aim=.5, pitch=-.75, phases=[13,24,40,52,78,90]),
    ]
}
DIGITS = ('index', 'middle', 'ring', 'little', 'thumb')
ROLES = ('magazine', 'grip', 'body')


def regions(topology, urban):
    batches = {}

    def add(name, key, mask=slice(None)):
        faces = topology[key]['faces'][mask]
        if len(faces):
            batches.setdefault(name, []).append((key, faces))

    for key in ('0skin', '0nails'):
        left = topology[key]['v'][topology[key]['faces'][:, 0], 0] < 0
        add('L', key, left)
        add('R', key, ~left)
    add('face', '40face')
    # Same armhole and cuff exclusions as SPEC-026, plus jeans and waist.
    for key in (('54jacket','55shirt','56jeans') if urban else ('31jacket','32pants')):
        mesh = topology[key]
        _, y, weight, lining = mesh['v'][mesh['faces']].transpose(2, 0, 1)
        arm = (weight > .75).all(axis=1)
        trunk = (weight < .25).all(axis=1)
        add('torso', key, trunk & (y > .85).all(axis=1))
        add('waist', key, trunk & (y > .67).all(axis=1) & (y <= .85).any(axis=1))
        cuff = arm & (y < .96).any(axis=1)
        add('sleeve', key, arm & ~cuff)
        add('cuff', key, cuff)
        if key == '54jacket':
            add('outerCuff', key, cuff & ~lining.any(axis=1))
        elif key == '31jacket':
            add('outerCuff', key, cuff & (y >= .884).all(axis=1))
        elif key == '32pants':
            add('outerCuff', key, cuff & (np.ptp(y, axis=1) > .001))
    return {key:brazos.index_batches(value) for key,value in batches.items()}


def signed_mm(vertices, magazine):
    # Corners 0,1,3,4 in the actual triangle stream form the three box edges.
    m = magazine.astype(float)
    origin, axes = m[0], m[[5, 1, 6]] - m[0]
    lengths = np.linalg.norm(axes, axis=1)
    axes /= lengths[:, None]
    check = (m-origin) @ axes.T
    if (np.max(np.abs(lengths - [.058, .18, .095])) > 2e-6
            or np.max(np.abs(axes @ axes.T - np.eye(3))) > 1e-5
            or np.max(np.minimum(abs(check), abs(check-lengths))) > 2e-6
            or len(np.unique(m, axis=0)) != 8):
        raise ValueError('Unexpected magazine shape or transform')
    d = np.abs((vertices-origin) @ axes.T - lengths/2) - lengths/2
    return 1000 * (np.linalg.norm(np.maximum(d, 0), axis=1) + np.minimum(d.max(axis=1), 0))


def hand_labels(topology, indexed):
    vertices, triangles = indexed
    labels = [topology[k]['labels'][i] for k, ids in vertices for i in ids]
    # Match SPEC-026. Only use the majority joint to locate an intersection.
    return [Counter(labels[i] for i in face).most_common(1)[0][0] for face in triangles]


def arm_metrics(points):
    def angle(a, b):
        value = np.dot(a,b) / (np.linalg.norm(a)*np.linalg.norm(b))
        return float(np.degrees(np.arccos(np.clip(value,-1,1))))

    shoulder, elbow, wrist, palm = points.astype(float)
    upper, lower = elbow-shoulder, wrist-elbow
    return dict(elevationDeg=angle(upper,[0,-1,0]), elbowDeg=angle(upper,lower),
                wristDeg=angle(lower,palm-wrist), reachMm=float(np.linalg.norm(wrist-shoulder)*1000))


def crossings(meshes, labels):
    counts = Counter()
    for hand in ('L','R'):
        for role in ROLES:
            key = hand+'-'+role
            for i, _ in meshes[hand].overlap(meshes[role]):
                bone = labels[hand][i]
                section = 'distal' if bone[-2]=='2' else 'otherDigit' if bone[-2].isdigit() else 'palm'
                counts[key] += 1
                counts[key+'/'+section] += 1
                if role == 'magazine' or bone.startswith('little'):
                    counts[key+'/'+bone] += 1
    counts['L-R'] = len(meshes['L'].overlap(meshes['R']))
    for name in ('L','R',*ROLES):
        # The inside of the player's own cuff stays in contact with the wrist.
        targets = ('outerCuff','sleeve','torso','waist','face')
        if name in ROLES:
            targets += ('cuff',)
        for target in targets:
            counts[name+'-'+target] = len(meshes[name].overlap(meshes[target]))
    return counts


def evaluate(stream):
    report = json.loads(stream.readline())
    topology = report.pop('topology')
    for mesh in topology.values():
        mesh['v'] = np.asarray(mesh['v'])
        mesh['faces'] = np.asarray(mesh.pop('f'))
    skin = np.asarray(topology['0skin']['labels'])
    distal = [np.where(skin == name+'2L')[0] for name in DIGITS]
    left = [topology[k]['v'][:,0] < 0 for k in ('0skin','0nails')]
    triangles = {}
    rows, palette = {}, hashlib.sha256()
    for preset, _, outfit in CONFIG['profiles']:
        indexed = regions(topology, outfit==0)
        counts = triangles[preset] = {k:len(v[1]) for k,v in indexed.items()}
        assert counts['L'] == counts['R'] == 8596 and counts['face'] == 9672
        labels = {hand:hand_labels(topology,indexed[hand]) for hand in 'LR'}
        keys = ['0skin','0nails','40face'] + (
            ['54jacket','55shirt','56jeans'] if not outfit else ['31jacket','32pants'])
        for item in CONFIG['items']:
            faces = {k:np.arange(3*report['equipment'][item][k]).reshape(-1,3).tolist() for k in ROLES}
            assert len(faces['magazine']) == 12
            for stance, case in enumerate(CONFIG['cases']):
                for phase in case['phases']:
                    block = stream.read(32)
                    if len(block)!=32:
                        raise EOFError('Incomplete pose')
                    palette.update(block)
                    arms = brazos.read_points(stream,8).reshape(2,4,3)
                    props = {k:brazos.read_points(stream,3*len(f)) for k,f in faces.items()}
                    xyz = {k:brazos.read_points(stream,len(topology[k]['v'])) for k in keys}
                    meshes = {k:brazos.tree(xyz,v) for k,v in indexed.items()}
                    for k,f in faces.items():
                        meshes[k] = BVHTree.FromPolygons(props[k].tolist(),f,all_triangles=True)
                    distances = signed_mm(xyz['0skin'], props['magazine'])
                    nails = signed_mm(xyz['0nails'], props['magazine'])
                    rows[preset,item,stance,phase] = dict(
                        hits=crossings(meshes,labels), arms=list(map(arm_metrics,arms)),
                        left=float(min(distances[left[0]].min(), nails[left[1]].min())),
                        right=float(min(distances[~left[0]].min(), nails[~left[1]].min())),
                        pads=[float(distances[ids].min()) for ids in distal])
            print(report['version'], preset, item, len(rows), flush=True)
    if stream.read(1):
        raise ValueError('Extra bytes at end of stream')
    report['palettesSha256'] = palette.hexdigest()
    report['triangles'] = triangles
    return report, rows


def run(root):
    command = ['node', HERE/'superficies.cjs', json.dumps(CONFIG)]
    with subprocess.Popen(command,stdout=subprocess.PIPE,cwd=root) as proc:
        report, rows = evaluate(proc.stdout)
        if proc.wait():
            raise RuntimeError('Equipment stream failed')
    return report, rows


def is_closed(key):
    # All five pads are wrapped after approach and before opening.
    return 30 <= key[-1] <= 80


def is_heavy(key):
    return key[1] in ('gauss','emp')


def arm_summary(rows):
    result = {}
    for i,side in enumerate('LR'):
        sample = {key:row['arms'][i] for key,row in rows.items()}
        result[side] = {}
        for metric in next(iter(sample.values())):
            key = max(sample, key=lambda key:sample[key][metric])
            result[side][metric] = [round(sample[key][metric],3), *key]
        result[side]['minElbowDeg'] = round(min(x['elbowDeg'] for x in sample.values()),3)
    return result


def compare(before, after):
    if before.keys() != after.keys():
        raise ValueError('Different pose sets')
    keys = sorted({k for records in (before,after) for row in records.values() for k in row['hits']})
    groups = {'all':list(before), 'closed':[k for k in before if is_closed(k)],
              'heavy':[k for k in before if is_heavy(k)],
              'heavyClosed':[k for k in before if is_heavy(k) and is_closed(k)]}
    def changes(key, group):
        a = [before[k]['hits'][key] for k in group]
        b = [after[k]['hits'][key] for k in group]
        return [sum(bool(v) for v in a), sum(bool(v) for v in b),
                sum(a), sum(b), sum(not x and bool(y) for x,y in zip(a,b))]

    summary = {}
    for name, group in groups.items():
        crossings = {key:changes(key,group) for key in keys}
        profiles = {preset:changes('magazine-cuff',[k for k in group if k[0]==preset])
                    for preset,_,_ in CONFIG['profiles']}
        summary[name] = dict(poses=len(group), magazineCuffByProfile=profiles,
                             crossings={k:v for k,v in crossings.items() if any(v)})
    for name,records in [('antes',before),('despues',after)]:
        closed = [records[k]['pads'] for k in groups['closed']]
        data = dict(minLeftMm=round(min(row['left'] for row in records.values()),4),
                    minRightMm=round(min(row['right'] for row in records.values()),4),
                    closedPadMm={d:[round(min(x),4),round(max(x),4)]
                                 for d,x in zip(DIGITS,zip(*closed))})
        for group in ('heavy', 'heavyClosed', 'all'):
            data[group] = arm_summary({k:records[k] for k in groups[group]})
        summary[name] = data
    return summary


def result(baseline, current):
    previous, before = baseline
    updated, after = current
    shared = {}
    for key in ('triangles','equipment','geometrySha256'):
        if previous[key] != updated[key]:
            raise ValueError('Different mesh data: '+key)
        shared[key] = previous.pop(key)
        updated.pop(key)
    return dict(blender=bpy.app.version_string, sampling=CONFIG, **shared,
                sources=dict(antes=previous, despues=updated),
                crossingColumns=['posesBefore','posesAfter','pairsBefore','pairsAfter','newPoses'],
                armPeakColumns=['value','profile','item','case','phase'], **compare(before,after))


def check(report):
    if report['all']['poses']!=560:
        raise ValueError('Unexpected reload sample count')
    if report['all']['crossings'].get('L-magazine',[0,0])[1] or report['despues']['minLeftMm']<0:
        raise ValueError('Left hand intersects the magazine')
    if report['all']['crossings'].get('L-body/little2L',[0])[-1]:
        raise ValueError('New fore-end crossing at the left little finger')
    for key in ('L','R',*ROLES):
        for area in ('torso','waist'):
            if report['heavyClosed']['crossings'].get(key+'-'+area,[0,0])[1]:
                raise ValueError((key,area,'heavyClosed'))
    for digit,(lo,hi) in report['despues']['closedPadMm'].items():
        if not 0 <= lo <= hi < 1.5:
            raise ValueError((digit,lo,hi))
    for key in ('L-R','L-sleeve','R-sleeve','L-outerCuff','R-outerCuff','L-face','R-face'):
        if report['all']['crossings'].get(key,[0,0])[1]:
            raise ValueError(key)


if __name__ == '__main__':
    base, current, output = sys.argv[sys.argv.index('--')+1:]
    report = result(run(base),run(current))
    Path(output).write_text(json.dumps(report,allow_nan=False)+'\n')
    check(report)
