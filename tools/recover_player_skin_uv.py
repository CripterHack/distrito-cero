"""Recover Aksel's original MakeHuman UVs on the existing 0.20.33 character.

Inputs are the CC0 files identified in assets/ATTRIBUTION-v09.md. Match the
selected, quantized HM08 half to the targeted body. Each quad must exist in the
original OBJ, including its mirror. Recover per-corner UVs from the face to
preserve all OBJ seams. The lower neck extension is authored by Distrito Cero.
"""
import io
import base64
import hashlib
import json
import lzma
import struct
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree

OBJ_SHA = '8e761e6624b8f54536409135d1636da63b32486a90d4897f84e121d144f6fb4c'
TARGET_SHA = '70e228ba7164737dae664454394536fc5935fa48d333c1a97d77e2dc6eacc5f5'
RECORD = np.dtype([('p', '<i2', (3,)), ('n', '<i2', (3,)), ('uv', '<u2', (2,)), ('j', 'u1', (4,)), ('w', 'u1', (4,))])


def checked_file(path, digest):
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError(f'Source hash mismatch: {path}')
    return data


def read_body(source):
    vertices, texcoords, faces, face_uv = [], [], [], []
    body = False
    for line in source.decode().splitlines():
        fields = line.split()
        if not fields:
            continue
        mode = fields[0]
        if mode == 'v':
            vertices.append([float(v) for v in fields[1:4]])
        elif mode == 'vt':
            texcoords.append([float(v) for v in fields[1:3]])
        elif mode == 'g':
            body = fields[1:] == ['body']
        elif mode == 'f' and body:
            corners = [[int(n) - 1 for n in token.split('/')[:2]] for token in fields[1:]]
            if len(corners) != 4:
                raise ValueError('Unexpected body topology')
            faces.append([v for v, _ in corners]); face_uv.append([t for _, t in corners])
    return np.asarray(vertices), np.asarray(texcoords), np.asarray(faces), np.asarray(face_uv)


def recover(root, obj, target):
    body, original_uv, faces, face_uv = read_body(checked_file(obj, OBJ_SHA))
    shifts = np.loadtxt(io.BytesIO(checked_file(target, TARGET_SHA)))
    body[shifts[:, 0].astype(int)] += shifts[:, 1:4]
    # Authored metric transform recovered against the full half-head (0.1 mm quantization).
    body = body * .105 + np.array([0., .808091, -.04935])
    data = lzma.decompress((root/'assets/anatomy-source/head.xz').read_bytes())
    count, quad_count = struct.unpack_from('<II', data)
    half = np.cumsum(np.frombuffer(data, '<i2', count=count*3, offset=8).reshape(-1, 3), dtype=np.int64, axis=0) * .0001
    quads = np.cumsum(np.frombuffer(data, '<i2', offset=8+count*6), dtype=np.int64).reshape(quad_count, 4)
    body_ids = np.unique(faces)
    tree = cKDTree(body[body_ids]); mirror = half * [-1., 1., 1.]
    face_ids = {tuple(sorted(face)): number for number, face in enumerate(faces)}
    uv_quads, reconstructed, max_errors = [], [], []
    for points, indices in ((half, quads), (mirror, quads[:, ::-1])):
        dist, nearest = tree.query(points)
        if dist.max() > .00009 or len(np.unique(nearest)) != len(half):
            raise ValueError('Quantization tolerance or one-to-one vertex correspondence failed')
        max_errors.append(dist.max())
        for quad in body_ids[nearest][indices]:
            number = face_ids[tuple(sorted(quad))]
            corners = dict(zip(faces[number], face_uv[number]))
            uv_quads.append(original_uv[[corners[vertex] for vertex in quad]])
        reconstructed.append(points[indices])
    authored = json.loads((root/'src/hero-asset.js').read_text().split('DC.HeroAsset=', 1)[1].strip().rstrip(';'))
    face = next(x for x in authored['parts'] if x['name'] == 'face')
    native = np.frombuffer(base64.b64decode(face['data'], validate=True), dtype=RECORD).reshape(-1, 3)
    native_pos = native['p'].astype(float) * .0001
    corners = [0, 1, 2, 0, 2, 3]
    source_uv = np.asarray(uv_quads)[:, corners].reshape(-1,3,2)
    generated = np.vstack(reconstructed)[:, corners].reshape(-1,3,3)
    n = len(source_uv)
    # The authored cervical transition modifies low vertices. Every anterior
    # vertex above y=1.62 retains its rest position, verifying triangle order.
    upper_face = (generated[:,:,1] > 1.62) & (generated[:,:,2] > .055)
    delta = np.abs(generated - native_pos[:n]).max(axis=2)
    if delta[upper_face].max() > .000051:
        raise ValueError('Current face topology or face vertex order changed')
    print(f'{n} triangles on {2*quad_count} original OBJ quads; {len(native)-n} neck extension triangles excluded')
    print(f'Vertex fit {max(max_errors)*1000:.4f} mm max; {upper_face.sum()} anterior corners compared against current mesh; max component delta {delta[upper_face].max()*1000:.4f} mm')
    opposite = np.asarray(uv_quads).reshape(2, quad_count, 4, 2)[::-1, :, ::-1]
    return {
        'source_uv': source_uv,
        'opposite_uv': opposite[:, :, corners].reshape(n, 3, 2),
        'native_uv': native['uv'].astype(float) / 65535,
        'position': native_pos[:n],
        'native_normal': native['n'][:n].astype(float) / 32767,
    }
