"""Regression guards for the native-player GLB export."""

import base64
import sys
import subprocess
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from export_player_profiles import PlayerDocument, brow_rgba, decode_bake, fitted_chart


class PlayerProfileExport(unittest.TestCase):
    def test_brow_map_preserves_linear_fibre_tones_and_webgl_coverage_in_gltf(self):
        native = bytes([0, 14, 128, 196, 255, 8, 64, 237])
        result = brow_rgba({"width": 2, "height": 2, "rg": base64.b64encode(native)})
        np.testing.assert_array_equal(result[:, :, 0], [[255, 137], [0, 188]])
        np.testing.assert_array_equal(result[:, :, 1], result[:, :, 0])
        np.testing.assert_array_equal(result[:, :, 2], result[:, :, 0])
        np.testing.assert_array_equal(result[:, :, 3], [[8, 237], [14, 196]])

    def test_glb_bake_flips_the_readback_and_extrudes_nearest_covered_texels(self):
        data = np.zeros((3, 3, 4), dtype=np.uint8)
        data[0, 1] = [10, 20, 30, 97]
        data[2, 1] = [246, 198, 52, 230]
        atlas = decode_bake({"size": 3, "rgba": base64.b64encode(data.tobytes()).decode()})
        np.testing.assert_array_equal(atlas[0], [[246, 198, 52, 230]] * 3)
        np.testing.assert_array_equal(atlas[2], [[10, 20, 30, 97]] * 3)
        cutout = decode_bake({'size': 3, 'rgba': base64.b64encode(data.tobytes()).decode()}, keep_coverage=True)
        np.testing.assert_array_equal(cutout[:, :, :4], atlas)
        np.testing.assert_array_equal(cutout[:, :, 4], [[0, 255, 0], [0, 0, 0], [0, 255, 0]])
        with self.assertRaisesRegex(ValueError, "no covered pixels"):
            decode_bake({"size": 1, "rgba": base64.b64encode(bytes(4)).decode()})

    def test_fitted_charts_bind_to_source_and_cover_every_noncollapsed_face(self):
        root = Path(__file__).resolve().parents[1]
        js = "global.DC={};require(process.argv[1]);process.stdout.write(Buffer.from(DC.HeroAsset.parts.find(p=>p.name===process.argv[2]).data,'base64'));"
        for name in ('jacket', 'pants'):
            source = subprocess.check_output(['node', '-e', js, str(root/'src/hero-asset.js'), name])
            part = {'name':name, 'vertices':len(source)//24}
            with self.assertRaisesRegex(ValueError, 'Regenerate'):
                fitted_chart(part, source[:-1])
            coords = np.frombuffer(base64.b64decode(fitted_chart(part, source)), '<u2').reshape(-1,3,2).astype('i8')
            pos = np.frombuffer(source, '<i2').reshape(-1,3,12)[:,:,:3].astype('i8')
            area = np.cross(pos[:,1]-pos[:,0], pos[:,2]-pos[:,0])
            ab, ac = coords[:,1]-coords[:,0], coords[:,2]-coords[:,0]
            np.testing.assert_array_equal(np.any(area != 0, axis=1), ab[:,0]*ac[:,1] != ab[:,1]*ac[:,0])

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
