"""Compare actual material samples at LOD0 triangle centres against the resident's 4K glTF maps."""

import argparse
import base64
import io
import json
import struct
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]


def data_image(uri):
    return rgb(base64.b64decode(uri.split(",", 1)[1]))


def rgb(data):
    with Image.open(io.BytesIO(data)) as im:
        return np.array(im.convert("RGB"))


def sample(image, x, y):
    """Bilinear sampling in top-down pixel indices with a clamped image edge."""
    x = np.clip(x, 0, image.shape[1] - 1)
    y = np.clip(y, 0, image.shape[0] - 1)
    x0, y0 = x.astype(int), y.astype(int)
    x1, y1 = np.minimum(x0 + 1, image.shape[1] - 1), np.minimum(y0 + 1, image.shape[0] - 1)
    u, v = (x - x0)[:, None], (y - y0)[:, None]
    return (
        (1 - u) * (1 - v) * image[y0, x0]
        + u * (1 - v) * image[y0, x1]
        + (1 - u) * v * image[y1, x0]
        + u * v * image[y1, x1]
    ) / 255


def linear(x):
    return np.where(x <= 0.04045, x / 12.92, ((x + 0.055) / 1.055) ** 2.4)


def normals(x, reflected):
    n = x * 2 - 1
    if reflected:
        n[:, 1] *= -1
    return n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-8)


def compare():
    street = json.loads(
        (ROOT / "src/market-ped-data.js").read_text().split("DC.MarketPedData=")[1].removesuffix(";\n")
    )
    shared = json.loads(
        (ROOT / "src/player-outfit-materials.js")
        .read_text()
        .split("Object.freeze(")[1]
        .removesuffix(");\n")
    )
    dtype = np.dtype([("p", "<f4", 3), ("n", "<i2", 3), ("uv", "<f4", 2), ("j", "u1", 4), ("w", "u1", 4)])
    rows = np.frombuffer(base64.b64decode(street["vertices"]), dtype=dtype)
    tri = np.frombuffer(base64.b64decode(street["levels"][0]["indices"]), dtype="<u2").reshape(-1, 3)
    tri = tri[(rows["uv"][tri][:, :, 1] > 23.5 / 503).all(axis=1)]
    x, y, z = rows["p"][tri].mean(axis=1).T
    u, packed = rows["uv"][tri].astype(float).mean(axis=1).T
    src_v = (1 - packed) * 503 / 475
    regions = {
        "cara": (y > 1.62) & (y < 1.79) & (abs(x) < 0.08) & (z > 0.035),
        "chaqueta": (y > 1.08) & (y < 1.42) & (abs(x) < 0.17),
        "vaquero": (y > 0.26) & (y < 0.83),
        "calzado": y < 0.14,
    }
    metrics = {key: {"triangles": int(mask.sum())} for key, mask in regions.items()}
    atlas = data_image(street["atlas"])
    blob = (ROOT / street["source"]).read_bytes()
    end = 20 + struct.unpack_from("<I", blob, 12)[0]
    model = json.loads(blob[20:end])
    material = model["materials"][model["meshes"][0]["primitives"][0]["material"]]
    pbr = material["pbrMetallicRoughness"]
    refs = [pbr["baseColorTexture"], pbr["metallicRoughnessTexture"], material["normalTexture"]]
    for tile, (kind, ref) in enumerate(zip(("color", "orm", "normal"), refs)):
        image = model["images"][model["textures"][ref["index"]]["source"]]
        view = model["bufferViews"][image["bufferView"]]
        start = end + 8 + view.get("byteOffset", 0)
        src = rgb(blob[start : start + view["byteLength"]])
        if src.shape != (4096, 4096, 3):
            raise ValueError("Unexpected source map")
        ref = sample(src, u * 4096 - 0.5, src_v * 4096 - 0.5)
        old = sample(atlas, 4 + u * 503, (2 - tile) * 512 + 507 - packed * 503)
        new = sample(data_image(shared[kind]), u * 1024 - 0.5, src_v * 1024 - 0.5)
        if kind == "normal":
            ref = normals(ref, False)

            def error(value):
                return np.degrees(np.arccos(np.clip(np.sum(ref * normals(value, True), axis=1), -1, 1)))

            values = {"normalAngleDeg": [error(old), error(new)]}
        elif kind == "color":
            ref = linear(ref)
            values = {
                "linearRgbMAE": [
                    np.mean(abs(old**2.2 - ref), axis=1),
                    np.mean(abs(linear(new) - ref), axis=1),
                ]
            }
        else:
            values = {
                k: [abs(old[:, i] - ref[:, i]), abs(new[:, i] - ref[:, i])]
                for i, k in ((1, "roughnessMAE"), (2, "metalMAE"))
            }
        for region, mask in regions.items():
            for label, (a, b) in values.items():
                metrics[region][label] = {
                    "atlas504": round(float(a[mask].mean()), 6),
                    "shared1024": round(float(b[mask].mean()), 6),
                }
    for region, measures in metrics.items():
        for label, value in measures.items():
            if label != "triangles" and value["shared1024"] >= value["atlas504"]:
                raise ValueError(f"{region}: the shared map increased {label}")
    return metrics


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    values = compare()
    text = json.dumps(values, indent=2, ensure_ascii=False) + "\n"
    if args.output:
        args.output.write_text(text)
    else:
        print(text, end="")
