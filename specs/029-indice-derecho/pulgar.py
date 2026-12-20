"""Mide en milímetros el pulgar derecho y su unión con la palma."""
import json
import sys
from pathlib import Path

import numpy as np
from mathutils.bvhtree import BVHTree

source, target = map(Path, sys.argv[sys.argv.index('--')+1:])
data = json.loads(source.read_text())
faces = np.asarray(data['faces'])
rest = np.asarray(data['rest'])
active = np.asarray(data['active'])[faces].any(axis=1)
thumb = np.array([bone.startswith('thumb') for bone in data['dominant']])
pad = np.array([bone=='thumb2R' for bone in data['dominant']])
surface = faces[thumb[faces].sum(axis=1)>=2]
affected = faces[active]
edges = np.concatenate([affected[:,[0,1]],affected[:,[1,2]],affected[:,[2,0]]])
adjacent = [set(f) for f in faces]

def area(p):
    a,b,c = p[affected].transpose(1,0,2)
    return np.linalg.norm(np.cross(b-a,c-a),axis=1)*.5

def lengths(p):
    return np.linalg.norm(p[edges[:,0]]-p[edges[:,1]],axis=1)

def signed_box(points, corners):
    half = (corners.max(axis=0)-corners.min(axis=0))*.5
    d = np.abs(points-(corners.min(axis=0)+half))-half
    return np.minimum(d.max(axis=1),0)+np.linalg.norm(np.maximum(d,0),axis=1)

def collisions(points):
    # Incluye la membrana en la base del pulgar. Descarta las caras vecinas
    # que comparten una arista o un vértice antes de contar cruces.
    tree = BVHTree.FromPolygons(points,data['faces'],all_triangles=True)
    return sum(1 for a,b in tree.overlap(tree)
               if a<b and (active[a] or active[b]) and adjacent[a].isdisjoint(adjacent[b]))

def mesh(points):
    triangles = np.arange(len(points)).reshape(-1,3).tolist()
    return BVHTree.FromPolygons(points,triangles,all_triangles=True)

equipment = {name:mesh(p) for name,p in data['pieces'].items()}
boxes = {name:np.asarray(pts).reshape(-1,36,3)
         for name,pts in data['pieces'].items() if name!='grip'}

def inspect(frame):
    pts = frame['points']
    p = np.asarray(pts)
    posed = BVHTree.FromPolygons(pts,surface.tolist(),all_triangles=True)
    areas = area(p)/rest_area
    result = {
        'press':frame['press'],'index':frame['index'],
        'minimumAreaRatio':round(float(areas.min()),5),
        'maximumAreaRatio':round(float(areas.max()),5),
        'maximumEdgeGrowth':round(float((lengths(p)-rest_lengths).max()),4),
        'selfPairs':collisions(pts),
        'crossingPairs':{name:len(posed.overlap(tree)) for name,tree in equipment.items()}
    }
    inside,minimum = {},{}
    for name,parts in boxes.items():
        d = np.min([signed_box(p[thumb],part) for part in parts],axis=0)
        inside[name] = int((d<0).sum())
        minimum[name] = round(float(d.min()),4)
    result['insideVertices'] = inside
    result['minimumSigned'] = minimum
    result['gripSurfaceGap'] = {
        label:round(min(equipment['grip'].find_nearest(pts[i])[3] for i in np.where(mask)[0]),4)
        for label,mask in [('thumb',thumb),('distal',pad)]}
    result['distalNearestTriangle'] = {
        label:round(min(equipment[label].find_nearest(pts[i])[3] for i in np.where(pad)[0]),4)
        for label in ('box-rifle','guard','ribs')}
    return result

rest_area,rest_lengths = area(rest),lengths(rest)
assert rest_area.min()>0
result = {'units':'mm','handFaces':len(faces),'influencedFaces':len(affected),
          'thumbVertices':int(thumb.sum()),'distalVertices':int(pad.sum()),'thumbFaces':len(surface)}
for mode in ('before','after'):
    frames = [f for f in data['frames'] if f['version']==mode]
    assert [f['press'] for f in frames]==[i/10 for i in range(11)]
    assert all(f['thumb']==frames[0]['thumb'] for f in frames)
    rows = [inspect(f) for f in frames]
    result[mode] = {'pose':frames[0]['thumb'],'samples':rows}
    print('Referencia' if mode=='before' else 'Actual',
          'pares de autocruce por presión', [r['selfPairs'] for r in rows])
for a,b in zip(result['before']['samples'], result['after']['samples']):
    assert a['index']==b['index']
target.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
for row in result['after']['samples']:
    assert row['selfPairs']==0 and not any(row['crossingPairs'].values()), row
    assert not any(row['insideVertices'].values()), row
