"""Export the historical near surface with the new shared atlas to isolate UV rounding."""
import argparse
import base64
import json
from pathlib import Path
import sys
from unittest.mock import patch

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'tools'))
import export_market_resident as resident


def control(previous, output):
    # The exporter sizes the pigment charts from the union of both meshes.
    # Use the old near triangles with the current far ones, for this control only.
    module = 'market-ped-data.js'
    prefix = 'DC.MarketPedData='
    old = json.loads((previous / 'src' / module).read_text().split(prefix)[1].strip().removesuffix(';'))
    current = resident.module_data(module, prefix, ';')
    assert old['sourceSha256'] == current['sourceSha256']
    near = base64.b64decode(old['vertices'])
    far = current['levels'][1]
    indices = np.frombuffer(base64.b64decode(far['indices']), '<u2').astype(int)
    indices += len(near) // resident.SOURCE_FORMAT.itemsize
    assert indices.max() < 65536
    old['vertices'] = base64.b64encode(near + base64.b64decode(current['vertices'])).decode()
    old['levels'][1] = dict(far, indices=base64.b64encode(indices.astype('<u2')).decode())

    read_module = resident.module_data

    def read(name, start, end):
        return old if name == module else read_module(name, start, end)

    with patch.object(resident, 'module_data', read):
        resident.export(output.resolve(), Path('artifacts/gltf-tools/node_modules/mikktspace').resolve())


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base', type=Path)
    parser.add_argument('salida', type=Path)
    args = parser.parse_args()
    control(args.base, args.salida)
