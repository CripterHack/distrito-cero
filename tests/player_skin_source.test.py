"""The native player's facial pigment must retain the authored HM08/Aksel features."""
import os
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'tools/qa'))
from player_skin_reference import measure


class PlayerSkinSource(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        maps = Path(os.environ.get('DC_TEST_SKIN_ATLAS', ROOT/'assets/native-face-atlas'))
        cls.regions = measure(maps)

    def test_color_of_nostrils_lips_and_cheeks_matches_original_skin(self):
        for name, values in self.regions.items():
            with self.subTest(region=name):
                self.assertEqual(values['sampleCount'], 56)
                self.assertLess(values['meanAbsoluteColorErrorRgb8'], 1.4)

    def test_nasal_relief_retains_original_orientation_after_reprojection(self):
        self.assertLess(self.regions['ala_nasal']['meanNormalAngleDeg'], 3.3)


if __name__ == '__main__':
    unittest.main()
