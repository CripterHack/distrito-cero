"""Retarget the reviewed Mercado cloth to the customizable player's rest skeleton.

python3 tools/prepare_player_outfit.py [output.js]
Requires Python with NumPy and Pillow and the project's native Node runtime.
"""

import base64
from collections import defaultdict
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import struct
import subprocess
import sys

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
NAMES = ("jacket", "shirt", "jeans", "shoes")
# The hand swatch in the packed pedestrian atlas occupies the final rows.
# The player's material samples the standalone maps, so restore original glTF V.
MAIN_HEIGHT, ATLAS_SPAN = 476, 503
SOURCE_FORMAT = np.dtype([("p", "<3f4"), ("n", "<3i2"), ("uv", "<2f4"), ("j", "4u1"), ("w", "4u1")])
OUTPUT_FORMAT = struct.Struct("<3h3h2H4B4B")
DECODER = """
(function(D){
 const data=D.PlayerOutfitData;
 function bytes(encoded){
  const s=atob(encoded),a=Uint8Array.from(s,c=>c.charCodeAt(0));return new DataView(a.buffer);
 }
 data.decode=function(part){
  const p=bytes(data.vertices),idx=bytes(part.indices),out=new Float32Array(part.triangles*3*16);
  if(p.byteLength%24||idx.byteLength!==part.triangles*6)throw new Error('Invalid player clothing buffers');
  for(let i=0;i<part.triangles*3;i++){
   const at=24*idx.getUint16(i*2,true),k=i*16;
   for(let j=0;j<3;j++){
    out[k+j]=p.getInt16(at+j*2,true)/10000;
    out[k+3+j]=p.getInt16(at+6+j*2,true)/32767;
   }
   out[k+6]=p.getUint16(at+12,true)/65535;out[k+7]=p.getUint16(at+14,true)/65535;
   for(let j=0;j<4;j++){
    out[k+8+j]=p.getUint8(at+16+j);out[k+12+j]=p.getUint8(at+20+j)/255;
   }
  }
  return out;
 };
 Object.freeze(data);
})(DC);
"""


def unit(v):
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-10)


def native_bones():
    script = """const fs=require('fs'),vm=require('vm');
for(const n of ['core','character-motion','skin-rig'])vm.runInThisContext(fs.readFileSync('src/'+n+'.js','utf8'));
process.stdout.write(JSON.stringify(DC.SkinRig.bones));"""
    return json.loads(subprocess.check_output(["node", "-e", script], cwd=ROOT))


def read_source():
    data = (ROOT / "src/market-ped-data.js").read_text().split("DC.MarketPedData=", 1)[1]
    data = json.loads(data.rstrip().removesuffix(";"))
    raw = (ROOT / data["source"]).read_bytes()
    assert sha256(raw).hexdigest() == data["sourceSha256"]
    size = struct.unpack_from("<I", raw, 12)[0]
    doc = json.loads(raw[20 : 20 + size])
    buf = memoryview(raw)[28 + size :]
    tex = doc["materials"][0]["pbrMetallicRoughness"]["baseColorTexture"]["index"]
    image = doc["images"][doc["textures"][tex]["source"]]
    view = doc["bufferViews"][image["bufferView"]]
    start = view.get("byteOffset", 0)
    color = np.asarray(Image.open(BytesIO(buf[start : start + view["byteLength"]])).convert("RGB"))
    vertices = np.frombuffer(base64.b64decode(data["vertices"]), SOURCE_FORMAT)
    triangles = np.frombuffer(base64.b64decode(data["levels"][0]["indices"]), "<u2").reshape(-1, 3)
    joints = doc["skins"][0]["joints"]
    parents = {c: i for i, n in enumerate(doc["nodes"]) for c in n.get("children", [])}

    def position(i):
        local = np.array(doc["nodes"][i]["translation"])
        return local + position(parents[i]) if parents.get(i) in joints else local

    names = [doc["nodes"][i]["name"] for i in joints]
    return data, vertices, triangles, color, names, np.array([position(i) for i in joints])


def frame(axis):
    along = unit(axis)
    front = np.array([0.0, 0.0, 1.0])
    forward = unit(front - np.dot(along, front) * along)
    return np.column_stack([along, forward, np.cross(along, forward)])


def fit_rest(vertices, old_names, old_pivots, bones):
    """Map segment axes and lengths, then blend vertex positions and surface normals."""
    ids = {b[0]: i for i, b in enumerate(bones)}
    mirror = lambda name: name[:-1] + ("L" if name[-1] == "R" else "R") if name[-1] in "LR" else name
    native = np.array([b[2] for b in bones])
    remap = np.array([ids[mirror(k)] for k in old_names])
    dest = native[remap]
    p = vertices["p"].astype(float)
    weights = vertices["w"].astype(float) / 255
    input_n = unit(vertices["n"].astype(float))
    posed = np.zeros_like(p)
    normals = np.zeros_like(p)
    children = {"spine": "chest", "pelvis": "spine", "chest": "neck", "neck": "head"}
    for side in "LR":
        for a, b in [
            ("clavicle", "upperArm"),
            ("upperArm", "forearm"),
            ("forearm", "hand"),
            ("thigh", "shin"),
            ("shin", "foot"),
        ]:
            children[a + side] = b + side
    for j, name in enumerate(old_names):
        w = np.sum(weights * (vertices["j"] == j), axis=1)
        mask = w > 0
        if not mask.any():
            continue
        matrix = np.eye(3)
        if name in children:
            child = old_names.index(children[name])
            a, b = old_pivots[child] - old_pivots[j], dest[child] - dest[j]
            if name.startswith(("clavicle", "upperArm", "forearm", "thigh", "shin")):
                matrix = frame(b) @ np.diag([np.linalg.norm(b) / np.linalg.norm(a), 1, 1]) @ frame(a).T
            else:
                matrix[1, 1] = b[1] / a[1]
        offset = dest[j].copy()
        if name.startswith("foot"):
            angle = -0.304 if name.endswith("L") else 0.397
            c, s = np.cos(angle), np.sin(angle)
            matrix = np.array([[c, 0, s], [0, (dest[j, 1] - 0.015) / old_pivots[j, 1], 0], [-s, 0, c]])
        posed[mask] += ((p[mask] - old_pivots[j]) @ matrix.T + offset) * w[mask, None]
        normals[mask] += (input_n[mask] @ np.linalg.inv(matrix)) * w[mask, None]
    # Extend the cuff past the 0.909 m top ring of the canonical hand.
    near_cuff = np.clip((np.abs(p[:, 0]) - 0.625) / (0.683 - 0.625), 0, 1)
    posed[:, 1] -= 0.027 * near_cuff
    uv = vertices["uv"].astype(float)
    uv[:, 1] = (1 - uv[:, 1]) * ATLAS_SPAN / (MAIN_HEIGHT - 1)
    all_w = np.zeros((len(p), len(bones)))
    for k in range(4):
        all_w[np.arange(len(p)), remap[vertices["j"][:, k]]] += weights[:, k]
    return np.column_stack([p, posed, unit(normals), np.clip(uv, 0, 1), all_w])


def seated_hip_weights(rows, bones):
    """Widen the rear denim's pelvis-to-thigh transition for hip flexion."""
    result = rows.copy()
    x,y,z = rows[:,3:6].T
    ids = {name: i for i,(name,*_) in enumerate(bones)}
    pelvis, thighs = 11+ids["pelvis"], [11+ids["thighL"],11+ids["thighR"]]
    leg = rows[:,thighs].sum(axis=1)
    core = leg+rows[:,pelvis]
    def smooth(a, b, v):
        t = np.clip((v - a) / (b - a), 0, 1)
        return t * t * (3 - 2 * t)

    blend = 0.70 * smooth(-0.025, -0.070, z) * smooth(0.66, 0.76, y) * (1 - smooth(0.95, 1.02, y))
    blend *= (core > 0.96) & (leg > 0)
    amount = (1 - blend) * leg + blend * core * (1 - smooth(0.56, 1.16, y))
    result[:, pelvis] += leg - amount
    result[:, thighs] *= np.divide(amount, leg, out=np.ones_like(leg), where=leg > 0)[:, None]
    return result


def samples(texture, uv):
    h, w = texture.shape[:2]
    return texture[
        (uv[:, 1] * (h - 1)).clip(0, h - 1).astype(int), (uv[:, 0] * (w - 1)).clip(0, w - 1).astype(int)
    ].astype(float)


def garment_labels(tris, rows, texture):
    p = rows[tris, :3].mean(1)
    uv = rows[tris, 9:11]
    probes = np.concatenate([uv, uv.mean(1)[:, None, :], (uv + np.roll(uv, 1, axis=1)) * 0.5], axis=1)
    rgb = np.median(samples(texture, probes.reshape(-1, 2)).reshape(len(tris), -1, 3), axis=1)
    y = p[:, 1]
    denim = (rgb[:, 2] - rgb[:, 0]) > 7
    jeans = (y > 0.126) & (y < 0.925) | denim & (y > 0.065) & (y < 1.084)
    shoes = (y < 0.126) & ~jeans

    return np.select([shoes, jeans], [3, 2], default=0)


# Centreline of the two zip tapes traced through the original 4K front view.
# Split the underlying triangles at both edges: assigning a whole large torso
# triangle a single colour introduces angular spikes across the open jacket.
ZIP_Y = [1.00, 1.06, 1.10, 1.15, 1.20, 1.25, 1.30, 1.35, 1.40, 1.45, 1.48, 1.52, 1.58]
ZIP_LEFT = [
    -0.115,
    -0.106,
    -0.103,
    -0.0965,
    -0.0888,
    -0.0845,
    -0.0836,
    -0.0810,
    -0.0707,
    -0.063,
    -0.0578,
    -0.052,
    -0.046,
]
ZIP_RIGHT = [0.084, 0.0759, 0.073, 0.069, 0.0655, 0.062, 0.0595, 0.0586, 0.0517, 0.045, 0.0388, 0.0362, 0.032]


def shirt_edge(v):
    x, y, z = v[:3]
    hem = 1.051 + 0.011 * min(1, abs(x + 0.006) / 0.105) ** 1.5
    return min(
        x - np.interp(y, ZIP_Y, ZIP_LEFT) + 0.0015,
        np.interp(y, ZIP_Y, ZIP_RIGHT) - x + 0.0015,
        z - 0.033,
        y - hem,
    )


def neck_level(p):
    x, y, z = p[:3]
    back = np.clip((0.045 - z) / 0.105, 0, 1)
    side = np.clip((abs(x) - 0.053) / 0.080, 0, 1)
    return 1.483 + 0.060 * back + 0.081 * side - y


def clip(poly, distance):
    if not poly:
        return [], []
    out, cut = [], []
    a = poly[-1]
    av = distance(a)
    for b in poly:
        bv = distance(b)
        if (av >= 0) != (bv >= 0):
            v = a + (av / (av - bv)) * (b - a)
            out.append(v)
            cut.append(v)
        if bv >= 0:
            out.append(b)
        a, av = b, bv
    return out, cut


def pack(row):
    p, n, uv, w = row[3:6], unit(row[6:9]), row[9:11], row[11:]
    j = np.argsort(-w, kind="stable")[:4]
    weights = w[j] / w[j].sum() * 255
    integer = np.floor(weights).astype(int)
    integer[np.argsort(-(weights - integer))[: 255 - integer.sum()]] += 1
    return OUTPUT_FORMAT.pack(
        *np.rint(p * 10000).astype(int),
        *np.rint(n * 32767).astype(int),
        *np.rint(np.clip(uv, 0, 1) * 65535).astype(int),
        *j,
        *integer
    )


def trim_inner(row, section):
    inner = row.copy()
    p = row[3:6]
    sign = 1 if section == "right" else -1
    direction = unit(np.array([p[0] - sign * 0.2637, p[2]]))
    inner[3:6] = [sign * 0.2637 + direction[0] * 0.011, 0.883, -0.001 + direction[1] * 0.017]
    inner[6:9] = unit(np.array([direction[0] * 0.25, -1.0, direction[1] * 0.25]))
    inner[11:] = 0
    inner[11 + (7 if sign < 0 else 13)] = 1.0
    return inner, np.arctan2(direction[1], direction[0]) / (2 * np.pi)


def trim_strip(add, a, b, section, swatch):
    """Sew the donor sleeve to the native wrist with a lined fabric strip."""
    a, b = a.copy(), b.copy()
    ia, ta = trim_inner(a, section)
    ib, tb = trim_inner(b, section)
    step = (tb - ta + 0.5) % 1 - 0.5
    step = np.copysign(max(abs(step), 0.008), step)
    start = (ta + 0.5) % 1
    end = start + step
    a[6:9] = unit(a[6:9] * 0.2 + ia[6:9] * 0.8)
    b[6:9] = unit(b[6:9] * 0.2 + ib[6:9] * 0.8)
    for r, u, v in [(a, start, 0), (b, end, 0), (ia, start, 1), (ib, end, 1)]:
        r[9:11] = swatch + [0.022 * (u - 0.5), 0.007 * (v - 0.5)]
    ma, mb = (a + ia) / 2, (b + ib) / 2
    add("jacket", b, a, ma)
    add("jacket", b, ma, mb)
    add("jacket", mb, ma, ia)
    add("jacket", mb, ia, ib)


def neck_insert(add, segments, swatch, lining_swatch):
    """Sew one UV chart around the collar, preserving every donor boundary edge."""

    def key(r):
        return tuple(np.rint(r[3:6] * 1e6).astype(int))

    successor = {key(a): (a, b) for a, b in segments}
    start = min(successor)
    at = start
    vertices = []
    while at in successor:
        a, b = successor.pop(at)
        vertices.append(a.copy())
        at = key(b)
    if at != start or successor or len(vertices) != len(segments):
        raise ValueError("Open or non-manifold source neckline")

    # In top view the two raised lips of the jacket turn back on themselves.
    # Fill each overhang at its own boundary before connecting the visible rim.
    projected = np.asarray(vertices)[:, [3, 5]] - [0, -0.016]

    def cross(a, b):
        return a[0] * b[1] - a[1] * b[0]

    faces = []
    contour = list(range(len(vertices)))
    while True:
        folds = [
            i
            for i, a in enumerate(contour)
            if cross(projected[a], projected[contour[(i + 1) % len(contour)]]) <= 0
        ]
        if not folds:
            break
        clipped = False
        for i in folds:
            for j in (i, (i + 1) % len(contour)):
                a, b, c = contour[j - 1], contour[j], contour[(j + 1) % len(contour)]
                u, v, w = projected[[a, b, c]]
                if cross(v - u, w - v) <= 0:
                    continue
                if any(
                    min(cross(v - u, p - u), cross(w - v, p - v), cross(u - w, p - w)) >= 0
                    for k in contour
                    if k not in (a, b, c)
                    for p in [projected[k]]
                ):
                    continue
                faces.append((c, b, a))
                contour.pop(j)
                clipped = True
                break
            if clipped:
                break
        if not clipped:
            raise ValueError("Could not line the overhanging donor collar")

    # March the two loops in angular order. A uniform inner ring avoids pulling
    # tiny outer slivers or the broad centre-front panel all the way to the skin.
    tau = 2 * np.pi
    angles = np.unwrap(np.arctan2(projected[contour, 1], projected[contour, 0]))
    theta = angles[0] + np.arange(96) * tau / 96
    edge = np.array([vertices[i] for i in contour + [contour[0]]])
    stops = np.r_[angles, angles[0] + tau]
    donor = np.stack([np.interp(theta, stops, col) for col in edge.T], axis=1)
    inner = donor.copy()
    inner[:, 3] = 0.043 * np.cos(theta)
    inner[:, 4] = 1.479 - 0.010 * np.sin(theta)
    inner[:, 5] = -0.017 + 0.037 * np.sin(theta)
    inner[:, 11:] = 0
    inner[:, 13:15] = [0.65, 0.35]
    previous = contour
    previous_angles = angles
    # Size the binding against the native neck at y=1.465..1.489 m. Its
    # previous location followed the buried 43 mm closure and disappeared
    # under the skin, leaving the entire exposed insert visually unbroken.
    center = np.array([0.0, -0.016])
    direction = np.column_stack([np.cos(theta), np.sin(theta)])
    donor_radius = np.linalg.norm(donor[:, [3, 5]] - center, axis=1)
    inner_radius = np.linalg.norm(inner[:, [3, 5]] - center, axis=1)
    seam_radius = 1 / np.hypot(direction[:, 0] / 0.080, direction[:, 1] / 0.073)
    seam_radius = np.minimum(seam_radius, donor_radius - 0.013)
    seam_height = 1.478 - 0.014 * direction[:, 1]
    # A 7 mm strip of the jersey folds back onto itself. Its rounded edge
    # and slight trough catch light on either side of the stitching.
    outer_rib = seam_radius + 0.007
    sections = [
        ((donor_radius + outer_rib) / 2, 0.0),
        (outer_rib, -0.00055),
        (seam_radius + 0.0056, 0.00105),
        (seam_radius + 0.0014, 0.00155),
        (seam_radius, 0.0003),
        (inner_radius, 0.0),
    ]
    for radius, rise in sections:
        t = (donor_radius - radius) / (donor_radius - inner_radius)
        ring = donor * (1 - t[:, None]) + inner * t[:, None]
        ring[:, [3, 5]] = center + radius[:, None] * direction
        # The cloth slopes into the neck opening. Below the folded binding
        # continue to the original hidden inner ring and its rig assignment.
        outer_t = np.clip((donor_radius - radius) / (donor_radius - seam_radius), 0, 1)
        inner_t = np.clip((seam_radius - radius) / (seam_radius - inner_radius), 0, 1)
        ring[:, 4] = (
            (1 - outer_t) * donor[:, 4] + outer_t * seam_height + inner_t * (inner[:, 4] - seam_height) + rise
        )
        current = list(range(len(vertices), len(vertices) + len(ring)))
        vertices.extend(ring)
        i = j = 0
        outer_angles = np.r_[previous_angles, theta[0] + tau]
        inner_angles = np.r_[theta, theta[0] + tau]
        while i < len(previous) or j < len(current):
            a = previous[i % len(previous)]
            b = current[j % len(current)]
            if i < len(previous) and (j == len(current) or outer_angles[i + 1] <= inner_angles[j + 1]):
                faces.append((previous[(i + 1) % len(previous)], a, b))
                i += 1
            else:
                faces.append((a, b, current[(j + 1) % len(current)]))
                j += 1
        previous, previous_angles = current, theta

    garment = np.array(vertices)
    # One planar chart and one area-weighted geometric normal per point,
    # including the closure. Both the normal map and roughness read actual jersey.
    garment[:, 9:11] = swatch + (garment[:, [3, 5]] - [0, 0.01]) * [0.096, 0.089]
    triangles = np.array(faces)
    p = garment[triangles, 3:6]
    face_normals = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0])
    normals = np.zeros((len(garment), 3))
    for corner in triangles.T:
        np.add.at(normals, corner, face_normals)
    garment[:, 6:9] = unit(normals)
    # The two raised returns and the back belong to the inside of the
    # jacket. Follow the original zip opening at the front and leave the
    # complete crew binding on the T-shirt beneath it.
    boundary_radius = np.linalg.norm(edge[:, [3, 5]] - center, axis=1)

    def jersey_edge(row):
        delta = row[[3, 5]] - center
        radius = np.linalg.norm(delta)
        angle = (np.arctan2(delta[1], delta[0]) - angles[0]) % tau + angles[0]
        outer_radius = np.interp(angle, stops, boundary_radius)
        # Continue the zip edges inward along the open jacket. The inner
        # return disappears beneath the skin before the shirt ring closes.
        depth = np.clip((outer_radius - radius) / 0.067, 0, 1)
        return max(shirt_edge(row) + 0.024 * depth, 0.050 - radius)

    for face in garment[triangles]:
        for material, sign in (("shirt", 1), ("jacket", -1)):
            cut, _ = clip(list(face), lambda row: sign * jersey_edge(row))
            if len(cut) < 3:
                continue
            cut = np.array(cut)
            if material == "jacket":
                cut[:, 9:11] = lining_swatch + (cut[:, [3, 5]] - [0, 0.01]) * [0.087, 0.028]
            for i in range(1, len(cut) - 1):
                a, b, c = cut[[0, i, i + 1]]
                packed = np.rint(cut[[0, i, i + 1], 3:6] * 10000)
                if np.any(np.cross(packed[1] - packed[0], packed[2] - packed[0])):
                    add(material, a, b, c)


def cloth_swatch(rows, tris, texture, mask, target):
    centers = rows[tris[mask], 9:11].mean(1)
    probes = np.array([[u, v] for u in np.linspace(-0.013, 0.013, 15) for v in np.linspace(-0.004, 0.004, 7)])
    patches = samples(texture, (centers[:, None, :] + probes).reshape(-1, 2)).reshape(
        len(centers), len(probes), 3
    )
    # Source-mapped patches must not cross a chart boundary or include coloured skin.
    mean = patches.mean(1)
    score = (
        np.linalg.norm(mean - target, axis=1)
        + np.max(np.linalg.norm(patches - mean[:, None, :], axis=2), axis=1) * 0.50
    )
    return centers[np.argmin(score)]


def prepare():
    data, vertices, tris, texture, names, source_pivots = read_source()
    bones = native_bones()
    rows = fit_rest(vertices, names, source_pivots, bones)
    denim = seated_hip_weights(rows, bones)
    labels = garment_labels(tris, rows, texture)
    centers = rows[tris, :3].mean(1)
    jacket_mask = (
        (labels == 0)
        & (centers[:, 1] > 1.15)
        & (centers[:, 1] < 1.39)
        & (centers[:, 2] > 0.065)
        & (abs(centers[:, 0]) > 0.12)
    )
    swatches = {
        # Interior of the donor's gray chest jersey (25 x 25 native map texels).
        # All three PBR channels sample this same chart.
        "neck": np.array([982., 600.]) / 1023,
        "cuff": cloth_swatch(rows, tris, texture, jacket_mask, [35, 35, 32]),
    }
    neck_segments = []
    points = {}
    groups = defaultdict(list)

    def add(name, a, b, c):
        dt = [pack(x) for x in (a, b, c)]
        if len(set(dt)) < 3 or np.linalg.norm(np.cross(b[3:6] - a[3:6], c[3:6] - a[3:6])) < 1e-9:
            return
        groups[name].extend(points.setdefault(v, len(points)) for v in dt)

    for tri, label in zip(tris, labels):
        cloth = denim if NAMES[label] == "jeans" else rows
        poly = [cloth[i] for i in tri]
        # Most of the mesh does not touch a trim and can retain the original indices.
        boundaries = []
        for section, fn in [
            ("neck", neck_level),
            ("right", lambda r: 0.683 - r[0]),
            ("left", lambda r: 0.683 + r[0]),
        ]:
            poly, cut = clip(poly, fn)
            if len(cut) == 2:
                boundaries.append((section, cut))
        if len(poly) < 3:
            continue
        name = NAMES[label]
        families = [(name, poly)]
        if (
            max(v[1] for v in poly) > 1.04
            and min(v[2] for v in poly) < 0.23
            and min(abs(v[0]) for v in poly) < 0.135
        ):
            shirt, _ = clip(poly, shirt_edge)
            outer, _ = clip(poly, lambda v: -shirt_edge(v))
            families = [("shirt", shirt), (name, outer)]
        for material, face in families:
            for j in range(1, len(face) - 1):
                add(material, face[0], face[j], face[j + 1])
        for section, (a, b) in boundaries:
            if not any(
                np.array_equal(v, a) and np.array_equal(poly[(j + 1) % len(poly)], b)
                for j, v in enumerate(poly)
            ):
                a, b = b, a
            if section == "neck":
                neck_segments.append((a,b))
            else:
                trim_strip(add, a, b, section, swatches["cuff"])
    neck_insert(add, neck_segments, swatches["neck"], swatches["cuff"])
    b64 = lambda arr: base64.b64encode(arr).decode("ascii")
    parts = [
        dict(name=k, triangles=len(groups[k]) // 3, indices=b64(np.array(groups[k], dtype="<u2").tobytes()))
        for k in NAMES
    ]
    assert len(points) < 65536 and all(p["triangles"] > 0 for p in parts)
    payload = dict(
        source=data["source"], sourceSha256=data["sourceSha256"], vertices=b64(b"".join(points)), parts=parts
    )
    return (
        "/* Generated by tools/prepare_player_outfit.py */\nDC.PlayerOutfitData="
        + json.dumps(payload, separators=(",", ":"))
        + ";\n"
        + DECODER
    )


if __name__ == "__main__":
    output = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "src/player-outfit-data.js"
    output.write_text(prepare())
