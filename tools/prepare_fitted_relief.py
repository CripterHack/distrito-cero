"""Transfer original Mercado sleeve and knee creases to the fitted player's rig.

Both meshes are already in the native metric bind pose. Sample radial sections
about the common elbow (x=.2538, y=1.135) and knee (x=.108, y=.495). Each arm
has its own table in the local outward/front frame. Subtract the slowly varying
envelope of the donor limb, so the fitted cut keeps its own shape and size.
"""
import argparse
import base64
import hashlib
import json
from pathlib import Path

import numpy as np
from scipy.ndimage import distance_transform_edt, gaussian_filter

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'src/fitted-cloth-relief.js'
COLS, ROWS = 48, 73
VERTEX = np.dtype([('p','<i2',3),('n','<i2',3),('uv','<u2',2),('j','u1',4),('w','u1',4)])
# X follows each limb in rest space. First and last rows and their slopes are
# zero, giving a smooth transition to the original cuffs and upper seams.
ZONES = {'jacket': (.97, 1.46, .2538, -.125, 1.135, .055),
         'pants': (.305, .670, .108, 0., .495, .066)}


def ray_sections(tri, levels, centre_x, slope, joint_y):
    # Intersect triangles with a horizontal plane, then intersect the resulting
    # segments with rays in that plane. Keep the first outward cloth surface.
    theta=2*np.pi*np.arange(COLS)/COLS
    directions=np.stack([np.cos(theta),np.sin(theta)],axis=1)
    radii=np.full((ROWS,COLS),np.nan)
    def cross(a,b): return a[...,0]*b[...,1]-a[...,1]*b[...,0]
    for i,y in enumerate(levels):
        lower=tri[:,:,1]<y
        cut=tri[lower.any(1)&~lower.all(1)]
        edge=np.roll(cut,-1,axis=1)-cut
        crossed=(cut[:,:,1]<y)!=((cut+edge)[:,:,1]<y)
        t=np.divide(y-cut[:,:,1],edge[:,:,1],out=np.zeros_like(edge[:,:,1]),where=crossed)
        ends=(cut+t[:,:,None]*edge)[crossed].reshape(-1,2,3)[:,:,[0,2]]
        origin=np.array([centre_x+slope*(y-joint_y),0.])
        a=ends[:,0]-origin
        ab=ends[:,1]-ends[:,0]
        denom=cross(directions[:,None],ab)
        valid=abs(denom)>1e-10
        dist=np.divide(cross(a,ab),denom,out=np.zeros_like(denom),where=valid)
        u=np.divide(cross(a,directions[:,None]),denom,out=np.zeros_like(denom),where=valid)
        valid &= (dist>.020)&(dist<.135)&(u>=0)&(u<=1)
        row=np.min(np.where(valid,dist,np.inf),axis=1)
        radii[i,np.isfinite(row)]=row[np.isfinite(row)]
    return radii


def smooth(lo,hi,x):
    u=np.clip((x-lo)/(hi-lo),0,1)
    return u*u*(3-2*u)


def section_map(tri, name):
    lo,hi,cx,slope,joint_y,radius=ZONES[name]
    levels=np.linspace(lo,hi,ROWS)
    raw=ray_sections(tri,levels,cx,slope,joint_y)
    nan=~np.isfinite(raw)
    if nan.mean()>.13: raise ValueError(f'Too few donor intersections in {name}: {nan.mean():.2%}')
    # Only directions towards the fused inner shoulder can be open. Extend the
    # nearest valid radius across these cells for smoothing, and fade their use.
    wrapped=np.tile(raw,(1,3))
    missing=~np.isfinite(wrapped)
    nearest=distance_transform_edt(missing,return_distances=False,return_indices=True)
    filled=wrapped[tuple(nearest)][:,COLS:2*COLS]
    fine=gaussian_filter(filled,(.75,.62),mode=('nearest','wrap'))
    broad=gaussian_filter(filled,(.039*(ROWS-1)/(hi-lo),2.5),mode=('nearest','wrap'))
    # 11 mm limits donor creases at an occluded seam; retain both the valleys
    # and the highlights. Normalize by the typical radius of the target limb.
    height=.011*np.tanh((fine-broad)/.011)
    weight=smooth(lo,lo+.036,levels)*(1-smooth(hi-.037,hi,levels))
    weight=weight[:,None]*np.ones((1,COLS))
    if name=='jacket':
        # A set-in tailored sleeve is held at its cap. Retain the broad
        # underarm creases and ease the fullness towards the shoulder seam.
        weight*=1-.42*smooth(1.28,1.407,levels)[:,None]
        outward=np.cos(np.arange(COLS)*2*np.pi/COLS)
        weight*=1-smooth(1.34,1.405,levels)[:,None]*(1-smooth(-.20,.48,outward))
    field=np.rint(127*np.clip(height*weight/(radius*.23),-1,1)).astype('i1')
    field[:2]=0;field[-2:]=0
    return field


def prepare():
    path=ROOT/'src/player-outfit-data.js'
    text=path.read_text(); data=json.JSONDecoder().raw_decode(text[text.index('={')+1:])[0]
    donor = ROOT / data['source']
    if hashlib.sha256(donor.read_bytes()).hexdigest() != data['sourceSha256']:
        raise ValueError('The retargeted garment was built from a different donor GLB')
    vertices=np.frombuffer(base64.b64decode(data['vertices']),VERTEX)
    pos=vertices['p'].astype(float)/10000
    names=json.JSONDecoder().raw_decode((ROOT/'src/hero-asset.js').read_text().split('DC.HeroAsset=',1)[1])[0]['bones']
    output={}
    for name,(lo,hi,cx,slope,joint_y,_) in ZONES.items():
        source_part='jacket' if name=='jacket' else 'jeans'
        garment=next(p for p in data['parts'] if p['name']==source_part)
        faces=np.frombuffer(base64.b64decode(garment['indices']),'<u2').reshape(-1,3)
        encoded=[]
        for side,tag in ((-1,'L'),(1,'R')):
            joints=([f'upperArm{tag}',f'forearm{tag}',f'clavicle{tag}'] if name=='jacket'
                    else [f'shin{tag}',f'thigh{tag}'])
            weights=(np.isin(vertices['j'],[names.index(j) for j in joints])*vertices['w']).sum(1)/255.
            selected=faces[weights[faces].mean(1)>.18]
            tri=pos[selected].copy();tri[:,:,0]*=side
            field=section_map(tri,name);encoded.append(base64.b64encode(field).decode())
        output[name]=dict(low=lo,high=hi,centreX=cx,centreSlope=slope,jointY=joint_y,sides=encoded)
    header='/* Generated by tools/prepare_fitted_relief.py from src/player-outfit-data.js. */\n'
    return header+'DC.FittedClothRelief='+json.dumps(dict(source=data['source'],sourceSha256=data['sourceSha256'],
        outfitSha256=hashlib.sha256(path.read_bytes()).hexdigest(),rows=ROWS,columns=COLS,parts=output),separators=(',',':'))+';\n'


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true',
                        help='Verify the committed table against the donor without writing to disk')
    args = parser.parse_args()
    calculated = prepare().encode('utf-8')
    if args.check:
        if not OUT.is_file() or calculated != OUT.read_bytes():
            parser.exit(1, 'Fitted cloth relief differs from the current Mercado garment.\n')
        print(f'Verified {len(calculated)} bytes of fitted cloth relief.')
    else:
        OUT.write_bytes(calculated)
