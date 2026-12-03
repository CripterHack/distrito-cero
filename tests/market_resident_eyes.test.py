"""Exercise the shipped resident's high-resolution orbital pigment and its guard bands."""
import base64
import io
from pathlib import Path
import sys
import unittest

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
from prepare_market_eyes import SOURCE, bake, module_text


class MarketEyes(unittest.TestCase):
    def test_donor_rebuild_and_guard_bands(self):
        maps = bake(SOURCE)
        self.assertEqual((ROOT / 'src/market-ped-eyes.js').read_text(), module_text(maps))
        self.assertEqual(len(maps['origins']), 3)
        self.assertEqual(maps['extent'], 256)
        rgba = np.asarray(Image.open(io.BytesIO(base64.b64decode(maps['color'].split(',')[1]))))
        self.assertEqual(rgba.shape, (512, 512, 4))
        for i in range(3):
            x, y = i % 2 * 256, i // 2 * 256
            tile = rgba[y:y+256,x:x+256,3]
            self.assertTrue(np.any(tile == 255))
            self.assertGreater(np.sum(tile != 0), 2000)
            self.assertFalse(np.any(tile[:4]) or np.any(tile[-4:]) or np.any(tile[:,:4]) or np.any(tile[:,-4:]))
        self.assertFalse(rgba[256:,256:,3].any())
        # Original 4K coordinates of front-projected landmarks. Iris/brow
        # preserve their pigment; the left sclera and lower lid lose cast shadow.
        def rgb(x, y):
            for i,(ox,oy) in enumerate(maps['origins']):
                if 0 <= x-ox < 256 and 0 <= y-oy < 256:
                    color = rgba[i//2*256+y-oy, i%2*256+x-ox]
                    self.assertEqual(color[3],255)
                    return color[:3]
            self.fail('Landmark outside source crops')
        np.testing.assert_array_equal(rgb(2783,3615),[55,38,28])
        np.testing.assert_array_equal(rgb(722,2447),[31,17,6])
        np.testing.assert_array_equal(rgb(839,675),[82,53,37])
        self.assertTrue(np.all(rgb(2783,3597)>np.array([86,76,64])+35))
        self.assertTrue(np.all(rgb(2761,3607)>np.array([106,68,45])+18))


if __name__ == '__main__': unittest.main()
