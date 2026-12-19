"""Regression guards for the native-player GLB export."""

import base64
import io
import sys
import subprocess
import unittest
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from export_player_profiles import PlayerDocument, brow_rgba, decode_bake, fitted_chart, hand_albedo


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

    def test_filtered_groom_preserves_subpixel_coverage_independently_of_roughness(self):
        data = np.array([[[20, 22, 24, 147], [23, 25, 27, 148]],
                         [[25, 27, 29, 149], [29, 31, 33, 150]]], np.uint8)
        coverage = np.array([[0, 78], [186, 255]], np.uint8)
        encoded = {'size': 2, 'rgba': base64.b64encode(data),
                   'coverage': base64.b64encode(coverage)}
        atlas = decode_bake(encoded, keep_coverage=True)
        np.testing.assert_array_equal(atlas[:, :, :4], data[::-1])
        np.testing.assert_array_equal(atlas[:, :, 4], coverage[::-1])

    def test_directional_gltf_hair_rotates_texels_and_uvs_together(self):
        writer = PlayerDocument.__new__(PlayerDocument)
        writer.doc = {"bufferViews": [], "accessors": [], "materials": [], "images": [],
                      "textures": [], "meshes": [], "nodes": [], "scenes": [{"nodes": []}]}
        writer.binary = bytearray()
        writer.cached_textures = {}
        writer.groom_sampler = 1
        rows = np.zeros((3, 16), dtype="<f4")
        rows[:, :2] = [[0,0], [1,0], [0,1]]
        rows[:, 5] = 1
        rows[:, 6:8] = rows[:, :2]
        rows[:, 12] = 1
        # Already in the vertically flipped glTF image convention.
        baked = np.arange(2 * 2 * 5, dtype=np.uint8).reshape(2, 2, 5)
        part = {"name": "locks", "material": 46, "color": [.14,.1,.02], "vertices": 3, "key": "locks"}
        writer.add(part, rows.tobytes(), None, baked)
        prim = writer.doc["meshes"][0]["primitives"][0]
        def view(index):
            spec = writer.doc["bufferViews"][index]
            start = spec.get("byteOffset", 0)
            return bytes(writer.binary[start:start + spec["byteLength"]])
        def attribute(name, width):
            index = prim["attributes"][name]
            return np.frombuffer(view(writer.doc["accessors"][index]["bufferView"]), "<f4").reshape(-1, width)
        # Native longitude is transverse (x in this triangle); glTF U follows growth (y).
        positions = attribute("POSITION", 3)
        np.testing.assert_array_equal(attribute("TEXCOORD_0", 2), positions[:, [1, 0]])
        mat = writer.doc["materials"][0]
        self.assertEqual(mat["alphaMode"], "MASK")
        self.assertTrue(mat["doubleSided"])
        pbr = mat["pbrMetallicRoughness"]
        def texture(info):
            tex = writer.doc["textures"][info["index"]]
            self.assertEqual(tex["sampler"], writer.groom_sampler)
            data = view(writer.doc["images"][tex["source"]]["bufferView"])
            return np.asarray(Image.open(io.BytesIO(data)))
        colour = texture(pbr["baseColorTexture"])
        roughness = texture(pbr["metallicRoughnessTexture"])[:, :, 1]
        # Original top-left (native u=0, v=1) is rotated to top-right of both images.
        for y in range(2):
            for x in range(2):
                np.testing.assert_array_equal(colour[x, 1-y], baked[y, x, [0, 1, 2, 4]])
                self.assertEqual(roughness[x, 1-y], baked[y, x, 3])
        self.assertGreater(mat["extensions"]["KHR_materials_anisotropy"]["anisotropyStrength"], 0)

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


class HandDetail(unittest.TestCase):
    def test_neutral_gain_preserves_profile_tint_over_the_wrist(self):
        texels = np.asarray(Image.open(ROOT / "assets/hand-detail/pigment.png"))
        self.assertEqual(texels.shape, (400, 416))
        self.assertTrue((texels[[0, -1], :] == 128).all())
        self.assertTrue((texels[:, [0, -1]] == 128).all())
        for tint in ([.52, .31, .18], [.125, .063, .031]):
            baked = hand_albedo(texels, tint)
            x = baked / 255
            linear = np.where(x <= .04045, x / 12.92, ((x + .055) / 1.055)**2.4)
            expected = np.array(tint) * (1 + (texels[..., None].astype(float) - 128) / 256)
            np.testing.assert_allclose(linear, expected, atol=.004)

    def test_only_textured_skin_has_a_second_uv_set_and_clamped_sampler(self):
        for use_map in (False, True):
            writer = PlayerDocument.__new__(PlayerDocument)
            writer.doc = {"bufferViews": [], "accessors": [], "materials": [], "images": [],
                          "textures": [], "meshes": [], "nodes": [], "scenes": [{"nodes": []}],
                          "samplers": [{"wrapS": 10497, "wrapT": 33071}]}
            writer.binary = bytearray()
            writer.cached_textures = {}
            rows = np.zeros((3, 16), dtype="<f4")
            rows[:, :2] = [[0, 0], [1, 0], [0, 1]]
            rows[:, 5] = rows[:, 12] = 1
            rows[:, 6:8] = [[.64, .122], [.63, .125], [.75, .82]]
            part = {"name": "skin", "key": "hero_skin", "vertices": 3, "material": 30,
                    "color": [.34, .25, .19]}
            texels = np.asarray(Image.open(ROOT / "assets/hand-detail/pigment.png"))
            baked = hand_albedo(texels, part["color"]) if use_map else None
            writer.add(part, rows.tobytes(), None, baked)
            doc = writer.doc
            attrs = doc["meshes"][0]["primitives"][0]["attributes"]
            pbr = doc["materials"][0]["pbrMetallicRoughness"]

            def read(index):
                view = doc["bufferViews"][index]
                start = view.get("byteOffset", 0)
                return writer.binary[start:start + view["byteLength"]]

            def uv(index):
                acc = doc["accessors"][attrs["TEXCOORD_" + str(index)]]
                return np.frombuffer(read(acc["bufferView"]), "<f4").reshape(-1, 2)

            original = rows[[0, 2, 1], 6:8].copy()
            original[:, 1] = 1 - original[:, 1]
            np.testing.assert_array_equal(uv(0), original)
            self.assertEqual("TEXCOORD_1" in attrs, use_map)
            self.assertEqual("baseColorTexture" in pbr, use_map)
            if use_map:
                expected = (original * 2048 - [1158, 1636]) / [416, 400]
                np.testing.assert_allclose(uv(1), expected, atol=1e-6)
                ref = pbr["baseColorTexture"]
                self.assertEqual(ref["texCoord"], 1)
                tex = doc["textures"][ref["index"]]
                sampler = doc["samplers"][tex["sampler"]]
                self.assertEqual((sampler["wrapS"], sampler["wrapT"]), (33071, 33071))
                self.assertEqual(doc["samplers"][0]["wrapS"], 10497)
                raw = read(doc["images"][tex["source"]]["bufferView"])
                np.testing.assert_array_equal(np.array(Image.open(io.BytesIO(raw))), baked)


if __name__ == "__main__":
    unittest.main()
