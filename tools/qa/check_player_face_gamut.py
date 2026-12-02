"""Compare the edited Aurora GLB with its clipped predecessor and the game's pigment before quantization."""

import argparse
import json
import sys
from pathlib import Path
import numpy as np
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from export_player_profiles import FIX, decode_bake, launch_options
from skinned_glb import read_glb, rgb_image


def face_image(path):
    doc, binary = read_glb(path)
    material = next(m for m in doc["materials"] if m["name"] == "face")
    texture = material["pbrMetallicRoughness"]["baseColorTexture"]["index"]
    face = doc["images"][doc["textures"][texture]["source"]]["bufferView"]
    # Updating one PNG may shift every subsequent buffer view. Compare their bytes and metadata separately.
    blocks = []
    for i, view in enumerate(doc["bufferViews"]):
        offset = view.pop("byteOffset", 0)
        blocks.append(binary[offset : offset + view["byteLength"]])
        if i == face:
            view.pop("byteLength")
    doc["buffers"][0].pop("byteLength")
    image = rgb_image(blocks[face])
    blocks[face] = None
    return doc, blocks, image


def linear(rgb):
    s = rgb / 255
    return np.where(s <= 0.04045, s / 12.92, ((s + 0.055) / 1.055) ** 2.4)


def native_reference(html):
    stage = (ROOT / "tools/qa/player_profile_buffers.js").read_text()
    hook = "normalOutput+faceOutput+'vec3 srgb="
    assert stage.count(hook) == 1, "Update the UV probe for the current authoring shader"
    # Capture the native fragment's pigment at half exposure to measure its values above one on RGBA8.
    stage = stage.replace(hook, "normalOutput+'base*=.5;vec3 srgb=")
    with sync_playwright() as pw, pw.chromium.launch(**launch_options()) as browser:
        page = browser.new_page(viewport={"width": 384, "height": 384})
        page.set_content(html.read_text().replace("<script>", "<script>" + FIX, 1), timeout=180000)
        page.wait_for_function("!!window.DC_APP", timeout=180000)
        profile = page.evaluate(stage, {"preset": "aurora", "outfit": 1})
        key = next(p["key"] for p in profile["drawn"] if p["name"] == "face")
        page.evaluate("k=>readProfilePart(k).length", key)
        pixels = decode_bake(page.evaluate("k=>readProfileColor(k)", key))
    return 2 * linear(pixels[:, :, :3])


def check(before, after, html):
    control = "nomada-urbano.glb"
    assert (before / control).read_bytes() == (after / control).read_bytes(), "Nómada changed"
    name = "aurora-entallado.glb"
    previous, old_blocks, old = face_image(before / name)
    revised, new_blocks, new = face_image(after / name)
    assert (
        previous == revised and old_blocks == new_blocks
    ), "Unexpected change beyond Aurora's face pigment"
    reference = native_reference(html)
    maxima = reference.max(axis=2)
    low = maxima < 0.89  # Allow one code value of measurement uncertainty around the .90 shoulder.
    high = maxima > 1.01
    assert low.any() and high.any()
    np.testing.assert_array_equal(old[low], new[low])

    def error(pigment):
        x = pigment[high]
        source = reference[high]
        return float(
            np.mean(abs(x / x.sum(axis=1, keepdims=True) - source / source.sum(axis=1, keepdims=True)))
        )

    old_error, new_error = error(linear(old)), error(linear(new))
    assert (old == 255).any() and new.max() < 255, "Saturated pigment"
    assert new_error < old_error * 0.25, "The range fit did not preserve the native chromaticity"
    return {
        "oldClippedRedFraction": float((old[:, :, 0] == 255).mean()),
        "newClippedRedFraction": float((new[:, :, 0] == 255).mean()),
        "oldHighlightChromaticityMAE": old_error,
        "newHighlightChromaticityMAE": new_error,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("before", "after", "html"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(check(args.before, args.after, args.html), indent=2))
