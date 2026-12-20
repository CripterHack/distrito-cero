"""Cross-check the surface of each hand and the overlap between both hands."""
from collections import Counter
import io
import json
from pathlib import Path
import subprocess
import sys

import bpy
from mathutils.bvhtree import BVHTree

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE.parent / '023-manos-anatomicas'))
from verificar import Surface, frame


def label(hand, index):
    # Majority of the dominant bones, solely to locate an overlap.
    return Counter(hand.labels[i] for i in hand.polygons[index]).most_common(1)[0][0]


def measure(stream, hands, phase):
    # Replay the same vertex block for the established single-hand analysis
    # and for the independent left-right triangle intersection test.
    rows, trees = [], []
    for hand in hands:
        block = stream.read(24 * hand.count)
        rows.extend(hand.measure(io.BytesIO(block)))
        p, _ = frame(io.BytesIO(block), hand.count)
        trees.append(BVHTree.FromPolygons(p.tolist(), hand.polygons, all_triangles=True))
    pairs = trees[0].overlap(trees[1])
    rows.append(len(pairs))
    if pairs:
        print(phase, Counter((label(hands[0], i), label(hands[1], j)) for i, j in pairs))
    return rows


def scan(root):
    with subprocess.Popen(['node', HERE / 'malla.cjs'], cwd=root, stdout=subprocess.PIPE) as child:
        stream = child.stdout
        report = json.loads(stream.readline())
        hands = []
        for h in report.pop('hands'):
            surface = Surface(stream, h)
            surface.labels = h['labels']
            hands.append(surface)
        if len(hands) != 2 or any(h.stats['degenerate'] for h in hands):
            raise ValueError('Expected two non-degenerate hand surfaces')
        report['triangles'] = [h.stats['triangles'] for h in hands]
        series = report.pop('series')
        report['samples'] = []
        for case in series:
            phases = case.get('aim') or case.get('phases') or case['ticks']
            rows = [measure(stream, hands, phase) for phase in phases]
            report['samples'].append(rows)
            counts = [sum(bool(row[i]) for row in rows) for i in (0, 1, 3, 4, 6)]
            print(report['version'], case['action'], case['crouch'], case['pitch'], len(rows), counts,
                  max(max(row[2], row[5]) for row in rows), flush=True)
        if stream.read(1) or child.wait():
            raise RuntimeError('Incomplete pose stream')
    return series, report


if __name__ == '__main__':
    roots = sys.argv[sys.argv.index('--')+1:]
    if len(roots) not in (2, 3):
        raise ValueError('Usage: blender -b -t 1 -P malla.py -- CHECKOUT OUTPUT.json [REFERENCE.json]')
    series, result = scan(Path(roots[0]))
    record = dict(blender=bpy.app.version_string, preset='nomada',
                  columns=['pairsL', 'flipsL', 'webGrowthMmL', 'pairsR', 'flipsR', 'webGrowthMmR', 'betweenHands'],
                  series=series, result=result)
    if len(roots) == 3:
        before = json.loads(Path(roots[2]).read_text())
        for field in ('blender', 'columns', 'preset', 'series'):
            if record[field] != before[field]:
                raise ValueError(f'Incompatible reference {field}')
        record['baseline'] = before['result']
        for field in ('meshSHA256', 'triangles'):
            if result[field] != record['baseline'][field]:
                raise ValueError(f'Hand geometry changed: {field}')
    Path(roots[1]).write_text(json.dumps(record, allow_nan=False)+'\n')
    if 'baseline' in record:
        # Keep the report available to diagnose the first offending sample.
        for case, rows in zip(series, result['samples']):
            phases = case.get('aim') or case.get('phases') or case['ticks']
            for phase, row in zip(phases, rows):
                if any(row[i] for i in (0, 1, 3, 4, 6)) or max(row[2], row[5]) >= 15:
                    raise ValueError((case['action'], case['crouch'], case['pitch'], phase, row))
