#!/usr/bin/env python3
"""Retarget the adult HM08 hand to the game's 49-bone skeleton (CC0 source).

Rebuild offline from the small hand crop. --extract also verifies the original
CC0 inputs and rebuilds that crop. All modelling coordinates are millimetres.
"""

import argparse
from base64 import b64encode
from collections import defaultdict
import hashlib
import json
import numpy as np
from pathlib import Path
from scipy.interpolate import PchipInterpolator
from scipy.sparse import csr_matrix, diags
from scipy.sparse.linalg import spsolve
from scipy.sparse.csgraph import connected_components


def length(x):
    return np.linalg.norm(x, axis=-1)


def unit(x):
    return x / length(x)[..., None]


def smooth(a, b, v):
    t = np.clip((v - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


ROOT = Path(__file__).resolve().parents[1]
CROP = ROOT / "assets/anatomy-source/hand-hm08.npz"
RUNTIME = ROOT / "src/player-hands.js"
TEMPLATE = ROOT / "tools/templates/player-hands.js.in"


def extract(src):
    # Use the wrist and metacarpal helpers to define a local, right-handed frame.
    hashes = json.loads((ROOT / "assets/hand-detail/manifest.json").read_text())[
        "inputSha256"
    ]
    for name in ("base.obj", "adult.target"):
        if hashlib.sha256((src / name).read_bytes()).hexdigest() != hashes[name]:
            raise ValueError("Unexpected input: " + name)
    verts = []
    tex = []
    parts = defaultdict(list)
    uv = []
    for l in (src / "base.obj").read_text().splitlines():
        a = l.split()
        if not a:
            continue
        if a[0] == "v":
            verts.append(list(map(float, a[1:4])))
        if a[0] == "vt":
            tex.append(list(map(float, a[1:3])))
        if a[0] == "g":
            g = a[1]
        if a[0] == "f":
            parts[g].append([int(x.split("/")[0]) - 1 for x in a[1:]])
            if g == "body":
                uv.append([int(x.split("/")[1]) - 1 for x in a[1:]])
    v = np.array(verts)
    for l in (src / "adult.target").read_text().splitlines():
        if l and l[0] != "#":
            a = l.split()
            v[int(a[0])] += np.array(list(map(float, a[1:])))
    v *= 100
    f = np.array(parts["body"])
    j = {
        g[8:]: v[np.unique(np.array(x).ravel())].mean(0)
        for g, x in parts.items()
        if g.startswith("joint-l-") and ("hand" in g or "finger" in g or "elbow" in g)
    }
    w = j["hand"]
    y = unit(w - j["finger-3-1"])
    z = j["finger-2-1"] - j["finger-5-1"]
    x = unit(np.cross(y, z))
    z = np.cross(x, y)
    axes = np.array([x, y, z]).T
    local = (v - w) @ axes
    J = {k: (p - w) @ axes for k, p in j.items()}
    sel = np.flatnonzero((local[f, 1] < 58).all(1) & (v[f, 0] > 380).all(1))
    idx, F = np.unique(f[sel], return_inverse=True)
    F = F.reshape(-1, 4)
    P = local[idx]
    uvs = np.array(tex)[np.array(uv)[sel]]

    joints = np.array(
        [[J[f"finger-{d}-{j}"] for j in range(1, 5)] for d in range(1, 6)]
    )
    if F.shape != (1678, 4):
        raise ValueError("Unexpected HM08 crop")
    return dict(p=P, f=F, uv=uvs, face=sel, joints=joints)


nailIds = [
    9039,
    9038,
    9036,
    9037,
    9035,
    9034,
    9085,
    8364,
    8365,
    9084,
    8362,
    8363,
    8361,
    8360,
    8550,
    9123,
    9122,
    8551,
    8549,
    8548,
    8547,
    8546,
    8736,
    9161,
    9160,
    8737,
    8735,
    8734,
    8733,
    8732,
    8922,
    9198,
    8921,
    9199,
    8923,
    8920,
    8919,
    8918,
]


def connectivity(p, f):
    edges = np.stack([f, np.roll(f, -1, axis=1)], axis=2).reshape(-1, 2)
    e, ix, cnt = np.unique(
        np.sort(edges, axis=1), axis=0, return_inverse=True, return_counts=True
    )
    dist = length(p[e[:, 0]] - p[e[:, 1]])
    graph = csr_matrix((1 / dist, (e[:, 0], e[:, 1])), (len(p),) * 2)
    graph = graph + graph.T
    return e, ix.reshape(f.shape), np.unique(e[cnt == 1]), graph


def regularizer(adj, weights, beta):
    # Diffuse across mesh neighbours, never across adjacent fingers.
    return spsolve(diags(adj.sum(1).A1 + beta) - adj, weights * beta[:, None])


# Source cross sections in the local frame determined by the first and last
# landmark of each finger. Centre offsets are transverse, in millimetres.
centers = [
    [
        [10, -6, -1],
        [43, -4.2, -4.2],
        [54, -3.6, -5],
        [72, -1.9, -3.8],
        [85, -1.2, -1.1],
        [98, -0.9, -1.1],
    ],
    [
        [0, -6, 3],
        [10, -5, 2],
        [23, -1.7, 0.1],
        [35, -0.6, 0],
        [50, -0.5, 0.2],
        [60, 0, 0],
        [73, -0.9, 0],
        [83, 0.3, 0.2],
    ],
    [
        [0, -10, 0],
        [14, -8, -0.5],
        [28, -4.6, -0.2],
        [42, -2.4, -0.1],
        [56, -1.9, -0.7],
        [71, -0.9, -0.7],
        [84, -1.2, -0.9],
        [96, 0.8, -1],
    ],
    [
        [0, -8, 0],
        [15, -7, 0.4],
        [25, -4, 0.3],
        [37, -1.6, 0.5],
        [55, -1, 0.3],
        [69, -0.9, 0],
        [79, -1.4, 0],
        [89, 1, -0.4],
    ],
    [
        [0, -4, 0.4],
        [12, -3, 0],
        [21, -1.2, 0.4],
        [32, -1.2, 0.6],
        [42, -1.3, 0.6],
        [50, -2, 0.3],
        [62, -1, 0.2],
    ],
]
stations = [
    [0, 33, 73, 104],
    [0, 28, 54, 83],
    [0, 38, 68, 96],
    [0, 33, 60, 90],
    [0, 23, 41, 63],
]


def finger(P, J, adj, digit):
    points = J[digit]
    down = unit(points[3] - points[0])
    lateral = unit(np.cross([1, 0, 0], down))
    a, h, b = (
        (P - points[0]) @ np.stack([np.cross(down, lateral), down, lateral], 1)
    ).T
    knots = np.array(centers[digit])
    c = PchipInterpolator(knots[:, 0], knots[:, 1:])(
        np.clip(h, knots[0, 0], knots[-1, 0])
    )
    a = a - c[:, 0]
    b = b - c[:, 1]
    # Root, intermediate and terminal joints and fingertip, relative to the wrist.
    if digit == 0:
        target = [[-8, -43, 28], [-18, -66, 46], [-22, -87, 55], [-24, -107, 60]]
    else:
        z, y, l1, l2, l3 = [
            (23, -86, 31, 22, 17),
            (3, -91, 34, 24, 19),
            (-17, -86, 31, 22, 18),
            (-34, -72, 23, 17, 15),
        ][digit - 1]
        target = [
            [0, y, z],
            [-1.5, y - l1, z],
            [-3, y - l1 - l2, z],
            [-4, y - l1 - l2 - l3 - 4, z + 1],
        ]
    target = np.array(target)
    line = PchipInterpolator(stations[digit], target)
    hh = np.clip(h, -40, stations[digit][-1] + 4)
    axis = unit(line.derivative()(hh))
    side = unit(np.cross([1, 0, 0], axis))
    normal = np.cross(axis, side)
    rw = [0.83, 0.78, 0.77, 0.77, 0.74][digit]
    rl = [0.86, 0.79, 0.79, 0.79, 0.78][digit]
    pos = line(hh) + (a * rw)[:, None] * normal + (b * rl)[:, None] * side
    start = [49, 17, 20, 20, 14][digit]
    outside = (h > start) & (a * a + b * b < (15 if digit < 4 else 12) ** 2)
    ok = outside & (h > stations[digit][2])
    cand = np.flatnonzero(outside)
    _, comp = connected_components(adj[cand][:, cand])
    mark = np.zeros(len(P), bool)
    mark[cand[comp == np.argmax(np.bincount(comp[ok[cand]]))]] = True
    return pos, h, mark


def model(P, J, adj):
    x, y, z = P.T
    t = smooth(1, -109, y)
    p = np.c_[
        x * (0.84 - 0.13 * t) + 9 * t + 1.1, y * 0.79, z * (0.87 - 0.11 * t) - 1.2 * t
    ]
    hood = smooth(-30, 4, y)
    p[:, 2] *= 1 - 0.06 * hood
    p[:, 0] -= np.maximum(y, 0) * 0.023
    digits = [finger(P, J, adj, i) for i in range(5)]
    groups = np.stack([d[2] for d in digits], axis=1)
    assert groups.sum(1).max() == 1
    beta = np.full(len(P), 0.00025)
    beta += smooth(-104, -45, y) * 0.18 * (~groups.any(axis=1))
    beta += smooth(43, 10, z) * smooth(-80, -38, y) * 0.10
    beta[groups.any(1)] = 12
    share = regularizer(adj, groups.astype(float), beta)
    # Extending the rigid finger transformations into the palm gives the
    # knuckles a continuous profile without erasing the webs.
    for j, (dest, h, _) in enumerate(digits):
        mix = share[:, j] * smooth(*([7, 48] if j == 0 else [-32, 13]), h)
        p += (dest - p) * mix[:, None]
    # Carpal pad and first metacarpal. Leave the palm landmark at X=-13 mm.
    px, py, pz = p.T
    shoulder = (
        smooth(-3, -22, px)
        * smooth(-3, 20, pz)
        * smooth(0, -36, py)
        * smooth(-83, -42, py)
    )
    p[:, 0] += 5.2 * shoulder * (1 - smooth(29, 54, pz))
    p[:, 0] -= (
        1.5 * smooth(4, -10, px) * np.exp(-(((py + 50) / 23) ** 2) - (pz / 12) ** 2)
    )
    # Round the palm while clearing the thumb side of the grip.
    p[:, 0] -= (
        4.9 * smooth(4, -10, px) * np.exp(-(((py + 51) / 15) ** 2) - (pz / 13) ** 2)
    )
    p[:, 0] += (
        4
        * smooth(-4, -15, px)
        * np.exp(-(((py + 25) / 16) ** 2))
        * (1 - smooth(24, 49, pz))
    )
    p[:, 0] += (
        1.8
        * smooth(-6, -16, px)
        * np.exp(-(((py + 36) / 13) ** 2) - ((pz - 24) / 12) ** 2)
    )
    p[:, 0] -= (
        2.15
        * smooth(-15, -24, px)
        * np.exp(-(((py + 65) / 8) ** 2) - ((pz - 44) / 8) ** 2)
    )
    # Dorsum tendons fan from the centre of the wrist to the row of knuckles.
    for z0, y0 in [(23, -86), (3, -91), (-17, -86), (-34, -72)]:
        crest = pz - z0 * (0.52 + 0.48 * smooth(0, y0, py))
        tendon = (
            0.78
            * np.exp(-((crest / 3.8) ** 2))
            * smooth(0, -32, py)
            * smooth(y0 - 6, y0 + 11, py)
        )
        head = 1.8 * np.exp(-(((py - y0 - 3) / 9) ** 2) - ((pz - z0) / 7) ** 2)
        p[:, 0] += (tendon + head) * smooth(-1, 8, px)
    # Assign tightly fitted influences to distal phalanges and diffuse only
    # near the metacarpophalangeal joints and saddle of the thumb.
    weights = np.zeros((len(P), 17))
    weights[:, 0] = smooth(-17, 36, p[:, 1])
    for k, (_, h, _) in enumerate(digits):
        a, b = stations[k][1:3]
        u = smooth(a - 9, a + 9, h)
        v = smooth(b - 7, b + 7, h)
        i = [14, 2, 5, 8, 11][k]
        gate = smooth(-21, 12, h) * share[:, k]
        if k == 0:
            basal = (
                smooth(5, 55, pz - 0.4 * px)
                * smooth(-9, -52, py)
                * smooth(-100, -55, py)
            )
            stem = smooth(37, 56, h) * share[:, 0]
            gate = basal * (1 - stem) + stem
            u = smooth(21, 46, h)
            v = smooth(b - 14, b + 14, h)
            gate = np.maximum(gate, share[:, 0] * smooth(19, 42, h))
            gate *= 1 - smooth(-70, -96, py) * (1 - smooth(32, 47, pz))
        else:
            gate *= 1 - weights[:, 14:].sum(1)
        weights[:, i : i + 3] = gate[:, None] * np.c_[1 - u, u - v, v]
    weights[:, 0] *= 1 - weights[:, 2:].sum(1)
    weights[:, 1] = 1 - weights.sum(1)
    # A narrowing stub behind the cuff stays inside the cloth during wrist rotation.
    taper = smooth(11, 33, p[:, 1])
    p[:, 0] *= 1 - 0.53 * taper
    p[:, 2] *= 1 - 0.56 * taper
    return p, weights


def subdivide(z, F, UV, E, EF, rim, nails):
    """One Catmull-Clark step. UVs stay face-local and the hidden rim is pinned."""
    n = len(z)
    faces = z[F].mean(1)
    rows = EF.ravel()
    fold = np.repeat(faces, 4, axis=0)

    def accumulate(idx, values, total):
        sums = np.zeros((total, z.shape[1]))
        np.add.at(sums, idx, values)
        return sums

    count = np.bincount(rows)
    m = z[E].mean(1)
    edge = (2 * m + accumulate(rows, fold, len(E))) / 4
    edge[count < 2] = m[count < 2]
    val = np.bincount(F.ravel())
    full = val[:, None]
    a = accumulate(F.ravel(), fold, n) / full
    b = accumulate(E.ravel(), np.repeat(m, 2, 0), n) / full
    moved = ((full - 3) * z + a + 2 * b) / full
    moved[rim] = z[rim]
    quads = np.stack(
        [
            F,
            EF + n,
            np.tile((np.arange(len(F)) + n + len(E))[:, None], (1, 4)),
            np.roll(EF, 1, axis=1) + n,
        ],
        -1,
    ).reshape(-1, 4)
    coords = np.stack(
        [
            UV,
            (UV + np.roll(UV, -1, axis=1)) / 2,
            np.tile(UV.mean(1)[:, None, :], (1, 4, 1)),
            (UV + np.roll(UV, 1, axis=1)) / 2,
        ],
        2,
    ).reshape(-1, 4, 2)
    return np.concatenate([moved, edge, faces]), quads, coords, np.repeat(nails, 4)


def triangles(p, f, uv, n):
    flip = length(p[f[:, 0]] - p[f[:, 2]]) > length(p[f[:, 1]] - p[f[:, 3]])
    sel = np.array([[0, 1, 2, 0, 2, 3], [1, 2, 3, 1, 3, 0]])[flip.astype(int)]
    ix = np.arange(len(f))[:, None]
    return f[ix, sel].reshape(-1, 3), uv[ix, sel].reshape(-1, 3, 2), np.repeat(n, 2)


def normals(p, f):
    a, b, c = p[f].transpose(1, 0, 2)
    n = np.cross(b - a, c - a)
    if length(n).min() <= 1e-10:
        raise ValueError("Collapsed triangle after quantization")
    out = np.zeros_like(p)
    np.add.at(out, f.ravel(), np.repeat(n, 3, axis=0))
    return unit(out)


def quantize(w):
    ix = np.argsort(-w, axis=1, kind="stable")[:, :4]
    t = w[np.arange(len(w))[:, None], ix]
    t = np.rint(t / t.sum(1, keepdims=True) * 255).astype(int)
    t[:, 0] += 255 - t.sum(1)
    return ix, t


def build(crop):
    P, F, UV, J = (crop[k] for k in ("p", "f", "uv", "joints"))
    nails = np.isin(crop["face"], nailIds)
    if nails.sum() != len(nailIds):
        raise ValueError("Missing HM08 nail faces")
    E, EF, rim, adj = connectivity(P, F)
    p, w = model(P, J, adj)
    data, faces, uv, n = subdivide(np.c_[p, w], F, UV, E, EF, rim, nails)
    p = data[:, :3]
    w = data[:, 3:]
    # A shared edge either subdivides on both sides or stays intact.
    # Preserve the plates and subdivide the palm and large knuckles.
    split = length(p[E[:, 0]] - p[E[:, 1]]) > 3.85
    split[EF[nails]] = True
    counts = split[EF].sum(1)
    full = np.repeat(counts == 4, 4)
    small = counts == 0
    tris = [
        triangles(p, faces[full], uv[full], n[full]),
        triangles(p, F[small], UV[small], nails[small]),
    ]
    centers = np.arange(len(F)) + len(P) + len(E)
    for j in range(4):
        for halves in [False, True]:
            use = (counts != 0) & (counts != 4) & (split[EF[:, j]] == halves)
            a = F[use, j]
            b = F[use, (j + 1) % 4]
            c = centers[use]
            ta = UV[use, j]
            tb = UV[use, (j + 1) % 4]
            tc = UV[use].mean(1)

            def part(a, b, ta, tb):
                tris.append(
                    (np.stack([a, b, c], 1), np.stack([ta, tb, tc], 1), nails[use])
                )

            if halves:
                m = EF[use, j] + len(P)
                tm = (ta + tb) * 0.5
                part(a, m, ta, tm)
                part(m, b, tm, tb)
            else:
                part(a, b, ta, tb)
    f, uv, n = [np.concatenate(x) for x in zip(*tris)]
    chosen, reverse = np.unique(f, return_inverse=True)
    return p[chosen], w[chosen], reverse.reshape(f.shape), uv, n


def emit(p, w, f, uv, n):
    p = np.rint((p + [263.7, 885, 0]) * 10) / 10
    ix, t = quantize(w)
    j = (np.array([12, 13] + list(range(34, 49))))[ix]
    j[t == 0] = 0
    normals0 = normals(p, f)
    dtype = np.dtype(
        [
            ("pos", "<i2", (3,)),
            ("norm", "<i2", (3,)),
            ("uv", "<u2", (2,)),
            ("j", "u1", (4,)),
            ("w", "u1", (4,)),
        ]
    )
    rows = np.zeros(f.shape, dtype=dtype)
    rows["pos"] = np.rint(p * 10)[f]
    rows["norm"] = np.rint(normals0 * 32767)[f]
    rows["uv"] = np.rint(uv * 65535)
    rows["j"] = j[f]
    rows["w"] = t[f]
    verts, ind = np.unique(rows, return_inverse=True)
    assert len(verts) < 65536
    ind = ind.astype("<u2").reshape(f.shape)
    s = TEMPLATE.read_text(encoding="utf-8")
    for key, data in [("VERTS", verts), ("TRISKIN", ind[~n]), ("TRINAILS", ind[n])]:
        s = s.replace(key, b64encode(data.tobytes()).decode())
    return s.encode("utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--extract",
        type=Path,
        metavar="DIR",
        help="directory with base.obj and adult.target",
    )
    parser.add_argument("--check", action="store_true", help="compare without writing")
    args = parser.parse_args()
    if args.extract:
        crop = extract(args.extract)
        if args.check:
            with np.load(CROP, allow_pickle=False) as stored:
                for k, v in crop.items():
                    np.testing.assert_allclose(v, stored[k], rtol=0, atol=1e-10)
        else:
            np.savez_compressed(CROP, **crop)
    with np.load(CROP, allow_pickle=False) as stored:
        output = emit(*build(stored))
    if args.check:
        if output != RUNTIME.read_bytes():
            raise SystemExit("Regenerate src/player-hands.js")
    else:
        RUNTIME.write_bytes(output)
    print(RUNTIME.name, hashlib.sha256(output).hexdigest())


if __name__ == "__main__":
    main()
