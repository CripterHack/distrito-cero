"""The portable fitted garments must match their native vertex arrays corner for corner."""
import base64
import hashlib
from pathlib import Path
import sys
import unittest

import numpy as np
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools" / "qa"))
from character_benchmark import FIX
from check_export_groom_volume import CONTROL
from qa_support import launch_options


class FittedClothExport(unittest.TestCase):
    def test_jacket_and_pants_keep_the_native_fold_stream(self):
        html = (ROOT / "index.html").read_text()
        reader = (ROOT / "tools/qa/player_profile_buffers.js").read_text()
        with sync_playwright() as pw, pw.chromium.launch(**launch_options()) as browser:
            page = browser.new_page(viewport={"width": 384, "height": 384})
            page.set_content(html.replace("<script>", "<script>" + FIX, 1), timeout=240000)
            page.wait_for_function("!!window.DC_APP", timeout=240000)
            profile = page.evaluate(reader, {"preset": "aurora", "outfit": 1})
            donor = profile["fittedRelief"]
            self.assertEqual(donor["source"], "assets/higgsfield-20261125/character-walk.glb")
            self.assertEqual(hashlib.sha256((ROOT / donor["source"]).read_bytes()).hexdigest(), donor["sourceSha256"])
            garments = {p["name"]: p for p in profile["drawn"] if p["material"] in (31, 32)}
            self.assertEqual(set(garments), {"jacket", "pants"})
            for name, part in garments.items():
                with self.subTest(name=name):
                    key = part["key"]
                    actual = base64.b64decode(page.evaluate("k => readProfilePart(k)", key))
                    native = base64.b64decode(page.evaluate(CONTROL, [key, "native", 11]))
                    omitted = base64.b64decode(page.evaluate(CONTROL, [key, "missing", 11]))
                    self.assertTrue(actual == native, "Exported vertex data differs from the native " + name)
                    reference = np.frombuffer(native, "<f4").reshape(part["vertices"], 16)
                    no_folds = np.frombuffer(omitted, "<f4").reshape(part["vertices"], 16)
                    distances = np.linalg.norm(reference[:, :3] - no_folds[:, :3], axis=1)
                    self.assertGreater(distances.max(), .001, "The missing-stream control had no measurable effect")


if __name__ == "__main__":
    unittest.main()
