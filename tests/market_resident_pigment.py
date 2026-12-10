"""Compare both resident GLBs to the embedded pigment sampled by the street renderer."""
import argparse
import base64
import io
import hashlib
import json
from pathlib import Path
import sys

import numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from export_market_resident import gaze_delta, image, module_data
from skinned_glb import read_glb, rgb_image


def accessor(doc, raw, idx):
    acc = doc["accessors"][idx]
    view = doc["bufferViews"][acc["bufferView"]]
    dtype = np.dtype({5123: "<u2", 5125: "<u4", 5126: "<f4"}[acc["componentType"]])
    n = {"SCALAR": 1, "VEC2": 2, "VEC3": 3}[acc["type"]]
    return np.ndarray((acc["count"], n), dtype, buffer=raw,
                      offset=view.get("byteOffset", 0) + acc.get("byteOffset", 0),
                      strides=(view.get("byteStride", n * dtype.itemsize), dtype.itemsize))


def embedded_image(doc, raw, texture_info):
    texture = doc["textures"][texture_info["index"]]
    view = doc["bufferViews"][doc["images"][texture["source"]]["bufferView"]]
    start = view.get("byteOffset", 0)
    return rgb_image(raw[start:start + view["byteLength"]])


def verify_editable_gaze(sheet, gaze):
    # Sample the real sheet at level zero as an RGBA8 WebGL texture. Check both
    # signs on each original eye with an independent four-texel interpolation.
    rgba = sheet.astype(float)
    rgba[:, :, :3] = np.rint(rgba[:, :, :3] * rgba[:, :, 3:] / 255)
    def sample(pixel):
        xy = pixel - .5
        x, y = np.floor(xy).astype(int)
        u, v = xy - [x, y]
        texel = ((1-u)*(1-v)*rgba[y, x] + u*(1-v)*rgba[y, x+1] +
                 (1-u)*v*rgba[y+1, x] + u*v*rgba[y+1, x+1])
        return texel[:3] * 255 / max(texel[3], 1e-8), np.clip((texel[3]-128)/127, 0, 1)

    # Rasterization bakes level-zero sRGB into an 8-bit GLB base-color image.
    # Compare its unquantized calculation with WebGL's rounded premultiplication.
    linear = sheet.astype(float)
    linear[:, :, 3] /= 255
    linear[:, :, :3] *= linear[:, :, 3:]
    for eye, side in enumerate((-1, 1)):
        x, y = np.meshgrid(np.linspace(-.019, .019, 17), np.linspace(-.007, .007, 9))
        local = np.column_stack((x.ravel(), y.ravel()))
        samples = np.column_stack((local[:, 0] + side*gaze['centerX'], local[:, 1] + gaze['centerY'],
                                   np.full(len(local), .09)))
        uv = np.array(gaze['origins'][eye]) + np.array(gaze['patchSize'])/2 + local*[1,-1]*gaze['pixelsPerMetre']
        for pose in (-1, 0, 1):
            difference = gaze_delta(linear, gaze, samples, pose)
            expected = []
            for point in uv:
                neutral, mask = sample(point)
                shifted, _ = sample(point - [pose*gaze['maxShift']*gaze['pixelsPerMetre']*mask, 0])
                expected.append(shifted - neutral)
            np.testing.assert_allclose(difference, expected, rtol=0, atol=2)
            if pose:
                assert np.max(np.abs(difference)) > 15
            else:
                np.testing.assert_array_equal(difference, 0)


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
    orbital_mask = np.zeros((h, w), dtype=bool)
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
        orbital_mask[dest[:, 1], dest[:, 0]] = True
        verified += len(pixels)
    print(f"{glb.name}: {verified} orbital pigment texels, {response_texels} normal/roughness texels, "
          f"original {width}×{height} body pigment unchanged")
    return orbital_mask


def compare_poses(neutral_path, negative_path, positive_path, lod, orbital_mask):
    # The signed poses may change the PNG compression length. Compare each
    # addressed buffer view, not file offsets or the entire GLB header.
    filename = f"lod{lod}/residente-mercado-lod{lod}.glb"
    neutral_doc, neutral_raw = read_glb(neutral_path / filename)
    primitive = neutral_doc['meshes'][0]['primitives'][0]
    material = neutral_doc['materials'][primitive['material']]
    tex = material['pbrMetallicRoughness']['baseColorTexture']
    image_index = neutral_doc['textures'][tex['index']]['source']
    color_view = neutral_doc['images'][image_index]['bufferView']
    neutral = embedded_image(neutral_doc, neutral_raw, tex)
    def view_bytes(document, data, index):
        view = document['bufferViews'][index]
        offset = view.get('byteOffset', 0)
        return data[offset:offset + view['byteLength']]

    shifted = []
    for pose, path in ((-1, negative_path), (1, positive_path)):
        model = path / filename
        doc, raw = read_glb(model)
        assert doc['extras']['gaze']['pose'] == pose
        for key in ('nodes', 'meshes', 'accessors', 'animations', 'skins', 'materials', 'samplers', 'textures', 'images'):
            assert doc[key] == neutral_doc[key], (model, key)
        assert len(doc['bufferViews']) == len(neutral_doc['bufferViews'])
        for index in range(len(doc['bufferViews'])):
            if index != color_view:
                assert view_bytes(doc, raw, index) == view_bytes(neutral_doc, neutral_raw, index), (model, index)
        color = embedded_image(doc, raw, tex)
        changed = (color != neutral).any(axis=2)
        assert changed.any() and not changed[~orbital_mask].any()
        shifted.append(color)
        print(f"LOD{lod}, {pose:+d}: {changed.sum()} changed pigment texels, all other views identical")
    assert not np.array_equal(*shifted)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--negative", type=Path, help="Static gaze −1 exported by the same version")
    parser.add_argument("--positive", type=Path, help="Static gaze +1 exported by the same version")
    args = parser.parse_args()
    if (args.negative is None) != (args.positive is None):
        parser.error("both signed poses are required for comparison")
    output = args.output
    maps = module_data("player-outfit-materials.js", "DC.PlayerOutfitMaps=Object.freeze(", ");")
    eyes = module_data("market-ped-eyes.js", "DC.MarketPedEyes=Object.freeze(", ");")
    with Image.open(io.BytesIO(base64.b64decode(eyes["color"].split(",", 1)[1]))) as picture:
        sheet = np.asarray(picture.convert("RGBA"))
    # The fourth quadrant belongs to the two eye-space patches. The edit kit
    # must contain the exact sheet sampled by the game, including its alpha.
    source = json.loads((output / "mirada.json").read_text())
    raw = (output / source["image"]).read_bytes()
    assert raw == base64.b64decode(eyes["color"].split(",", 1)[1])
    assert hashlib.sha256(raw).hexdigest() == source["imageSha256"]
    assert source["donorSha256"] == eyes["sourceSha256"]
    assert source["gaze"] == eyes["gaze"]
    assert source["pose"] == 0
    verify_editable_gaze(sheet, eyes["gaze"])
    body = image(maps["color"])
    for lod in range(2):
        orbital = verify(output / f"lod{lod}/residente-mercado-lod{lod}.glb", body, eyes, sheet, maps)
        if args.negative is not None:
            compare_poses(output, args.negative, args.positive, lod, orbital)
