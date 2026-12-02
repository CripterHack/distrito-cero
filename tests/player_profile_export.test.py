"""Regression guards for the native-player GLB export."""

import base64
import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from export_player_profiles import PlayerDocument, decode_bake


class PlayerProfileExport(unittest.TestCase):
    def test_glb_bake_flips_the_readback_and_extrudes_nearest_covered_texels(self):
        data = np.zeros((3, 3, 4), dtype=np.uint8)
        data[0, 1] = [10, 20, 30, 97]
        data[2, 1] = [246, 198, 52, 230]
        atlas = decode_bake({"size": 3, "rgba": base64.b64encode(data.tobytes()).decode()})
        np.testing.assert_array_equal(atlas[0], [[246, 198, 52, 230]] * 3)
        np.testing.assert_array_equal(atlas[2], [[10, 20, 30, 97]] * 3)
        with self.assertRaisesRegex(ValueError, "no covered pixels"):
            decode_bake({"size": 1, "rgba": base64.b64encode(bytes(4)).decode()})

    def test_normal_mapped_clothes_only_drop_collapses_with_identical_skin_influences(self):
        writer = PlayerDocument.__new__(PlayerDocument)
        writer.binary = bytearray()
        writer.doc = {
            "bufferViews": [],
            "accessors": [],
            "meshes": [],
            "nodes": [],
            "scenes": [{"nodes": []}],
        }
        writer.material = lambda *args: 0
        # Triangle B has a UV seam between coincident corners. Triangle C has the same bind silhouette
        # but two different joint weights, so it must survive for poses that separate those corners.
        rows = np.zeros((9, 16), dtype="<f4")
        rows[:, 5] = 1
        rows[:, 12] = 1
        rows[:, :2] = [[0, 0], [1, 0], [0, 1], [1, 0], [0, 1], [0, 1], [1, 0], [0, 1], [0, 1]]
        rows[:, 6:8] = np.tile([[0, 0], [1, 0], [1, 1]], (3, 1))
        rows[8, 8] = 1
        part = {"key": "shirt", "material": 55, "name": "Camiseta", "vertices": len(rows)}
        writer.add(part, rows.tobytes(), None, None)
        primitive = writer.doc["meshes"][0]["primitives"][0]
        self.assertEqual(part["omittedCollapsedTriangles"], 1)
        self.assertEqual(writer.doc["accessors"][primitive["indices"]]["count"], 6)
        self.assertEqual(
            set(primitive["attributes"]), {"POSITION", "NORMAL", "TEXCOORD_0", "JOINTS_0", "WEIGHTS_0"}
        )


if __name__ == "__main__":
    unittest.main()
