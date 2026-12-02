"""Recover native player face detail from the licensed original HM08/Aksel maps.

Use the v0.20.33 atlas as the immutable pigment outside the authored region.
The offline recipe samples the OBJ's original per-corner UVs into the existing
native atlas, leaving the mesh, charts, neck, roughness and runtime size fixed.
"""
import argparse
from io import BytesIO
import json
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.ndimage import distance_transform_edt, gaussian_filter, map_coordinates

from prepare_native_face_atlas import embed_maps, packed_json, sha, webp
from recover_player_skin_uv import checked_file, recover

ROOT = Path(__file__).resolve().parents[1]
REFERENCE = '3c2897596b1ac21d1190c035f6b0418585a35e57c7928c4b22ac46f37b3d133a'
SOURCE = {
    'albedo': ('Aksel_Skin_diffuse.png', '268ee6d1ea9665f8050d040c7b47971884428628021418ae52f68912859f5e60'),
    'normal': ('Aksel_Skin_NRM.png', '2bf3632a4bfb1631d9ae15568c7de5c7254c780e5168f1546827f32d50f5212d'),
}


def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0., 1.)
    return t * t * (3 - 2 * t)


def image(raw):
    with Image.open(BytesIO(raw)) as im:
        return np.asarray(im.convert('RGB'))


def healthy_chin(source):
    # The source has dark marks below the lip. Interpolate the neighbouring
    # low-frequency pigment and borrow local skin detail farther down the chin.
    out = source.copy()
    patch = source[950:1170, 1845:1998].astype(np.float32)
    y, x = np.indices(patch.shape[:2]); x += 1845; y += 950
    radius = np.hypot((x - 1915) / 25, (y - 1059) / 53)
    outside = (radius > 1.04).astype(np.float32)
    base = gaussian_filter(patch * outside[..., None], (17, 17, 0))
    base /= np.maximum(gaussian_filter(outside, 17)[..., None], 1e-6)
    details = patch - gaussian_filter(patch, (2.6, 2.6, 0))
    healthy = base + np.roll(details, -39, axis=1)
    blend = (1 - smooth(.80, 1.16, radius))[..., None]
    out[950:1170, 1845:1998] = np.rint(np.clip(patch + (healthy - patch) * blend, 0, 255))
    return out


def raster(chart, size, offset):
    # chart is bottom-left, rows in the destination image run downwards.
    pixels = chart * [size, -size] + [-offset[0], size - offset[1]]
    faces = np.full((size, size), -1, np.int32)
    weights = np.zeros((size, size, 3), np.float32)
    for i, triangle in enumerate(pixels):
        a, b, c = triangle
        dx, dy = b - a; ex, ey = c - a
        det = dx * ey - dy * ex
        if abs(det) < 1e-10:
            raise ValueError('Collapsed native UV triangle')
        lo = np.maximum(np.ceil(triangle.min(0)).astype(int), 0)
        hi = np.minimum(np.floor(triangle.max(0)).astype(int), size - 1)
        if np.any(hi < lo):
            continue
        y, x = np.mgrid[lo[1]:hi[1] + 1, lo[0]:hi[0] + 1]
        u = ((x-a[0])*ey - (y-a[1])*ex) / det
        v = ((y-a[1])*dx - (x-a[0])*dy) / det
        inside = (u >= 0) & (v >= 0) & (u + v <= 1)
        iy, ix = y[inside], x[inside]
        faces[iy, ix] = i
        weights[iy, ix] = np.column_stack((1-u[inside]-v[inside], u[inside], v[inside]))
    return faces, weights


def unit(vectors):
    return vectors / np.maximum(np.linalg.norm(vectors, axis=1, keepdims=True), 1e-12)


def dot(a, b):
    return np.sum(a * b, axis=1, keepdims=True)


def derivatives(chart, positions):
    t, s = chart[:, 1] - chart[:, 0], chart[:, 2] - chart[:, 0]
    a, b = positions[:, 1] - positions[:, 0], positions[:, 2] - positions[:, 0]
    det = t[:, 0]*s[:, 1] - t[:, 1]*s[:, 0]
    safe = np.where(np.abs(det) > 1e-12, det, 1.)[:, None]
    return (a*s[:, 1:2] - b*t[:, 1:2]) / safe, (b*t[:, 0:1] - a*s[:, 0:1]) / safe


def tangent_frame(frame, indices, normal):
    tangent, along_v = (v[indices] for v in frame)
    tangent = unit(tangent - normal * dot(tangent, normal))
    bitangent = np.cross(normal, tangent)
    return tangent, bitangent * np.sign(dot(bitangent, along_v))


def pixel_values(source, chart, frame, kind, indices, weights, normal, dst_frame):
    uv = (chart[indices] * weights).sum(1)
    yx = ((1 - uv[:, 1]) * source.shape[0] - .5, uv[:, 0] * source.shape[1] - .5)
    rgb = np.stack([map_coordinates(channel, yx, order=1, mode='nearest', prefilter=False)
                    for channel in source.transpose(2, 0, 1)], 1)
    if kind == 'albedo':
        return rgb, uv
    local = rgb / 127.5 - 1
    t, b = tangent_frame(frame, indices, normal)
    obj = unit(.45 * (t * local[:, 0:1] + b * local[:, 1:2]) + normal * local[:, 2:3])
    native = np.concatenate((dot(obj, dst_frame[0]), dot(obj, dst_frame[1]), dot(obj, normal)), axis=1)
    return (native + 1) * 127.5, uv


def bake(kind, old, original, mapped):
    source = healthy_chin(original).astype(np.float32)
    size = len(old); coords = mapped['native_uv']; pos = mapped['position']; count = len(pos)
    charts = (mapped['source_uv'], mapped['opposite_uv'])
    frames = [derivatives(chart, pos) for chart in (*charts, coords[:count])]
    delta = np.zeros(old.shape, np.float64)
    hits = np.zeros(old.shape[:2], np.uint8)
    for offset in ((.25, .25), (.75, .25), (.25, .75), (.75, .75)):
        faces, bary = raster(coords, size, offset)
        hits += faces >= 0
        valid = (faces >= 0) & (faces < count)
        indices = faces[valid]; w = bary[valid, :, None]
        x, y, z = (pos[indices] * w).sum(1).T
        normal = unit((mapped['native_normal'][indices] * w).sum(1))
        dst = tangent_frame(frames[-1], indices, normal)
        (same, uv), (opposite, _) = [pixel_values(source, chart, frame, kind, indices, w, normal, dst)
                                    for chart, frame in zip(charts, frames)]
        # Source bruising lies under the positive-X eye. Restore from the same
        # person's opposite side. A small cut above the lip uses its exact UV.
        orbit = smooth(.001, .015, x) * smooth(1.575, 1.604, y) * (1 - smooth(1.697, 1.720, y))
        cut = np.hypot((uv[:, 0]*2048 - 1831.5) / 10, ((1-uv[:, 1])*2048 - 1067) / 5.5)
        repair = np.maximum(orbit, 1 - smooth(.70, 1.25, cut))[:, None]
        corrected = same + (opposite - same) * repair
        blend = smooth(1.536, 1.56, y) * smooth(.005, .055, z) * (1 - smooth(.073, .104, np.abs(x)))
        if kind == 'albedo':
            # Keep the underlying eyebrow and the separate inner mucosa chart.
            brow = np.exp(-((np.abs(x)-.032)/.028)**6 - ((y-1.686)/.009)**4)
            blend *= (1 - brow) * smooth(.35, .55, uv[:, 0])
        delta[valid] += (corrected - old[valid]) * blend[:, None]
    covered = hits > 0
    delta[covered] /= hits[covered, None]
    distance, nearest = distance_transform_edt(~covered, return_indices=True)
    # Dilate the correction into chart gutters. A zero correction on a nearby
    # neck triangle stays zero. Preserve the remainder of the original atlas.
    result = old.astype(float) + delta[tuple(nearest)] * (1 - smooth(2, 8, distance))[..., None]
    return np.rint(np.clip(result, 0, 255)).astype('uint8')


def generate(reference, inputs, output):
    output.mkdir(parents=True, exist_ok=False)
    base = reference / 'assets/native-face-atlas'
    manifest = json.loads((base/'source.json').read_bytes())
    material = checked_file(reference/'src/human-materials.js', REFERENCE)
    mapped = recover(reference, inputs/'base.obj', inputs/'adult.target')
    payload = {name: checked_file(base / entry['file'], entry['sha256']) for name, entry in manifest['maps'].items()}
    target = output / 'assets/native-face-atlas'; target.mkdir(parents=True)
    for name, (file, digest) in SOURCE.items():
        pixels = image(checked_file(inputs/file, digest))
        if pixels.shape != (2048, 2048, 3):
            raise ValueError('Unexpected Aksel map dimensions')
        payload[name] = webp(bake(name, image(payload[name]), pixels, mapped))
        manifest['maps'][name]['sha256'] = sha(payload[name])
        (target / (name+'.webp')).write_bytes(payload[name])
    embedded = embed_maps(material, payload)
    manifest['runtimeSha256']['src/human-materials.js'] = sha(embedded)
    manifest['facialReprojection'] = {'referenceGit': '1cedf25503ad96f6540e0a2e5e3edf7783ecd4c7',
        'license': 'CC0', 'source': 'Aksel Skin by Mindfront / MakeHuman HM08',
        'maps': {file:digest for file,digest in SOURCE.values()}, 'sourceTriangles': len(mapped['source_uv']),
        'sampling': '2x2 native texel, original OBJ corner UV, OpenGL tangent-space normals'}
    (target/'source.json').write_bytes(packed_json(manifest))
    (output/'src').mkdir(); (output/'src/human-materials.js').write_bytes(embedded)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--reference', type=Path, required=True)
    parser.add_argument('--inputs', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args(); generate(args.reference, args.inputs, args.output)
