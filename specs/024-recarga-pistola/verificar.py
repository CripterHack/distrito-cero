"""Check both hands against the waist and chest in pistol reload poses."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import subprocess
import sys

import bpy
from mathutils.bvhtree import BVHTree
import numpy as np


def positions(stream, mesh):
    raw = stream.read(12 * mesh['count'])
    xyz = np.frombuffer(raw, dtype=np.float32).reshape(mesh['count'], 3)
    if not np.isfinite(xyz).all():
        raise ValueError('Invalid vertices')
    return xyz


def tree(xyz, faces):
    return BVHTree.FromPolygons(xyz.tolist(), faces, all_triangles=True)


def measure(parts, clothes, topology):
    # A hand can be entirely inside the trousers without crossing any faces.
    # Test rays along the actor's depth axis as well.
    result = {}
    for name, points in clothes.items():
        lower, upper = points.min(0), points.max(0)
        surface = None
        for part, (vertices, hand) in parts.items():
            if np.any(vertices.min(0) > upper) or np.any(vertices.max(0) < lower):
                continue
            if surface is None:
                surface = tree(points, topology[name]['faces'])
            if hand is None:
                hand = tree(vertices, topology[part]['faces'])
                parts[part] = vertices, hand
            pairs = len(hand.overlap(surface))
            inside = np.all((vertices >= lower) & (vertices <= upper), axis=1)
            enclosed = sum(surface.ray_cast(v, (0, 0, 1))[0] is not None and
                           surface.ray_cast(v, (0, 0, -1))[0] is not None
                           for v in vertices[inside].tolist())
            if pairs or enclosed:
                result[part + '/' + name[1:]] = [pairs, enclosed]
    return result


def read_result(stream, cfg):
    header = json.loads(stream.readline())
    topology = header.pop('topology')
    counts = {k: [m['count'], len(m['faces'])] for k, m in topology.items()}
    for side in 'LR':
        if counts[side+'skin'] != [4211, 8292] or counts[side+'nails'] != [215, 304]:
            raise ValueError('Unexpected hand mesh')
    if counts['magazine'] != [36, 12]:
        raise ValueError('Unexpected magazine mesh')
    report = dict(**header, topology=counts, results=[])
    for profile in cfg['profiles']:
        cache = {}
        names = [k for k in topology if k.startswith(str(profile['outfit']))]
        for crouch, aim in itertools.product(cfg['stances'], cfg['aims']):
            failed = {}
            at52 = None
            palettes, props = hashlib.sha256(), hashlib.sha256()
            for phase in cfg['phases']:
                palette = stream.read(32)
                if len(palette) != 32:
                    raise EOFError('Missing pose')
                if phase == 52:
                    at52 = palette.hex()
                palettes.update(palette)
                magazine = positions(stream, topology['magazine'])
                props.update(magazine)
                key = (palette, magazine.tobytes())
                if key not in cache:
                    parts = {k: (positions(stream, topology[k]), None)
                             for k in ('Lskin', 'Lnails', 'Rskin', 'Rnails')}
                    parts['magazine'] = magazine, None
                    clothes = {k: positions(stream, topology[k]) for k in names}
                    cache[key] = measure(parts, clothes, topology)
                if cache[key]:
                    failed[f"{phase:g}"] = cache[key]
            by_part = {tag: sum(any(k.startswith(tag) for k in result) for result in failed.values())
                       for tag in ('L', 'R', 'magazine')}
            row = dict(**profile, crouch=crouch, aim=aim, palettesSha256=palettes.hexdigest(),
                       magazineSha256=props.hexdigest(), at52PaletteSha256=at52,
                       failures=len(failed), byPart=by_part,
                       affected=list(failed))
            if '52' in failed:
                row['at52'] = failed['52']
            report['results'].append(row)
            print(profile['preset'], profile['build'], crouch, aim, len(failed), 'affected',
                  list(failed)[:3], failed.get('52', next(iter(failed.values()), {})), flush=True)
    return report


def run(root, cfg):
    cmd = ['node', Path(__file__).with_name('cintura.cjs').resolve(), json.dumps(cfg)]
    with subprocess.Popen(cmd, cwd=root, stdout=subprocess.PIPE) as p:
        report = read_result(p.stdout, cfg)
        if p.stdout.read(1) or p.wait():
            raise RuntimeError('Invalid geometry stream')
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--sweep', action='store_true')
    parser.add_argument('--down', action='store_true', help='Low gaze with broad clothing')
    parser.add_argument('--baseline', type=Path, help='Another checkout of v0.20.47')
    parser.add_argument('--out', type=Path)
    args = parser.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
    profiles = [dict(preset='nomada', outfit=0, build=-.25), dict(preset='aurora', outfit=1, build=-.1)]
    if args.down:
        profiles = [dict(p, build=1) for p in profiles]
    else:
        profiles += [dict(p, build=b) for p in profiles for b in (-1, 1)]
    cfg = dict(profiles=profiles, stances=[0, 1], aims=[1, .5, .2] if args.down else [0, .2, 1],
               pitch=-.75 if args.down else 0, phases=[0, 2, 27, 52, 77, 99.5, 100])
    if args.sweep:
        cfg['phases'] = [0] + [2 + i*2.5 for i in range(40)] + [100]
    report = dict(blender=bpy.app.version_string, item='pistol', ready=1, time=1.25,
                  at52Columns=['intersectingPairs', 'pointsBetween'], **cfg)
    if args.baseline:
        report['baseline'] = run(args.baseline, cfg)
    report['current'] = run(Path.cwd(), cfg)
    if args.out:
        args.out.write_text(json.dumps(report, indent=2, allow_nan=False)+'\n')
    failures = sum(row['failures'] for row in report['current']['results'])
    if failures:
        raise ValueError(f'{failures} samples with hand contacts or enclosure')


if __name__ == '__main__':
    main()
