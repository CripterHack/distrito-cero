"""Exercise the shipped resident's high-resolution orbital pigment and its guard bands."""
import base64
import hashlib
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
    @classmethod
    def setUpClass(cls):
        cls.maps = bake(SOURCE)
        cls.rgba = np.asarray(Image.open(io.BytesIO(base64.b64decode(cls.maps['color'].split(',')[1]))))

    def test_donor_rebuild_and_guard_bands(self):
        maps = self.maps
        self.assertEqual((ROOT / 'src/market-ped-eyes.js').read_text(), module_text(maps))
        self.assertEqual(len(maps['origins']), 3)
        self.assertEqual(maps['extent'], 256)
        rgba = self.rgba
        self.assertEqual(rgba.shape, (512, 512, 4))
        for i in range(3):
            x, y = i % 2 * 256, i // 2 * 256
            tile = rgba[y:y+256,x:x+256,3]
            self.assertTrue(np.any(tile == 255))
            self.assertGreater(np.sum(tile != 0), 2000)
            self.assertFalse(np.any(tile[:4]) or np.any(tile[-4:]) or np.any(tile[:,:4]) or np.any(tile[:,-4:]))
        # Concatenate the top half, then its lower-left neighbour, exactly as
        # they were shipped before the spare quadrant first carried gaze data.
        neutral = hashlib.sha256(rgba[:256].tobytes() + rgba[256:,:256].tobytes())
        self.assertEqual(neutral.hexdigest(), 'c8dcf635fb09e466a2d547d1abaa6a506c7a276f27d357df01e7331a15f33287')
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

    def test_front_charts_preserve_each_iris_and_stop_at_the_lids(self):
        gaze, rgba = self.maps['gaze'], self.rgba
        self.assertEqual(len(gaze['origins']), 2)
        width, height = gaze['patchSize']
        reference = (
            ([47,28,18], [37,22,10]),     # X negative: iris and its darker medial border
            ([37,20,10], [141,129,123]),  # X positive: iris and brighter sclera
        )
        # The fourth quadrant cannot affect the adjacent cells, including the
        # largest mip used in the street. The bottom edge borders a fallback map.
        self.assertFalse(rgba[256:320,256:].any())
        self.assertFalse(rgba[256:,256:320].any())
        self.assertFalse(rgba[-4:,256:].any())
        for (left, top), (iris, border) in zip(gaze['origins'], reference):
            patch = rgba[top:top+height,left:left+width]
            np.testing.assert_array_equal(patch[38,96,:3], iris)
            np.testing.assert_array_equal(patch[41,124,:3], border)
            alpha = patch[:,:,3]
            self.assertTrue(np.all((alpha == 0) | (alpha >= 128)))
            self.assertGreater(np.count_nonzero(alpha == 255), 100)
            self.assertTrue(np.any((alpha > 128) & (alpha < 255)))
            self.assertFalse(alpha[:18].any() or alpha[64:].any())
            self.assertEqual(alpha[45,26], 128)  # anchored corner, sampleable pigment
            self.assertEqual(alpha[45,168], 128)
            gain = np.clip((alpha.astype(float)-128)/127, 0, 1)
            mask_y, mask_x = np.nonzero(gain)
            offset = gaze['pixelsPerMetre'] * gaze['maxShift']
            self.assertEqual(offset, 10)
            for shift in (-offset, offset):
                # Even the largest shift preserves left-to-right sample order
                # after alpha quantization. A folded row would draw a second edge.
                source_x = np.arange(width) - shift*gain
                self.assertTrue(np.all(np.diff(source_x, axis=1) > 0))
                endpoints = source_x[mask_y,mask_x]
                for sample_x in (np.floor(endpoints), np.ceil(endpoints)):
                    self.assertTrue(np.all(alpha[mask_y,sample_x.astype(int)] >= 128))

if __name__ == '__main__': unittest.main()
