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
    if section == "neck":
        direction = unit(np.array([p[0], p[2] + 0.016]))
        depth = direction[1]
        inner[3:6] = [
            direction[0] * 0.043,
            1.479 - 0.010 * max(0, depth) + 0.010 * max(0, -depth),
            direction[1] * 0.037 - 0.017,
        ]
        inner[6:9] = unit(np.array([-0.32 * direction[0], 0.86, -0.32 * depth]))
        inner[11:] = 0
        inner[11 + 2], inner[11 + 3] = 0.65, 0.35
    else:
        sign = 1 if section == "right" else -1
        direction = unit(np.array([p[0] - sign * 0.2637, p[2]]))
        inner[3:6] = [sign * 0.2637 + direction[0] * 0.011, 0.883, -0.001 + direction[1] * 0.017]
        inner[6:9] = unit(np.array([direction[0] * 0.25, -1.0, direction[1] * 0.25]))
        inner[11:] = 0
        inner[11 + (7 if sign < 0 else 13)] = 1.0
    return inner, np.arctan2(direction[1], direction[0]) / (2 * np.pi)


def trim_strip(add, a, b, section, swatch):
    """Bind the cut to a smooth, fabric-lined ring beneath the editable skin.

    Give the entire segment its own contiguous UV quad in actual source fabric.
    Interpolating between unrelated UV islands can display the donor's skin.
    """
    a, b = a.copy(), b.copy()
    ia, ta = trim_inner(a, section)
    ib, tb = trim_inner(b, section)
    step = (tb - ta + 0.5) % 1 - 0.5
    step = np.copysign(max(abs(step), 0.008), step)
    start = (ta + 0.5) % 1
    end = start + step
    name = "shirt" if section == "neck" else "jacket"
    a[6:9] = unit(a[6:9] * 0.2 + ia[6:9] * 0.8)
    b[6:9] = unit(b[6:9] * 0.2 + ib[6:9] * 0.8)
    for r, u, v in [(a, start, 0), (b, end, 0), (ia, start, 1), (ib, end, 1)]:
        r[9:11] = swatch + [0.022 * (u - 0.5), 0.007 * (v - 0.5)]
    ma, mb = (a + ia) / 2, (b + ib) / 2
    if section == "neck":
        ma[4] += 0.0025
        mb[4] += 0.0025
    add(name, b, a, ma)
    add(name, b, ma, mb)
    add(name, mb, ma, ia)
    add(name, mb, ia, ib)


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
    rows = fit_rest(vertices, names, source_pivots, native_bones())
    labels = garment_labels(tris, rows, texture)
    centers = rows[tris, :3].mean(1)
    shirt_mask = np.array([shirt_edge(p) > 0.014 for p in centers]) & (centers[:, 1] > 1.09)
    jacket_mask = (
        (labels == 0)
        & (centers[:, 1] > 1.15)
        & (centers[:, 1] < 1.39)
        & (centers[:, 2] > 0.065)
        & (abs(centers[:, 0]) > 0.12)
    )
    swatches = {
        "neck": cloth_swatch(rows, tris, texture, shirt_mask, [68, 69, 68]),
        "cuff": cloth_swatch(rows, tris, texture, jacket_mask, [35, 35, 32]),
    }
    points = {}
    groups = defaultdict(list)

    def add(name, a, b, c):
        dt = [pack(x) for x in (a, b, c)]
        if len(set(dt)) < 3 or np.linalg.norm(np.cross(b[3:6] - a[3:6], c[3:6] - a[3:6])) < 1e-9:
            return
        groups[name].extend(points.setdefault(v, len(points)) for v in dt)

    for tri, label in zip(tris, labels):
        poly = [rows[i] for i in tri]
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
            trim_strip(add, a, b, section, swatches["neck" if section == "neck" else "cuff"])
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
