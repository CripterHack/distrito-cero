"""Comprobación de los PNG de la recarga y de la pose dibujada."""
import argparse
from hashlib import sha256
import json
from math import isfinite
from pathlib import Path
import struct

from PIL import Image

from recarga import IDS, TICKS, MACROS

DIGITS = ('index', 'middle', 'ring', 'little', 'thumb')
REFERENCE = 'dcab711a8b643efc40eee417aaa87156738cbf1e271bfbc46441758f9e35bf7a'


def read(folder, version):
    report = json.loads((folder/'report.json').read_text())
    assert report['version'] == version
    if version == '0.20.51':
        assert report['html'] == REFERENCE
    assert report['environment']['quality'] == 'high'
    assert report['environment']['drawingBuffer'] == [720, 624]
    assert report['environment']['version'].startswith('WebGL 2.0')
    expected = [f'{item}_{view}' for view in ['borde', 'frente', 'plano'] for item in IDS]
    expected += [f'paso{tick}' for tick in TICKS]
    expected += [f'rifle_{view}' for view in MACROS]
    assert [f['key'] for f in report['frames']] == expected
    at_rest = {}
    for row in report['frames']:
        key = row['key']
        png = folder/(key+'.png')
        assert sha256(png.read_bytes()).hexdigest() == row['sha256'], key
        with Image.open(png) as im:
            assert im.size == (720, 624), key
            im.verify()
        item, tick = row['selected'], row['tick']
        view = row['case']['view']
        row['section'] = view
        assert item == row['visible'] == row['case']['sample']['weapon']
        assert key == (f'{item}_{view}' if tick is None else f'paso{tick}')
        assert row['stage'] == 'Recargar' and not row['glError'] and row['aim'] == 1
        assert abs(row['progressActual']-(.52 if tick is None else tick/114)) < 1e-8
        assert set(row['distalMm']) == set(DIGITS)
        assert all(map(isfinite, row['distalMm'].values()))
        assert all(map(isfinite, row['bones']))
        assert abs(row['skin'][1] - row['rootY'] + .042) < 1e-8, key
        row['palette'] = sha256(struct.pack('<784f', *row.pop('bones'))).hexdigest()
        if view in ('borde', 'frente', *MACROS):
            pose = tuple(row[name] for name in ['palette', 'skin', 'magazine', 'distalMm', 'rootY'])
            assert pose == at_rest.setdefault(item, pose), key
    return report


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', type=Path)
    parser.add_argument('version')
    args = parser.parse_args()
    report = read(args.directory, args.version)
    for f in report['frames']:
        print(f['key'].ljust(14), *(f"{f['distalMm'][d]:7.3f}" for d in DIGITS))
