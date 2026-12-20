"""Compare the index and thumb against the posed LOD0 equipment, fingers and clothing."""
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
sys.path.insert(0, str(HERE.parent/'028-recarga-cargadores'))
import superficies as reload
from superficies import brazos

BASE = reload.CONFIG
CASES = [dict(**s, items=BASE['items'], group='main') for s in BASE['cases']]
CASES += [{**s, 'group':'ends', 'phases':[1,2,3,4,5,7,9,95,96,98,99]} for s in CASES[:2]]
CASES += [dict(items=BASE['items']+['shotgun','launcher','pistol','revolver'], group='pressure', pressure=True,
               crouch=0, aim=1, pitch=0, phases=[i/10 for i in range(11)])]
CONFIG = dict(profiles=BASE['profiles'], cases=CASES)
DRUM = dict(profiles=BASE['profiles'], cases=[{**v,'items':['revolver']} for v in CASES[:-1]])


def distances(points, box):
    # Extract orthogonal axes from the rendered triangles, including the animated magazine.
    m = box.astype(float)
    origin, axes = m[0], m[[5,1,6]]-m[0]
    lengths = np.linalg.norm(axes, axis=1)
    axes /= lengths[:,None]
    local = (m-origin) @ axes.T
    assert len(np.unique(m,axis=0)) == 8 and lengths.min() > .005
    assert np.max(np.abs(axes@axes.T-np.eye(3))) < .0001
    assert np.max(np.minimum(np.abs(local),np.abs(local-lengths))) < 2e-6
    d = np.abs((points-origin)@axes.T-lengths/2)-lengths/2
    return 1000*(np.linalg.norm(np.maximum(d,0), axis=1)+np.minimum(d.max(axis=1),0))


def drum_distances(points, drum):
    # A 16-sided, capped drum. Each segment has two side and two cap triangles.
    shell = drum.reshape(16,12,3).astype(float)
    lo,hi = shell[0,9],shell[0,6]
    assert np.allclose(shell[:,9],lo) and np.allclose(shell[:,6],hi)
    length = np.linalg.norm(hi-lo)
    axis = (hi-lo)/length
    start,end = shell[:,0]-lo,shell[:,1]-lo
    assert np.allclose(np.roll(start,-1,axis=0),end)
    normals = (start+end)*.5
    offsets = np.linalg.norm(normals,axis=1)
    normals /= offsets[:,None]
    z = (points-lo)@axis
    xy = points-lo-z[:,None]*axis
    outside = ((xy@normals.T)-offsets).max(axis=1)>0
    edges = end-start
    delta = xy[:,None,:]-start
    t = np.clip((delta*edges).sum(axis=2)/(edges**2).sum(axis=1),0,1)
    d = np.linalg.norm(delta-t[:,:,None]*edges,axis=2).min(axis=1)
    radial,axial = np.where(outside,d,-d),np.maximum(-z,z-length)
    return 1000*(np.hypot(np.maximum(radial,0),np.maximum(axial,0))+
                 np.minimum(np.maximum(radial,axial),0))


def hand(topology, indexed):
    vertices, faces = indexed
    joints = np.asarray([topology[k]['labels'][i] for k,ids in vertices for i in ids])
    labels = reload.hand_labels(topology,indexed)
    masks = {k:np.char.startswith(joints,k) for k in ('index','thumb')}
    ids = [i for i,label in enumerate(labels) if label.startswith(('index','thumb'))]
    others = [i for i,label in enumerate(labels) if not label.startswith(('hand','forearm'))]
    return dict(joints=joints, labels=labels, masks=masks, ids=ids, others=others, faces=faces,
                vertices=vertices)


def visibility(hand, box):
    # Sparse, orthographic side views of the outer face of the central grip rib.
    origin = box[5].astype(float)
    x,y,z = box[[5,1,6]] - box[0]
    directions = np.radians([0,45,-45,75,-75])
    samples = [origin+y*i/14+z*j/128 for i in range(1,14) for j in range(1,128)]
    counts = {}
    for a in directions:
        v = x*np.cos(a)/np.linalg.norm(x)+z*np.sin(a)/np.linalg.norm(z)
        counts[round(np.degrees(a))] = sum(hand.ray_cast(p+.20*v,-v,.20)[2] is not None
                                           for p in samples)
    return dict(samples=len(samples),occluded=counts)


def evaluate(hand, indexed, xyz, equipment, props, sample, cylinder):
    meshes = {k:brazos.tree(xyz,v) for k,v in indexed.items()}
    for role,points in props.items():
        triangles = np.arange(len(points)).reshape(-1,3).tolist()
        meshes[role] = BVHTree.FromPolygons(points.tolist(),triangles,all_triangles=True)
    hits = Counter()
    for role in ['L','R',*props]:
        for target in ('torso','waist','outerCuff','sleeve','face'):
            hits[role+'-'+target] = len(meshes[role].overlap(meshes[target]))
    for role in props:
        hits[role+'-cuff'] = len(meshes[role].overlap(meshes['cuff']))
    for i,j in meshes['L'].overlap(meshes['R']):
        hits[hand['left'][i]+'-'+hand['labels'][j]] += 1
        hits['L-R'] += 1
        if hand['labels'][j].startswith(('index','thumb')):
            hits[hand['labels'][j][:-2]+'-L'] += 1
    boxes = equipment['boxes']
    seam = set()
    for role in props:
        for side in 'LR':
            for i,j in meshes[side].overlap(meshes[role]):
                hits[side+'-'+role] += 1
                drum = role=='body' and 'drum' in equipment and equipment['drum']<=j<equipment['drum']+64
                if drum:
                    hits[side+'-drum'] += 1
                if side=='L':
                    if cylinder and role=='body':
                        if drum:
                            hits[hand['left'][i]+'-drum'] += 1
                        else:
                            key = next((k for k,v in boxes.items() if v<=j<v+12),'other')
                            hits['L-'+key] += 1
                    continue
                bone = hand['labels'][i]
                if not bone.startswith(('index','thumb')):
                    if role=='magazine':
                        hits[bone+'-magazine'] += 1
                    continue
                digit = bone[:-2]
                target = role
                if role=='body':
                    target = 'drum' if drum else next((k for k,v in boxes.items() if v<=j<v+12),'other')
                hits[digit+'-'+target] += 1
                hits[bone+'-'+target] += 1
                if target=='mid' and digit=='index':
                    seam.add(i)
    faces = hand['faces']
    def subset(rows):
        return brazos.tree(xyz,(hand['vertices'],[faces[i] for i in rows]))
    for i,j in subset(hand['ids']).overlap(subset(hand['others'])):
        # Adjacent triangles in the same skin share a vertex or an edge by construction.
        a,b = hand['ids'][i],hand['others'][j]
        digit = hand['labels'][a][:-2]
        if not hand['labels'][b].startswith(digit) and set(faces[a]).isdisjoint(faces[b]):
            hits[digit+'-'+hand['labels'][b]] += 1
            hits[digit+'-otherDigits'] += 1

    points = np.concatenate([xyz[k][ids] for k,ids in hand['vertices']])
    sections = {k:props['body'][3*j:3*(j+12)] for k,j in boxes.items()}
    if 'magazine' in props:
        sections['magazine'] = props['magazine']
    gaps = {}
    for name,box in sections.items():
        d = distances(points,box)
        gaps[name] = float(d[hand['masks']['index']].min())
        gaps['thumb-'+name] = float(d[hand['masks']['thumb']].min())
        if name=='high':
            gaps['thumb2R-high'] = float(d[hand['joints']=='thumb2R'].min())
        if name=='mid':
            if sample is not None:
                sample.update(visibility(meshes['R'],box))
            for i in seam:
                labels = sorted(hand['joints'][faces[i]])
                assert labels==['index0R','index0R','middle0R']
                gaps['seam-mid'] = min(gaps.get('seam-mid',np.inf),float(d[faces[i]].min()))
            for joint in ('middle0R','handR'):
                gaps[joint+'-mid'] = float(d[hand['joints']==joint].min())
        if name=='magazine':
            gaps['R-magazine'] = float(d.min())
    if 'drum' in equipment:
        i = equipment['drum']*3
        for digit,mask in hand['masks'].items():
            key = 'drum' if digit=='index' else 'thumb-drum'
            gaps[key] = float(drum_distances(points[mask],props['body'][i:i+192]).min())
        if cylinder:
            left = np.concatenate([xyz[k][ids] for k,ids in indexed['L'][0]])
            gaps['L-drum'] = float(drum_distances(left,props['body'][i:i+192]).min())
            for name in ('guard','trigger','receiver'):
                gaps['L-'+name] = float(distances(left,sections[name]).min())
    return hits,gaps


def read(stream, config):
    report = json.loads(stream.readline())
    topology = report.pop('topology')
    for mesh in topology.values():
        mesh['v'] = np.asarray(mesh['v'])
        mesh['faces'] = np.asarray(mesh.pop('f'))
    rows, matrices = {}, hashlib.sha256()
    report['rib'] = {}
    for name,_,outfit in config['profiles']:
        indexed = reload.regions(topology,outfit==0)
        assert len(indexed['L'][1])==len(indexed['R'][1])==8596
        finger = hand(topology,indexed['R'])
        finger['left'] = reload.hand_labels(topology,indexed['L'])
        keys = ['0skin','0nails','40face']+(['54jacket','55shirt','56jeans'] if not outfit else ['31jacket','32pants'])
        for n,case in enumerate(config['cases']):
            for item in case['items']:
                equipment = report['equipment'][item]
                for phase in case['phases']:
                    palette = stream.read(32)
                    assert len(palette)==32
                    matrices.update(palette)
                    props = {k:brazos.read_points(stream,3*v) for k,v in equipment['sizes'].items() if v}
                    xyz = {k:brazos.read_points(stream,len(topology[k]['v'])) for k in keys}
                    sample = report['rib'] if (name,item,n,phase)==('nomada','rifle',0,0) else None
                    rows[case['group'],name,item,n,phase] = evaluate(finger,indexed,xyz,equipment,props,sample,config is DRUM)
            print(report['version'],name,n,len(rows),flush=True)
    report['matricesWithoutRightIndexAndThumbSha256'] = matrices.hexdigest()
    assert not stream.read(1)
    return report,rows


def run(root, config=CONFIG):
    command = ['node', HERE/'superficies.cjs', json.dumps(config)]
    with subprocess.Popen(command,stdout=subprocess.PIPE,cwd=root) as proc:
        report, rows = read(proc.stdout,config)
        if proc.wait():
            raise RuntimeError('Incomplete geometry')
    return report, rows


def ranges(rows, keys):
    names = sorted({k for key in keys for k in rows[key][1]})
    result = {}
    for name in names:
        data = [rows[key][1][name] for key in keys if name in rows[key][1]]
        result[name] = [round(min(data),4),round(max(data),4)]
    return result


def compare(previous, current, config=CONFIG):
    base,before = previous
    update,after = current
    assert before.keys()==after.keys()
    assert base['equipment']==update['equipment']
    # The revolver reload intentionally changes the trajectory of the support arm.
    if config is CONFIG:
        assert base['matricesWithoutRightIndexAndThumbSha256']==update['matricesWithoutRightIndexAndThumbSha256']
    report = dict(blender=bpy.app.version_string, sampling=config, sources=dict(before=base,after=update),
                  columns=['posesBefore','posesAfter','pairsBefore','pairsAfter','newPoses'])

    def changes(keys):
        def delta(name):
            a = [before[key][0][name] for key in keys]
            b = [after[key][0][name] for key in keys]
            return [sum(map(bool,a)),sum(map(bool,b)),sum(a),sum(b),
                    sum(not x and bool(y) for x,y in zip(a,b))]
        names = {k for r in (before,after) for key in keys for k,v in r[key][0].items() if v}
        if config is DRUM:
            names.update(('L-guard','L-drum','L-receiver','L-grip','L-R','L-torso','L-waist','R-torso','R-waist'))
        for digit in ('index','thumb'):
            names.update(digit+'-'+k for k in ('magazine','guard','trigger','receiver','grip','high',
                                               'mid','low','drum','well','otherDigits','L','other'))
        return dict(poses=len(keys),crossings={k:delta(k) for k in sorted(names)},
                    beforeMm=ranges(before,keys),afterMm=ranges(after,keys))

    if config is DRUM:
        assert len(before)==156
        report['all'] = changes(list(before))
        report['held'] = changes([k for k in before if 30<=k[-1]<=80])
        report['at52'] = changes([k for k in before if k[-1]==52])
        report['remainingPhases'] = {
            name:sorted({k[-1] for k in after if after[k][0][name]})
            for name in ('L-R','L-drum','L-guard','L-receiver','L-torso','R-torso')}
        report['newCrossings'] = {
            name:[list(k[1:]) for k in before if not before[k][0][name] and after[k][0][name]]
            for name,values in report['all']['crossings'].items() if values[-1]>0}
        return report
    for group,size in [('main',560),('ends',220),('pressure',198)]:
        sample = [k for k in before if k[0]==group]
        assert len(sample)==size
        report[group] = changes(sample)
    sweep = [k for k in before if k[0]=='pressure']
    for item in ('pistol','revolver'):
        report[item] = changes([k for k in sweep if k[2]==item])
    report['pressed'] = ranges(after,[k for k in sweep if k[-1]==1])
    report['pressureMinMm'] = []
    for phase in CASES[-1]['phases']:
        minima = ranges(after,[k for k in sweep if k[-1]==phase])
        report['pressureMinMm'].append(dict(weight=phase, **{k:minima[k][0]
            for k in ('guard','magazine','well','trigger','receiver','drum')}))
    return report


def check(report):
    for group in ('main','ends','pressure'):
        data = report[group]
        for name,values in data['crossings'].items():
            # The mixed index-middle triangle at the rib is checked separately.
            if name.startswith(('index-','thumb-')) and name!='index-mid':
                assert values[1]==0,(group,name,values)
            if name.endswith(('-torso','-waist','-sleeve','-outerCuff')) or name=='L-R':
                assert values[-1]==0,(group,name,values)
        for key,bounds in data['afterMm'].items():
            # Keep the two distinct contracts in tests/primary-index.test.cjs.
            if key.startswith('thumb'):
                assert bounds[0]>0,(group,key,bounds)
            elif key not in ('R-magazine','seam-mid','middle0R-mid','handR-mid'):
                assert bounds[0]>.3,(group,key,bounds)
        assert data['crossings']['index-mid'][-1]==0
        if 'seam-mid' in data['afterMm']:
            assert data['afterMm']['seam-mid'][0]>=data['beforeMm']['seam-mid'][0]
        assert data['afterMm']['thumb-high'][1]<1.5
        assert data['afterMm']['thumb2R-high'][1]<1.5
        if group!='pressure':
            assert data['afterMm']['R-magazine'][0]>.3
            assert data['afterMm']['guard'][1]<1.5
    assert report['pressed']['trigger'][1]<1.5


def check_revolver(report):
    assert not report['newCrossings'], report['newCrossings']
    assert report['all']['afterMm']['L-drum'][0]>0
    assert report['all']['crossings']['L-drum'][1]==0
    held = report['held']
    assert held['poses']==34 and report['at52']['poses']==6
    for key in ('L-drum','L-guard'):
        assert 0<held['afterMm'][key][0]<=held['afterMm'][key][1]<1.5
    for key,counts in held['crossings'].items():
        if key.endswith(('-torso','-waist')) or key in ('L-body','L-grip','L-R'):
            assert counts[1]==0,(key,counts)


if __name__=='__main__':
    baseline, target, out, *options = sys.argv[sys.argv.index('--')+1:]
    if options not in ([],['--revolver']):
        raise ValueError(options)
    config = DRUM if options else CONFIG
    result = compare(run(baseline,config),run(target,config),config)
    Path(out).write_text(json.dumps(result,allow_nan=False)+'\n')
    if config is CONFIG:
        check(result)
    else:
        check_revolver(result)
