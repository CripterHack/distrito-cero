"""Measure the grazing highlight under the seated urban jacket in WebGL."""
import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
from PIL import Image

# Two stretches of ribbing on either side of the back seam, with room for
# several rows of camera/geometry drift. Coordinates refer to the full frame.
BANDS = {'left': (260, 169, 351, 187), 'right': (512, 174, 557, 198)}
LIMIT = 20  # at most 8% of the 8-bit display range above both neighbours


def hem_peaks(image):
    """P90 across columns of the strongest narrow positive luma excursion."""
    assert image.size == (732, 624)
    luma = np.asarray(image.convert('RGB')) @ [.2126, .7152, .0722]
    result = {}
    for side, (x0, y0, x1, y1) in BANDS.items():
        strip = luma[y0-4:y1+4, x0:x1]
        # Check that neither garment has dropped into black or become sky.
        assert all(5 < np.median(row) < 65 for row in (strip[0], strip[-1])), side
        # The line spans 1–3 rows. Compare to the brighter neighbour at
        # ±4 pixels so a simple step from jacket to denim contributes zero.
        peaks = np.maximum(0, strip[4:-4] - np.maximum(strip[:-8], strip[8:]))
        result[side] = round(float(np.percentile(peaks.max(axis=0), 90)), 3)
    return result


def check_hem(folder):
    report = json.loads((folder / 'capturas.json').read_text())
    frame = report['frames']['nomada_1_dorso']
    case = frame['case']
    assert case['look']['outfit'] == 0 and case['look']['build'] == 1
    assert case['sample']['actor']['seatBlend'] == 1 and case['light'] == 'neutral'
    np.testing.assert_allclose(frame['camera']['eye'], [-.260652, .94, -1.056134], atol=1e-5)
    np.testing.assert_allclose(frame['camera']['target'], [0, .89, -.07], atol=1e-5)
    assert frame['camera']['fov'] == .62
    path = folder / 'nomada_1_dorso.png'
    assert hashlib.sha256(path.read_bytes()).hexdigest() == frame['png']
    with Image.open(path) as image:
        return hem_peaks(image)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path, help='Directory produced by captura.py')
    peaks = check_hem(parser.parse_args().folder)
    print(peaks)
    assert max(peaks.values()) <= LIMIT, f'Urban jacket hem exceeds {LIMIT} luma levels: {peaks}'
