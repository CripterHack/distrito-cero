"""Correspondencia de puntos visibles entre fotogramas WebGL. Coordenadas desde arriba a la izquierda."""
import argparse
from hashlib import sha256
import json
from pathlib import Path

import numpy as np
from PIL import Image

SIZE = np.array([1080, 624])
WEIGHTS = np.array([.2126, .7152, .0722])
STRIPS = {'edge': [508, 318, 582, 320], 'skin': [508, 308, 582, 310]}


def unproject(xy, depth, vp):
    ndc = (2*(xy+.5)/SIZE - 1) * [1, -1]
    world = np.column_stack((ndc, 2*depth-1, np.ones(len(xy)))) @ np.linalg.inv(vp).T
    return world[:, :3] / world[:, 3:]


def project(xyz, vp):
    clip = np.column_stack((xyz, np.ones(len(xyz)))) @ vp.T
    if not np.all(clip[:, 3] > 0):
        raise ValueError('Punto fuera del semiespacio visible')
    ndc = clip[:, :3] / clip[:, 3:]
    return (ndc[:, :2]*[1, -1]+1) * SIZE/2, (ndc[:, 2]+1)/2


def eye_z(depth):
    return 150 / (1000 - 999.85*depth)


def samples(pixels, expected, observed, face, focal):
    # Selección del píxel que contiene la proyección, sin interpolar el color.
    coords = np.floor(pixels).astype(int)
    valid = ((coords >= 0) & (coords < observed.shape[::-1])).all(axis=1)
    err = np.full(len(coords), np.inf)
    x, y = coords[valid].T
    z = eye_z(expected)
    err[valid] = np.abs(eye_z(observed[y, x])-z[valid])
    valid[valid] = face[y, x]
    # Dos huellas de píxel en el plano perpendicular a la cámara. Es un
    # límite de correspondencia geométrica, no un criterio estético.
    return coords, valid & (err <= 2*z/focal), err


def sweep(values):
    v = np.array(values)
    i = int(np.argmax(np.abs(np.diff(v))))
    return dict(min=float(v.min()), max=float(v.max()), maxStep=float(abs(v[i+1]-v[i])),
                stepFrames=[i, i+1], maxReturnDelta=float(np.max(abs(v-v[::-1]))))


def matrix(row):
    return np.array(row['vp']).reshape(4, 4).T


def read_depth(out, row, kind='depth'):
    with np.load(out / f"{row['index']:02}-{kind}.npz") as archive:
        rgba = archive['rgba']
    assert sha256(rgba[::-1].tobytes()).hexdigest() == row[kind]
    assert rgba.shape == ((624,1080,4) if kind == 'depth' else (1024,1024,4))
    assert np.all((rgba[:,:,3] == 0) | (rgba[:,:,3] == 255))
    mask = rgba[:,:,3] == 0
    if kind == 'depth':
        assert mask.sum() == row['facePixels'] > 0
    z = rgba[:,:,:3] @ np.array([65536., 256., 1.]) / 16777215.
    return z, mask


def image_pair(out, row):
    images = []
    for key in ('png', 'off'):
        path = out / f"{row['index']:02}-{key}.png"
        assert sha256(path.read_bytes()).hexdigest() == row[key]
        with Image.open(path) as img:
            assert img.size == tuple(SIZE)
            images.append(np.asarray(img.convert('RGB')))
    return images


def reference_points(depth, face, vp, rect):
    x, y, end_x, end_y = rect
    coords = np.mgrid[y:end_y,x:end_x].reshape(2,-1).T[:,::-1]
    u, v = coords.T
    assert face[v,u].all(), 'La franja original debe quedar sobre piel visible'
    return unproject(coords, depth[v,u], vp)


def track(out, frames):
    depth, face = read_depth(out, frames[0])
    points = {k: reference_points(depth, face, matrix(frames[0]), rect)
              for k, rect in STRIPS.items()}
    tracks = {k: [] for k in points}
    observed = {k: [] for k in points}
    for row in frames:
        depth, face = read_depth(out, row)
        for k, anchors in points.items():
            px, expected = project(anchors, matrix(row))
            xy, valid, error = samples(px, expected, depth, face, row['scale'])
            tracks[k].append((xy, valid, error))
            # Los centros medidos y la proyección continua de un ancla pueden
            # no coincidir. Reconstruir también el punto de cada píxel leído.
            u, v = xy[valid].T
            world = np.zeros_like(anchors)
            world[valid] = unproject(xy[valid], depth[v,u], matrix(row))
            observed[k].append(world)
    # Mantener las mismas anclas incluso si la visibilidad cambia entre tomas.
    paired = np.logical_and.reduce([valid for series in tracks.values() for _, valid, _ in series])
    if not paired.any():
        raise ValueError('No quedan puntos comunes')
    surfaces = {k: np.concatenate([a[paired] for a in series]) for k, series in observed.items()}
    return surfaces, tracks, paired


def verify_motion(meta):
    frames = meta['frames']
    assert len(frames) == 33
    assert meta['environment']['quality'] == 'high' and meta['environment']['seed'] == 1337
    ref = frames[0]
    assert ref['look']['build'] == 1 and ref['look']['outfit'] == 0
    assert ref['geometry']['resident'] == ['marketPed0']
    assert {'hero_face','playerOutfit_shirt','playerOutfit_jacket'} <= set(ref['geometry']['player'])
    assert ref['shot']['fov'] == .54 and ref['visits'] == {'player': 1, 'resident': 1}
    assert np.isclose(ref['scale'], 312 / np.tan(.54/2))
    for i, row in enumerate(frames):
        assert row['index'] == i and row['frame'] == i+1 and row['shadowUpdates'] == int(i%3 == 0)
        for key in ('time','player','resident','look','geometry','pose','visits','origin','scale','shaderPrograms'):
            assert row[key] == ref[key], (i, key)
        for key in ('sun','day','lamps','shadowVP'):
            assert row['light'][key] == ref['light'][key], (i, key)
        for key in ('target','fov'):
            assert row['shot'][key] == ref['shot'][key], (i, key)
        angle = .61 * min(i,32-i)/16
        assert angle == row['angle']
        target = np.array(row['shot']['target'])
        eye = target + [.93*np.sin(angle), .025, .93*np.cos(angle)]
        np.testing.assert_allclose(eye, row['shot']['eye'], atol=1e-9, rtol=0)
        local = np.array([row['origin'][0],0,row['origin'][1]])
        np.testing.assert_array_equal((eye-local).astype('f4'), row['light']['eye'])
        # Comprobar que la matriz usada por WebGL encuadra el objetivo anunciado.
        centre, _ = project((target-local)[None,:], matrix(row))
        np.testing.assert_allclose(centre[0], SIZE/2, rtol=0, atol=.05)
        assert row['vp'] == frames[-1-i]['vp']
    assert len({tuple(r['vp']) for r in frames}) == 17


def strip_measurement(on, off, track_row, accepted):
    xy, valid, dz = track_row
    coords = xy[accepted]
    x, y = coords.T
    a, b = on[y,x], off[y,x]
    effect = (b.astype(float)-a) @ WEIGHTS
    changed = np.any(a!=b, axis=1)
    stats = dict(valid=int(valid.sum()), unique=int(len(np.unique(coords, axis=0))),
                 changedPixels=int(len(np.unique(coords[changed], axis=0))),
                 bounds=[int(x.min()),int(y.min()),int(x.max()+1),int(y.max()+1)],
                 maxDepthErrorMm=float(dz[accepted].max()*1000),
                 on=float((a @ WEIGHTS).mean()), off=float((b @ WEIGHTS).mean()),
                 changedAnchors=int(changed.sum()), lift=float(effect.mean()))
    return stats, effect


def shadow_control(out, frames, surfaces):
    # vShadow = uLightVP * vec4(vWorld,1). La textura usa NEAREST y un filtro
    # de 3×3. Se cuenta además una ventana fija de la calle alrededor del cuello.
    light = np.array(frames[0]['light']['shadowVP']).reshape(4,4).T
    points = np.concatenate(list(surfaces.values()))
    clip = np.column_stack((points, np.ones(len(points)))) @ light.T
    uv = (clip[:,:2]/clip[:,3:] + 1)/2
    xy = np.floor(uv*1024).astype(int)
    xy[:,1] = 1023-xy[:,1]
    offsets = np.mgrid[-1:2,-1:2].reshape(2,-1).T
    taps = np.unique((xy[:,None,:]+offsets).reshape(-1,2),axis=0)
    cx, cy = np.floor(xy.mean(axis=0)).astype(int)
    assert 24 <= cx < 1000 and 24 <= cy < 1000
    roi = np.s_[cy-24:cy+24,cx-24:cx+24]
    changes = []
    for index, row in enumerate(frames):
        if not row['shadowUpdates']:
            assert row['shadow'] == frames[index-1]['shadow']
            continue
        depth, _ = read_depth(out, row, 'shadow')
        if index == 0:
            ref = depth
            assert np.ptp(ref[roi]) > 0 and np.any((ref[roi]>0) & (ref[roi]<1))
        diff = depth != ref
        changes.append(dict(index=index, whole=int(diff.sum()), street=int(diff[roi].sum()),
                            neck=int(diff[taps[:,1],taps[:,0]].sum())))
    return dict(window=[int(cx-24),int(cy-24),int(cx+24),int(cy+24)], taps=taps.tolist(),
                samples=int(ref.size), distinctMaps=len({r['shadow'] for r in frames}),
                updatesVsFirst=changes)


def pair_deltas(out, frames):
    pairs = []
    for i in range(len(frames)//2):
        left, right = frames[i], frames[-1-i]
        pair = dict(frames=[i, right['index']], shadowEqual=left['shadow']==right['shadow'],
                    depthAndMaskEqual=left['depth']==right['depth'])
        if left['png'] == right['png'] and left['off'] == right['off']:
            pair.update(onChanges=0, offChanges=0)
        else:
            a, b = image_pair(out, left)
            c, d = image_pair(out, right)
            pair.update(onChanges=int(np.any(a!=c, axis=2).sum()), offChanges=int(np.any(b!=d, axis=2).sum()))
        pairs.append(pair)
    return pairs


def measure(out):
    meta = json.loads((out / 'frames.json').read_text())
    verify_motion(meta)
    frames = meta['frames']
    surfaces, tracks, paired = track(out, frames)
    result = dict(strips=STRIPS, shadow=shadow_control(out, frames, surfaces), pairs=pair_deltas(out, frames),
                  anchorsPerStrip=dict(original=len(paired), shared=int(paired.sum())))
    lift = []
    for i, row in enumerate(frames):
        on, off = image_pair(out, row)
        row['imageChanges'] = int(np.any(on!=off, axis=2).sum())
        assert row['imageChanges'] > 0
        for key in STRIPS:
            row[key], effect = strip_measurement(on, off, tracks[key][i], paired)
            if key == 'edge':
                lift.append(effect)
        row['contrast'] = row['skin']['on']-row['edge']['on']
        row['contrastOff'] = row['skin']['off']-row['edge']['off']
    result['paired'] = {key: sum(frames[i][key] == frames[-1-i][key] for i in range(16))
                        for key in ('png','off','depth','shadow')}
    result['contrast'] = sweep([r['contrast'] for r in frames])
    result['contrastOff'] = sweep([r['contrastOff'] for r in frames])
    result['edgeLift'] = sweep([r['edge']['lift'] for r in frames])
    result['skinLift'] = sweep([r['skin']['lift'] for r in frames])
    # Una media estable puede esconder un cambio local en la costura.
    steps = np.abs(np.diff(np.array(lift), axis=0))
    i, j = np.unravel_index(steps.argmax(), steps.shape)
    result['local'] = dict(maxStep=float(steps[i,j]), p95Step=float(np.percentile(steps,95)),
                           stepFrames=[int(i),int(i+1)],
                           xy=[tracks['edge'][k][0][paired][j].tolist() for k in (i,i+1)])
    meta['summary'] = result
    return meta


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Ejecutar con aserciones activas')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('out', type=Path)
    folder = parser.parse_args().out
    report = measure(folder)
    (folder / 'mediciones.json').write_text(json.dumps(report, allow_nan=False)+'\n')
    print(json.dumps(report['summary'], indent=2))
