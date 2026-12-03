"""Compare both resident GLBs to the embedded pigment sampled by the street renderer."""
import argparse
import base64
import io
from pathlib import Path
import sys

import numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from export_market_resident import image, module_data
from skinned_glb import read_glb, rgb_image


def accessor(doc, raw, idx):
    acc = doc["accessors"][idx]
    view = doc["bufferViews"][acc["bufferView"]]
    dtype = np.dtype({5123: "<u2", 5125: "<u4", 5126: "<f4"}[acc["componentType"]])
    n = {"SCALAR": 1, "VEC2": 2}[acc["type"]]
    return np.ndarray((acc["count"], n), dtype, buffer=raw,
                      offset=view.get("byteOffset", 0) + acc.get("byteOffset", 0),
                      strides=(view.get("byteStride", n * dtype.itemsize), dtype.itemsize))


def embedded_image(doc, raw, texture_info):
    texture = doc["textures"][texture_info["index"]]
    view = doc["bufferViews"][doc["images"][texture["source"]]["bufferView"]]
    start = view.get("byteOffset", 0)
    return rgb_image(raw[start:start + view["byteLength"]])


def verify_response(doc, raw, material, maps, eyes, sheet):
    normal = image(maps["normal"]).copy()
    normal[:, :, 1] = 255 - normal[:, :, 1]
    orm = image(maps["orm"])
    baked_normal = embedded_image(doc, raw, material["normalTexture"])
    baked_orm = embedded_image(doc, raw, material["pbrMetallicRoughness"]["metallicRoughnessTexture"])
    size, extent = eyes["sourceSize"], eyes["extent"]
    alpha4k = np.zeros((size, size), dtype=np.uint8)
    across = sheet.shape[1] // extent
    for i, (x, y) in enumerate(eyes["origins"]):
        u, v = i % across * extent, i // across * extent
        alpha4k[y:y + extent, x:x + extent] = sheet[v:v + extent, u:u + extent, 3]
    h, w = normal.shape[:2]
    coverage = alpha4k.reshape(h, size // h, w, size // w).mean(axis=(1, 3)) / 255
    mask = coverage > 0
    np.testing.assert_array_equal(baked_normal[~mask], normal[~mask])
    np.testing.assert_array_equal(baked_orm[~mask], orm[~mask])
    np.testing.assert_array_equal(baked_orm[:, :, [0, 2]], orm[:, :, [0, 2]])

    n = normal[mask] / 127.5 - 1
    n[:, :2] *= (1 - (1 - eyes["normalSlope"]) * coverage[mask, None])
    n /= np.linalg.norm(n, axis=1, keepdims=True)
    np.testing.assert_allclose(baked_normal[mask] / 127.5 - 1, n, rtol=0, atol=.5 / 127.5 + 1e-8)
    base_rough = orm[:, :, 1][mask] / 255
    rough = (1 - coverage[mask]) * base_rough + coverage[mask] * np.maximum(base_rough, eyes["roughnessFloor"])
    np.testing.assert_allclose(baked_orm[:, :, 1][mask] / 255, rough, rtol=0, atol=.5 / 255 + 1e-8)
    return int(mask.sum())


def verify(glb, body, eyes, sheet, maps):
    doc, raw = read_glb(glb)
    primitive = doc["meshes"][0]["primitives"][0]
    material = doc["materials"][primitive["material"]]
    response_texels = verify_response(doc, raw, material, maps, eyes, sheet)
    color = material["pbrMetallicRoughness"]["baseColorTexture"]
    label = "TEXCOORD_" + str(color.get("texCoord", 0))
    atlas = embedded_image(doc, raw, color)
    h, w = atlas.shape[:2]
    ids = accessor(doc, raw, primitive["indices"]).reshape(-1, 3)
    uv = accessor(doc, raw, primitive["attributes"]["TEXCOORD_0"])[ids].astype(float)
    packed = accessor(doc, raw, primitive["attributes"][label])[ids] * [w, h]
    source_size = eyes["sourceSize"]
    old_offset = packed - uv * body.shape[0]
    fine_offset = packed - uv * source_size
    coarse = np.ptp(old_offset, axis=1).max(axis=1) < .001
    fine = np.ptp(fine_offset, axis=1).max(axis=1) < .001
    if not np.all(coarse | fine):
        raise AssertionError("One triangle changes texel density between corners")
    base_offsets = np.unique(np.rint(old_offset[coarse, 0]).astype(int), axis=0)
    if len(base_offsets) != 1:
        raise AssertionError("Original body colour has multiple chart origins")
    bx, by = base_offsets[0]
    height, width = body.shape[:2]
    np.testing.assert_array_equal(atlas[by:by + height, bx:bx + width], body)

    donor = uv * source_size
    verified = 0
    for i, origin in enumerate(eyes["origins"]):
        extent = eyes["extent"]
        across = sheet.shape[1] // extent
        left, top = i % across * extent, i // across * extent
        rgba = sheet[top:top + extent, left:left + extent]
        yy, xx = np.nonzero(rgba[:, :, 3])
        coords = np.column_stack((xx, yy)) + origin
        # Any triangle that could sample a nontransparent texel, including those that
        # reach it only with an edge or in their interior, must have fourfold UV density.
        # The scene actually uses all three charts in both levels of detail.
        overlaps = ((donor.max(axis=1) >= coords.min(axis=0) - .5) &
                    (donor.min(axis=1) <= coords.max(axis=0) + 1.5)).all(axis=1)
        if not overlaps.any() or not fine[overlaps].all():
            raise AssertionError("Orbital pigment does not reach all intersecting triangles")
        offsets = np.unique(np.rint(fine_offset[overlaps, 0]).astype(int), axis=0)
        if len(offsets) != 1:
            raise AssertionError("Orbital chart boundaries split inside the correction")
        dest = coords + offsets[0]
        if np.any(dest < 0) or np.any(dest >= [w, h]):
            raise AssertionError("UV points outside the embedded orbital texture")
        # Native material composition takes place in sRGB, before lighting. Sample
        # the original 1K donor independently at every nontransparent 4K texel centre.
        source_points = (coords[:, ::-1].T + .5) * body.shape[0] / source_size - .5
        base = np.column_stack([map_coordinates(channel.astype(float), source_points,
                                               order=1, mode="nearest", prefilter=False)
                                for channel in body.transpose(2, 0, 1)])
        pixels = rgba[yy, xx]
        alpha = pixels[:, 3:4] / 255
        expected = np.rint(base * (1 - alpha) + pixels[:, :3] * alpha)
        np.testing.assert_allclose(atlas[dest[:, 1], dest[:, 0]], expected, rtol=0, atol=1)
        verified += len(pixels)
    print(f"{glb.name}: {verified} orbital pigment texels, {response_texels} normal/roughness texels, "
          f"original {width}×{height} body pigment unchanged")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    output = parser.parse_args().output
    maps = module_data("player-outfit-materials.js", "DC.PlayerOutfitMaps=Object.freeze(", ");")
    eyes = module_data("market-ped-eyes.js", "DC.MarketPedEyes=Object.freeze(", ");")
    with Image.open(io.BytesIO(base64.b64decode(eyes["color"].split(",", 1)[1]))) as picture:
        sheet = np.asarray(picture.convert("RGBA"))
    body = image(maps["color"])
    for lod in range(2):
        verify(output / f"lod{lod}/residente-mercado-lod{lod}.glb", body, eyes, sheet, maps)
