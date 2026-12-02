"""Export the resident's two actual street LODs with portable materials and its animated rig."""
import argparse
import base64
from copy import deepcopy
from dataclasses import dataclass
import hashlib
import io
import json
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
from PIL import Image

from prepare_player_outfit import SOURCE_FORMAT
from skinned_glb import SkinnedDocument, png, read_glb, rgb_image, write_with_tangents

ROOT = Path(__file__).resolve().parents[1]


def module_data(name, prefix, suffix):
    source = (ROOT / "src" / name).read_text()
    payload = source.split(prefix, 1)[1].strip()
    if not payload.endswith(suffix):
        raise ValueError(f"Unrecognized data module {name}")
    return json.loads(payload[:-len(suffix)])


def image(uri):
    return rgb_image(base64.b64decode(uri.split(",", 1)[1], validate=True))


def orbital_sheet(eyes):
    raw = base64.b64decode(eyes["color"].split(",", 1)[1], validate=True)
    with Image.open(io.BytesIO(raw)) as sheet:
        if sheet.size != (eyes["size"], eyes["size"]) or sheet.mode != "RGBA":
            raise ValueError("Unexpected orbital pigment sheet")
        return np.array(sheet)


def orbital_patches(eyes, sheet):
    extent = eyes["extent"]
    across = sheet.shape[1] // extent
    for i, origin in enumerate(eyes["origins"]):
        x, y = (i % across) * extent, (i // across) * extent
        yield np.array(origin), sheet[y:y + extent, x:x + extent]


def orbital_response(normal, orm, eyes, sheet):
    """Average the street shader's coverage onto the normal and roughness texel footprints."""
    size = normal.shape[0]
    scale, remainder = divmod(eyes["sourceSize"], size)
    if remainder or normal.shape != (size, size, 3) or orm.shape != normal.shape:
        raise ValueError("Orbital donor and PBR maps must have compatible resolutions")
    total = np.zeros((size, size), dtype=np.uint32)
    for (left, top), patch in orbital_patches(eyes, sheet):
        alpha = patch[:, :, 3]
        y, x = np.nonzero(alpha)
        np.add.at(total, ((y + top) // scale, (x + left) // scale), alpha[y, x])
    mask = total > 0
    weight = total[mask] / (255 * scale ** 2)
    n = normal[mask] / 127.5 - 1.
    n[:, :2] *= 1. + (eyes["normalSlope"] - 1.) * weight[:, None]
    n /= np.linalg.norm(n, axis=1, keepdims=True)
    normal[mask] = np.rint(np.clip(n + 1., 0., 2.) * 127.5).astype(np.uint8)
    rough = orm[:, :, 1][mask]
    orm[:, :, 1][mask] = np.rint(rough + weight * np.maximum(0., 255 * eyes["roughnessFloor"] - rough))


def material_maps(data, maps, pigment, eyes, sheet):
    # The skin between the fingers uses a 504 × 20 swatch at the foot of the colour tile.
    # Retain the adjacent border so filtering at the swatch edge matches the game's texture.
    atlas = image(data["atlas"])
    swatch = atlas[1024 + 484:1024 + 512, :512]
    normal = image(maps["normal"]).copy()
    normal[:, :, 1] = 255 - normal[:, :, 1]  # native V points up; glTF V points down
    orm = image(maps["orm"]).copy()
    orbital_response(normal, orm, eyes, sheet)
    return [png(pigment), png(normal), png(orm), png(swatch)]


def source_uv(rows):
    uv = rows["uv"].copy()
    uv[:, 1] = np.clip((1 - uv[:, 1]) * (503 / 475), 0, 1)
    return uv


def bilinear_region(base, source_size, lower, upper):
    """Sample original base-colour texels at donor texel centres, clamped to the image."""
    x, y = [np.arange(a, b) + .5 for a, b in zip(lower, upper)]
    x = np.clip(x * base.shape[1] / source_size - .5, 0, base.shape[1] - 1)
    y = np.clip(y * base.shape[0] / source_size - .5, 0, base.shape[0] - 1)
    ix, iy = x.astype(int), y.astype(int)
    jx, jy = np.minimum(ix + 1, base.shape[1] - 1), np.minimum(iy + 1, base.shape[0] - 1)
    wx, wy = (x - ix)[None, :, None], (y - iy)[:, None, None]
    top = base[iy[:, None], ix] * (1 - wx) + base[iy[:, None], jx] * wx
    bottom = base[jy[:, None], ix] * (1 - wx) + base[jy[:, None], jx] * wx
    return top * (1 - wy) + bottom * wy


def chart_ids(triangle_uv, coverage, source_size):
    points = triangle_uv * source_size
    lo, hi = points.min(axis=1), points.max(axis=1)
    chart = np.zeros(len(points), dtype=int)
    for i, (a, b) in enumerate(coverage, start=1):
        overlap = ((hi >= a) & (lo <= b)).all(axis=1)
        if np.any(chart[overlap]):
            raise ValueError("A street triangle meets two disconnected orbital charts")
        chart[overlap] = i
    return chart


@dataclass(frozen=True)
class ColorAtlas:
    pixels: np.ndarray
    scales: np.ndarray
    offsets: np.ndarray
    coverage: list
    source_size: int


def make_color_atlas(base, eyes, detail, triangle_uv):
    """Put full donor-resolution detail next to the 1K body, with independent colour UVs."""
    source_size, extent, origins = eyes["sourceSize"], eyes["extent"], np.array(eyes["origins"])
    gutter = 16  # Protect mip boundaries and keep all high-resolution chart origins texel-aligned.
    patches, coverage = [], []
    for origin, patch in orbital_patches(eyes, detail):
        v, u = np.nonzero(patch[:, :, 3])
        if not len(u):
            raise ValueError("Empty orbital pigment chart")
        # An opaque texel can also contribute to its neighbours through texture filtering.
        coverage.append((origin + [u.min(), v.min()] - gutter, origin + [u.max(), v.max()] + gutter + 1))
        patches.append(patch)
    if base.shape[0] != base.shape[1]:
        raise ValueError("Expected square body pigment")
    chart = chart_ids(triangle_uv, coverage, source_size)
    # Coarse LOD triangles can extend hundreds of texels beyond the actual pigment.
    # Give each whole triangle one affine UV mapping, including all those outside corners.
    regions = []
    for i in range(1, len(origins) + 1):
        points = triangle_uv[chart == i].reshape(-1, 2) * source_size
        if not len(points):
            raise ValueError("Orbital pigment does not meet the street mesh")
        lower = (np.floor(points.min(axis=0) / gutter).astype(int) - 1) * gutter
        upper = (np.ceil(points.max(axis=0) / gutter).astype(int) + 1) * gutter
        regions.append((lower, upper))
    sizes = np.array([b - a for a, b in regions])
    side = base.shape[0] + 2 * gutter
    width, height = side + sizes[:, 0].max(), max(side, sizes[:, 1].sum())
    pixels = np.zeros((height, width, 3), dtype=np.uint8)
    pixels[:side, :side] = np.pad(base, ((gutter, gutter), (gutter, gutter), (0, 0)), mode="edge")
    offsets = [[gutter, gutter]]
    top = 0
    for patch, origin, (lower, upper) in zip(patches, origins, regions):
        colors = bilinear_region(base, source_size, lower, upper)
        a, b = np.maximum(origin, lower), np.minimum(origin + extent, upper)
        dst = tuple(slice(i, j) for i, j in zip((a - lower)[::-1], (b - lower)[::-1]))
        src = tuple(slice(i, j) for i, j in zip((a - origin)[::-1], (b - origin)[::-1]))
        rgba = patch[src]
        alpha = rgba[:, :, 3:4] / 255.
        colors[dst] = colors[dst] * (1 - alpha) + rgba[:, :, :3] * alpha
        h, w = colors.shape[:2]
        pixels[top:top + h, side:side + w] = np.rint(colors).astype(np.uint8)
        offsets.append(np.array([side, top]) - lower)
        top += h
    scales = np.array([base.shape[0]] + [source_size] * len(origins))
    return ColorAtlas(pixels, scales, np.array(offsets), coverage, source_size)


def primitives(doc, rows, indices, color_atlas):
    faces = indices.reshape(-1, 3)
    # Packed V ranges are disjoint: the last swatch texel is at 19/503,
    # while the body begins at 1 - 475/503. A triangle must belong wholly to one.
    wall = rows["uv"][faces, 1] < .05
    if np.any(wall.any(axis=1) != wall.all(axis=1)):
        raise ValueError("Triangle crosses the skin swatch boundary")
    result = []
    for material, is_wall in enumerate([False, True]):
        face_ids = faces[wall[:, 0] == is_wall]
        if is_wall:
            ids, local = np.unique(face_ids.reshape(-1), return_inverse=True)
        else:
            charts = chart_ids(source_uv(rows)[face_ids], color_atlas.coverage, color_atlas.source_size)
            pairs = np.column_stack((face_ids.ravel(), np.repeat(charts, 3)))
            unique, local = np.unique(pairs, axis=0, return_inverse=True)
            ids, vertex_chart = unique.T
        vertices = rows[ids]
        uv = vertices["uv"].copy()
        if is_wall:
            uv[:, 0] = (4.5 + 503 * uv[:, 0]) / 512
            uv[:, 1] = (23.5 - 503 * uv[:, 1]) / 28
        else:
            uv = source_uv(vertices)
        normals = vertices["n"].astype(float)
        normals /= np.linalg.norm(normals, axis=1, keepdims=True)
        weights = doc.accessor(vertices["w"], "VEC4", 5121, 34962)
        doc.doc["accessors"][weights]["normalized"] = True
        attrs = {
            "POSITION": doc.accessor(vertices["p"], "VEC3", 5126, 34962, bounds=True),
            "NORMAL": doc.accessor(normals, "VEC3", 5126, 34962),
            "TEXCOORD_0": doc.accessor(uv, "VEC2", 5126, 34962),
            "JOINTS_0": doc.accessor(vertices["j"], "VEC4", 5121, 34962),
            "WEIGHTS_0": weights,
        }
        if not is_wall:
            size = np.array(color_atlas.pixels.shape[1::-1])
            color_uv = (uv * color_atlas.scales[vertex_chart, None] + color_atlas.offsets[vertex_chart]) / size
            attrs["TEXCOORD_1"] = doc.accessor(color_uv, "VEC2", 5126, 34962)
        result.append({"attributes": attrs, "material": material,
                       "indices": doc.accessor(local, "SCALAR", 5123, 34963)})
    return result


def export(output, mikk):
    data = module_data("market-ped-data.js", "DC.MarketPedData=", ";")
    maps = module_data("player-outfit-materials.js", "DC.PlayerOutfitMaps=Object.freeze(", ");")
    eyes = module_data("market-ped-eyes.js", "DC.MarketPedEyes=Object.freeze(", ");")
    asset = ROOT / data["source"]
    source_hash = hashlib.sha256(asset.read_bytes()).hexdigest()
    if any(source_hash != item["sourceSha256"] for item in (data, maps, eyes)):
        raise ValueError("Maps and meshes must derive from the same reviewed resident")
    source, binary = read_glb(asset)
    rows = np.frombuffer(base64.b64decode(data["vertices"], validate=True), SOURCE_FORMAT)
    indices = [np.frombuffer(base64.b64decode(level["indices"], validate=True), "<u2") for level in data["levels"]]
    faces = np.concatenate(indices).reshape(-1, 3)
    body = faces[(rows["uv"][faces, 1] >= .05).all(axis=1)]
    sheet = orbital_sheet(eyes)
    color_atlas = make_color_atlas(image(maps["color"]), eyes, sheet, source_uv(rows)[body])
    images = material_maps(data, maps, color_atlas.pixels, eyes, sheet)
    names = ["Pigmento", "Normales", "Rugosidad y metal", "Piel interdigital"]
    version = json.loads((ROOT / "version.json").read_text())["version"]
    output.parent.mkdir(parents=True, exist_ok=True)
    if output.exists():
        raise FileExistsError(output)
    with TemporaryDirectory(dir=output.parent) as temp:
        staged = Path(temp) / "modelos"
        staged.mkdir()
        for lod, level in enumerate(data["levels"]):
            directory = staged / f"lod{lod}"
            directory.mkdir()
            name = f"residente-mercado-lod{lod}"
            doc = SkinnedDocument()
            doc.binary, doc.cached_textures = bytearray(), {}
            doc.doc = {k: deepcopy(source[k]) for k in ("asset", "scene", "scenes", "nodes", "skins", "animations", "samplers")}
            doc.doc.update(accessors=[], bufferViews=[], images=[], textures=[], meshes=[])
            doc.doc["asset"]["generator"] = f"Distrito Cero · residente de calle {version}"
            doc.doc["extras"] = {"source":data["source"], "sourceSha256":source_hash, "lod":lod, "version":version}
            doc.doc["samplers"][0].update(wrapS=33071, wrapT=33071)
            doc.copy_rig_accessors(source, binary)
            color, normal, orm, skin = [doc.texture(k,v) for k,v in zip(names, images, strict=True)]
            color["texCoord"] = 1
            doc.doc["materials"] = [
                {"name":"Residente · Mercado", "normalTexture":normal,
                 "pbrMetallicRoughness":{"baseColorTexture":color, "metallicRoughnessTexture":orm}},
                {"name":"Piel interdigital", "doubleSided":True,
                 "pbrMetallicRoughness":{"baseColorTexture":skin, "metallicFactor":0,
                                        "roughnessFactor":source["materials"][1]["pbrMetallicRoughness"]["roughnessFactor"]}},
            ]
            ids = indices[lod]
            if len(ids) != 3 * level["triangles"]:
                raise ValueError("Truncated street index buffer")
            doc.doc["meshes"].append({"name":name, "primitives":primitives(doc, rows, ids, color_atlas)})
            doc.doc["nodes"][0]["name"] = name
            raw, final = Path(temp) / f"{name}.glb", directory / f"{name}.glb"
            doc.write(raw)
            write_with_tangents(raw, final, mikk)
            manifest = {**doc.doc["extras"], "file":final.name, "sha256":hashlib.sha256(final.read_bytes()).hexdigest(),
                        "bytes":final.stat().st_size, "triangles":level["triangles"],
                        "bones":len(doc.doc["skins"][0]["joints"]), "clips":[a["name"] for a in doc.doc["animations"]]}
            (directory / "source-manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False)+"\n")
            print(name, manifest["triangles"], manifest["bytes"])
        staged.rename(output)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--mikk", type=Path, default=Path("artifacts/gltf-tools/node_modules/mikktspace"))
    args = parser.parse_args()
    export(args.output.resolve(), args.mikk.resolve())
