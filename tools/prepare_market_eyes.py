"""Recover the resident's original 4K orbital detail and remove broad photographic socket shadow."""
import argparse
import base64
import hashlib
import io
import json
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.ndimage import distance_transform_edt, gaussian_filter, map_coordinates
from scipy.sparse import diags
from scipy.sparse.linalg import spsolve

from skinned_glb import read_glb

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / 'assets/higgsfield-20261125/character-walk.glb'
OUTPUT = ROOT / 'src/market-ped-eyes.js'
# Three different UV islands meet inside the frontal orbital band. Coordinates are
# top-down texels in the source GLB; preserve its UV rotation on each island.
ORIGINS = ((748, 552), (568, 2320), (2664, 3492))
EXTENT, SIZE = 256, 512
PIXELS_PER_METRE = 2000
LEFT, TOP = -.086, 1.763

# Metric frontal charts in the spare quadrant of the orbital sheet. X increases
# toward the resident's anatomical left in both eyes, Y points up in bind space.
GAZE = {
    'origins': [[312, 312], [312, 412]], 'patchSize': [192, 80],
    'centerX': .034, 'centerY': 1.716, 'pixelsPerMetre': 4000,
    'maxShift': .0025,
}
# Store the lash traces near the foot of each existing frontal chart, with a
# transparent row on both sides to keep their lookup separate from skin pigment.
BLINK = {'contourRow': 78, 'upperSkinRow': 81, 'upperDepth': 13, 'lowerDepth': 8, 'upperShare': .85}

# Inner edges of the original lashes, traced against each projected donor eye.
# Each column gives (x, upper y, lower y) in its chart's top-down pixel space.
APERTURES = (
    ((25,44,45), (33,40,46), (45,36,48), (59,31,53), (73,28,57),
     (87,25,60), (100,24,60), (113,23,58), (127,24,54), (139,27,51),
     (153,32,47), (164,38,45), (172,42,43)),
    ((25,46,47), (33,42,49), (45,35,49), (59,30,53), (73,24,57),
     (87,21,59), (100,21,59), (113,24,57), (126,28,54), (139,32,49),
     (150,37,46), (161,42,44), (168,44,45)),
)


def smooth(low, high, x):
    t = np.clip((x-low)/(high-low), 0, 1)
    return t*t*(3-2*t)


def accessor(doc, binary, index):
    a = doc['accessors'][index]
    view = doc['bufferViews'][a['bufferView']]
    dtype = {5123:'<u2', 5125:'<u4', 5126:'<f4'}[a['componentType']]
    size = {'SCALAR':1,'VEC2':2,'VEC3':3}[a['type']]
    return np.frombuffer(binary, dtype, a['count']*size, view.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,size)


def pixels(triangle, width, height):
    x0, y0 = np.maximum(0, np.ceil(triangle.min(axis=0))).astype(int)
    x1, y1 = np.minimum((width-1,height-1), np.floor(triangle.max(axis=0))).astype(int)
    if x1 < x0 or y1 < y0:
        return None
    a, b, c = triangle
    edges = np.column_stack((b-a,c-a))
    if abs(np.linalg.det(edges)) < 1e-8:
        return None
    yy, xx = np.mgrid[y0:y1+1,x0:x1+1]
    st = np.stack((xx-a[0],yy-a[1]),axis=-1) @ np.linalg.inv(edges).T
    w = np.dstack((1-st.sum(axis=2),st))
    i,j = np.where((w >= -1e-7).all(axis=2))
    return yy[i,j], xx[i,j], w[i,j]


def landmarks(x,y):
    lateral = abs(x)-.034
    aperture = (lateral/.020)**2 + ((y-1.7158-.018*lateral)/.0060)**2
    brow_y = 1.7250 + .0090*np.exp(-((abs(x)-.046)/.020)**2)
    brow = (1-smooth(.0030,.0075,abs(y-brow_y))) * (1-smooth(.022,.030,abs(lateral)))
    iris = (lateral/.0077)**2 + ((y-1.7169)/.0070)**2
    return aperture,brow,1-smooth(.72,1.36,iris)


def linear(srgb):
    v = srgb/255
    return np.where(v <= .04045,v/12.92,((v+.055)/1.055)**2.4)


def encoded(rgb):
    return np.uint8(np.rint(np.clip(np.where(rgb<=.0031308,12.92*rgb,1.055*np.maximum(rgb,0)**(1/2.4)-.055),0,1)*255))


def frontal_uv(p, uv, faces, xy, width, height):
    # Select the nearest face of the donor for every frontal sample. Interior
    # folds and the back of the head can share these projected coordinates.
    depth = np.full((height, width), -1.)
    tex = np.zeros((height, width, 2))
    for ids in faces:
        patch = pixels(xy[ids], width, height)
        if patch is None: continue
        i,j,weights = patch
        z = weights @ p[ids,2]
        take = z > depth[i,j]
        i,j,weights = i[take], j[take], weights[take]
        depth[i,j], tex[i,j] = z[take], weights @ uv[ids]
    return depth, tex


def socket_gain(p, uv, faces, pigment):
    # Accumulate the donor's low-frequency lighting on a metric frontal projection.
    w, h = 345, 175
    xy = np.column_stack(((p[:,0]-LEFT)*PIXELS_PER_METRE,(TOP-p[:,1])*PIXELS_PER_METRE))
    depth, tex = frontal_uv(p, uv, faces, xy, w, h)
    coords = (tex[:,:,1]*4096-.5,tex[:,:,0]*4096-.5)
    rgb = np.stack([map_coordinates(pigment[:,:,c],coords,order=1) for c in range(3)],axis=-1)
    yy,xx = np.mgrid[:h,:w]
    x,y = LEFT+xx/PIXELS_PER_METRE, TOP-yy/PIXELS_PER_METRE
    aperture,brow,_ = landmarks(x,y)
    skin = (depth>.035)*smooth(1.38,2.4,aperture)*(1-brow)**2
    log_luminance = np.log(np.maximum(linear(rgb) @ [.2126,.7152,.0722],.0008))
    spread = .0065*PIXELS_PER_METRE
    local = gaussian_filter(log_luminance*skin,spread)/np.maximum(gaussian_filter(skin,spread),1e-5)
    # Sample exposed cheek and forehead on both sides. Retain natural pigmentation
    # near the lids and the falloff into each corner; remove only a broad exposure deficit.
    reference = .48*local[round((TOP-1.746)*PIXELS_PER_METRE)] + .52*local[round((TOP-1.691)*PIXELS_PER_METRE)]
    reference = .60*reference + .40*reference[::-1] + np.log(.80)
    return np.clip(.88*(reference-local),0,np.log(3.2))


def tile_patch(origin, p, uv, faces, pigment, gain):
    pos = np.zeros((EXTENT,EXTENT,3)); valid = np.zeros((EXTENT,EXTENT), dtype=bool)
    local = uv*4096-np.array(origin)-.5
    for ids in faces:
        patch = pixels(local[ids], EXTENT, EXTENT)
        if patch is None: continue
        i,j,weights = patch
        pos[i,j] = weights @ p[ids]
        valid[i,j] = True
    if not valid.any(): raise ValueError('Empty orbital chart')
    # Extend across the padding at the donor's UV seams for bilinear and mip filtering.
    dist, nearest = distance_transform_edt(~valid, return_indices=True)
    pos = pos[tuple(nearest)]
    x,y,z = pos.transpose(2,0,1)
    radius = np.hypot((abs(x)-.034)/.0335,(y-1.7173)/.0230)
    coverage = (1-smooth(.79,1.15,radius))*smooth(.038,.058,z)*(1-smooth(3,7,dist))
    aperture,brow,iris = landmarks(x,y)
    # Keep the pigment of the brown irises, lashes and brows. The photographic
    # shadow on the surrounding skin and exposed sclera can change with lighting.
    lash_y = 1.716 + .0054*np.sqrt(np.maximum(0,1-((abs(x)-.034)/.020)**2))
    lash = (1-smooth(.0009,.0027,abs(y-lash_y)))*(1-smooth(.016,.022,abs(abs(x)-.034)))
    shadow = map_coordinates(gain,((TOP-y)*PIXELS_PER_METRE,(x-LEFT)*PIXELS_PER_METRE),order=1,mode='nearest')
    lift = np.exp(shadow*(1-iris)*(1-.92*brow)*(1-.75*lash))
    x0,y0 = origin
    rgb = pigment[y0:y0+EXTENT,x0:x0+EXTENT]
    corrected = linear(rgb)*lift[:,:,None]
    # The source has a warm cast and markedly unequal exposure across the two eyes.
    # Near-neutral pigment inside the aperture identifies each visible crescent of
    # sclera. Preserve the brown iris, dark lash line and pink inner corner.
    neutral = smooth(.52,.79,rgb[:,:,2]/np.maximum(rgb[:,:,0],1))
    sclera = neutral*(1-smooth(.52,1.,aperture))*(1-iris)*(1-lash)
    luminance = corrected @ [.2126,.7152,.0722]
    recovery = np.minimum(1.9,np.sqrt(np.maximum(1,.28/np.maximum(luminance,.008))))
    corrected *= (1+sclera*(recovery-1))[:,:,None]
    rgba = np.dstack((encoded(corrected),np.uint8(np.rint(coverage*255))))
    rgba[rgba[:,:,3]==0] = 0
    return rgba


def gaze_patch(side, p, uv, faces, sheet):
    width, height = GAZE['patchSize']
    center_x = (-1 if side == 0 else 1) * GAZE['centerX']
    scale = GAZE['pixelsPerMetre']
    # Reproject a little beyond the eye opening to recover healthy skin on
    # the brow ridge and lower lid of this same eye, outside its baked shadow.
    border = 32
    xy = np.column_stack(((p[:,0]-center_x)*scale + width/2-.5,
                          (GAZE['centerY']-p[:,1])*scale + height/2-.5+border))
    _, tex = frontal_uv(p, uv, faces, xy, width, height+2*border)
    # All colours in the aperture come from the same corrected tiles sampled
    # in the neutral street material, including across the original UV seams.
    rgb = np.zeros((*tex.shape[:2], 3), dtype=np.uint8)
    valid = np.zeros(tex.shape[:2], dtype=bool)
    for i, origin in enumerate(ORIGINS):
        x, y = (tex*4096-origin).transpose(2,0,1)
        use = (x>=0) & (x<EXTENT) & (y>=0) & (y<EXTENT)
        left, top = i%2*EXTENT, i//2*EXTENT
        tile = sheet[top:top+EXTENT,left:left+EXTENT]
        coords = (y[use]-.5, x[use]-.5)
        valid[use] = map_coordinates(tile[:,:,3], coords, order=1, mode='nearest') == 255
        for channel in range(3):
            rgb[:,:,channel][use] = map_coordinates(tile[:,:,channel], coords, order=1, mode='nearest')

    columns, upper, lower = np.array(APERTURES[side]).T
    donor = rgb
    rgb, valid = donor[border:border+height], valid[border:border+height]
    yy, xx = np.mgrid[:height,:width]
    top_lid = np.interp(xx, columns, upper)
    bottom_lid = np.interp(xx, columns, lower)
    inside = ((xx>columns[0]) & (xx<columns[-1]) & (yy>top_lid) & (yy<bottom_lid))
    if not valid[inside].all():
        raise ValueError('The donor UV charts do not cover the gaze aperture')
    # The iris moves across horizontal scanlines while the lids hold their
    # shape. Relax the displacement between its moving core and the fixed
    # aperture. Looking up one displaced point preserves a single iris edge.
    radius = ((xx-97)/30)**2 + ((yy-40)/7)**2
    core = 2*np.maximum(0, 1-radius)**2
    # Solve the five-point Laplacian on the aperture only. Its perimeter lies
    # strictly inside the image, so no left/right row boundary is connected.
    active = np.flatnonzero(inside)
    laplacian = diags([-1., -1., 4., -1., -1.], [-width, -1, 0, 1, width],
                      shape=(inside.size, inside.size), format='csr')
    strength = core.ravel()[active]
    mask = np.zeros_like(core)
    mask.flat[active] = spsolve(laplacian[active][:,active] + diags(strength), strength)
    # Alpha carries the displacement weight above a nonzero base, so neutral
    # pigment remains readable at the fixed edge after GPU premultiplication.
    # Leave a full mip-6 cell empty toward both neighbouring neutral tiles.
    margin = int(np.ceil(GAZE['maxShift'] * scale)) + 2
    valid_extent = ((xx>=columns[0]-margin) & (xx<=columns[-1]+margin)
                    & (yy>=upper.min()-3) & (yy<=lower.max()+3))
    # The lid needs the donor skin immediately outside both lashes. These
    # samples carry the fixed alpha base, so they never acquire iris travel.
    lid_skin = ((xx >= columns[0]-1) & (xx <= columns[-1]+1)
                & (yy >= np.floor(top_lid) - BLINK['upperDepth'] - 1)
                & (yy <= np.ceil(bottom_lid) + BLINK['lowerDepth'] + 1))
    if not valid[lid_skin].all():
        raise ValueError('The donor UV charts do not cover the moving lid skin')
    valid_extent |= lid_skin
    alpha = np.where(valid_extent, 128 + np.rint(mask*127), 0).astype(np.uint8)
    patch = np.dstack((rgb * valid_extent[:,:,None], alpha))
    # One horizontal bilinear lookup reconstructs both traced margins without
    # interpolating through another UV island. RG encode quarter-pixel Y.
    x = np.arange(columns[0], columns[-1]+1)
    curve = np.column_stack((np.interp(x, columns, upper), np.interp(x, columns, lower)))
    patch[BLINK['contourRow'],x,:2] = np.rint(curve * 4).astype(np.uint8)
    patch[BLINK['contourRow'],x,3] = 255
    # The original lash border carries photographic shadow well beyond the
    # lashes. Unfolding this dark strip would cover the whole moving lid in
    # that shadow. Author its exposed skin from the same eye on both sides.
    skin_row, depth = BLINK['upperSkinRow'], BLINK['upperDepth']
    skin_chart = np.zeros((skin_row+depth+2, width, 4), dtype=np.uint8)
    skin_chart[:height] = patch
    gap, col = np.mgrid[:depth+2,columns[0]:columns[-1]+1]
    v = np.minimum(gap / depth, 1)
    upper_y = border + np.interp(col, columns, upper) - (20 + 6*v)
    lower_y = border + np.interp(col, columns, lower) + (8 + 11*v)
    upper_mix = .40 + .20*v
    skin = np.empty((*col.shape, 3), np.uint8)
    for i, channel in enumerate(donor.transpose(2,0,1)):
        supra = map_coordinates(channel, (upper_y, col), order=1)
        infra = map_coordinates(channel, (lower_y, col), order=1)
        skin[:,:,i] = np.rint(supra*upper_mix + infra*(1-upper_mix))
    skin_chart[skin_row+gap,col,:3] = skin
    skin_chart[skin_row+gap,col,3] = 255
    return skin_chart


def bake(source):
    doc,binary = read_glb(source)
    primitive = doc['meshes'][0]['primitives'][0]
    p = accessor(doc,binary,primitive['attributes']['POSITION'])
    uv = accessor(doc,binary,primitive['attributes']['TEXCOORD_0']).astype(float)
    faces = accessor(doc,binary,primitive['indices']).reshape(-1,3)
    pp = p[faces]
    faces = faces[(pp[:,:,1].max(1)>1.668)&(pp[:,:,1].min(1)<1.772)&(pp[:,:,2].max(1)>.025)]
    pbr = doc['materials'][primitive['material']]['pbrMetallicRoughness']
    tex = doc['textures'][pbr['baseColorTexture']['index']]
    view = doc['bufferViews'][doc['images'][tex['source']]['bufferView']]
    start = view.get('byteOffset',0)
    pigment = np.asarray(Image.open(io.BytesIO(binary[start:start+view['byteLength']])).convert('RGB'))
    if pigment.shape!=(4096,4096,3): raise ValueError('Expected the reviewed 4K resident')
    gain = socket_gain(p,uv,faces,pigment)
    result = Image.new('RGBA',(SIZE,SIZE))
    for i,origin in enumerate(ORIGINS):
        rgba = tile_patch(origin,p,uv,faces,pigment,gain)
        result.paste(Image.fromarray(rgba),(i%2*EXTENT,i//2*EXTENT))
    neutral_sheet = np.asarray(result)
    for side, origin in enumerate(GAZE['origins']):
        result.paste(Image.fromarray(gaze_patch(side, p, uv, faces, neutral_sheet)), tuple(origin))
    output = io.BytesIO(); result.save(output,'PNG',optimize=True)
    return {'sourceSha256':hashlib.sha256(source.read_bytes()).hexdigest(),'size':SIZE,'extent':EXTENT,'sourceSize':4096,
            'origins':ORIGINS,'gaze':GAZE,'blink':BLINK,'normalSlope':.43,'roughnessFloor':.64,'color':'data:image/png;base64,'+base64.b64encode(output.getvalue()).decode('ascii')}


def module_text(maps):
    return '/* Authored by tools/prepare_market_eyes.py from the resident GLB. */\nDC.MarketPedEyes=Object.freeze('+json.dumps(maps,separators=(',',':'))+');\n'


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--check',action='store_true');args=parser.parse_args()
    text=module_text(bake(SOURCE))
    if args.check:
        if text!=OUTPUT.read_text():raise SystemExit('Orbital map differs from the donor recipe')
    else:OUTPUT.write_text(text)
