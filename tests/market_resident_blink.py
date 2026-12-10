"""Check the exported eyelid poses, including gaze occlusion on both resident meshes."""
import argparse
import json
from pathlib import Path

import numpy as np
from scipy.ndimage import map_coordinates, median_filter

from market_resident_pigment import accessor, embedded_image, image, module_data, read_glb, verify
from export_market_resident import orbital_sheet
from prepare_market_eyes import frontal_uv


def view_bytes(doc, raw, index):
    view = doc["bufferViews"][index]
    start = view.get("byteOffset", 0)
    return raw[start:start + view["byteLength"]]


def check_lid_seam(doc, raw, color):
    # Reproject the editable LOD into the registered 4,000 px/m Blender camera.
    # The original UV boundary traverses the exposed upper lid diagonally.
    prim = doc["meshes"][0]["primitives"][0]
    attrs = prim["attributes"]
    position = accessor(doc, raw, attrs["POSITION"])
    faces = accessor(doc, raw, prim["indices"]).reshape(-1, 3)
    uv = accessor(doc, raw, attrs["TEXCOORD_1"])
    left, top, width, height = 402, 53, 55, 32
    xy = position[:, :2] * [4000, -4000] + [269.5-left, 1.716*4000+79.5-top]
    box = xy[faces]
    relevant = ((box.max(axis=1) >= 0) & (box.min(axis=1) < [width, height])).all(axis=1)
    _, tex = frontal_uv(position, uv, faces[relevant], xy, width, height)
    coords = (tex * color.shape[1::-1] - .5).transpose(2, 0, 1)[::-1]
    luma = map_coordinates(color @ [.2126, .7152, .0722], coords, order=1, prefilter=False)
    # A narrow dark line has a local median well above its own pigment. The
    # original unfilled UV gutter dropped by over 40 levels on this route.
    deficit = median_filter(luma, size=5) - luma
    x = np.arange(405, 454)
    y = np.rint(57 + (x-405)*.405).astype(int)
    worst = max(deficit[y-top+dy, x-left].max() for dy in (-1, 0, 1))
    assert worst < 10, f"UV seam crosses the closed upper lid ({worst:.1f}/255)"


def check_level(paths, lod, maps, eyes, sheet):
    filename = f"lod{lod}/residente-mercado-lod{lod}.glb"
    reference, raw = read_glb(paths[0] / filename)
    body = reference["materials"][0]["pbrMetallicRoughness"]["baseColorTexture"]
    color_view = reference["images"][reference["textures"][body["index"]]["source"]]["bufferView"]
    aperture_charts = verify(paths[0] / filename, image(maps["color"]), eyes, sheet, maps)
    neutral = embedded_image(reference, raw, body)

    colors = []
    for path, blink, gaze in zip(paths, (0, .5, 1, 0, 0, 1, 1), (0, 0, 0, -1, 1, -1, 1), strict=True):
        doc, data = read_glb(path / filename)
        metadata = json.loads((path / "mirada.json").read_text())
        assert metadata["blink"] == eyes["blink"] and metadata["blinkPose"] == blink
        assert doc["extras"]["blink"]["pose"] == blink and doc["extras"]["gaze"]["pose"] == gaze
        for key in ("nodes", "skins", "animations", "meshes", "accessors", "textures", "images", "materials", "samplers"):
            assert doc[key] == reference[key], (path, key)
        assert len(doc["bufferViews"]) == len(reference["bufferViews"])
        for idx in range(len(doc["bufferViews"])):
            if idx != color_view:
                assert view_bytes(doc, data, idx) == view_bytes(reference, raw, idx), (path, idx)
        color = embedded_image(doc, data, body)
        changed = np.any(color != neutral, axis=2)
        assert not np.any(changed & ~aperture_charts), (path, "pigment outside the donor's orbital charts")
        colors.append(color)

    opened, half, closed, left, right, closed_left, closed_right = colors
    for a, b in ((opened, half), (half, closed), (left, right)):
        assert np.count_nonzero(np.any(a != b, axis=2)) > 0
    # A fully covered iris must not reveal which way the resident is looking.
    np.testing.assert_array_equal(closed_left, closed)
    np.testing.assert_array_equal(closed_right, closed)
    check_lid_seam(reference, raw, closed)
    print(f"LOD {lod}: open, half and closed pigment are distinct. The fully closed lid occludes both signed gazes.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("poses", nargs=7, type=Path,
                        help="Open, half, closed, open negative/positive, then closed negative/positive")
    args = parser.parse_args()
    maps = module_data("player-outfit-materials.js", "DC.PlayerOutfitMaps=Object.freeze(", ");")
    eyes = module_data("market-ped-eyes.js", "DC.MarketPedEyes=Object.freeze(", ");")
    for lod in range(2):
        check_level(args.poses, lod, maps, eyes, orbital_sheet(eyes))
