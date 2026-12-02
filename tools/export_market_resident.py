"""Export the resident's two actual street LODs with portable materials and its animated rig."""
import argparse
import base64
from copy import deepcopy
import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np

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


def material_maps(data, maps):
    # The skin between the fingers uses a 504 × 20 swatch at the foot of the colour tile.
    # Retain the adjacent border so filtering at the swatch edge matches the game's texture.
    atlas = image(data["atlas"])
    swatch = atlas[1024 + 484:1024 + 512, :512]
    normal = image(maps["normal"]).copy()
    normal[:, :, 1] = 255 - normal[:, :, 1]  # native V points up; glTF V points down
    return [png(image(maps["color"])), png(normal), png(image(maps["orm"])), png(swatch)]


def primitives(doc, rows, indices):
    faces = indices.reshape(-1, 3)
    # Packed V ranges are disjoint: the last swatch texel is at 19/503,
    # while the body begins at 1 - 475/503. A triangle must belong wholly to one.
    wall = rows["uv"][faces, 1] < .05
    if np.any(wall.any(axis=1) != wall.all(axis=1)):
        raise ValueError("Triangle crosses the skin swatch boundary")
    result = []
    for material, is_wall in enumerate([False, True]):
        face_ids = faces[wall[:, 0] == is_wall]
        ids, local = np.unique(face_ids.reshape(-1), return_inverse=True)
        vertices = rows[ids]
        uv = vertices["uv"].copy()
        if is_wall:
            uv[:, 0] = (4.5 + 503 * uv[:, 0]) / 512
            uv[:, 1] = (23.5 - 503 * uv[:, 1]) / 28
        else:
            uv[:, 1] = np.clip((1 - uv[:, 1]) * (503 / 475), 0, 1)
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
        result.append({"attributes": attrs, "material": material,
                       "indices": doc.accessor(local, "SCALAR", 5123, 34963)})
    return result


def export(output, mikk):
    data = module_data("market-ped-data.js", "DC.MarketPedData=", ";")
    maps = module_data("player-outfit-materials.js", "DC.PlayerOutfitMaps=Object.freeze(", ");")
    asset = ROOT / data["source"]
    source_hash = hashlib.sha256(asset.read_bytes()).hexdigest()
    if source_hash != data["sourceSha256"] or source_hash != maps["sourceSha256"]:
        raise ValueError("Maps and meshes must derive from the same reviewed resident")
    source, binary = read_glb(asset)
    rows = np.frombuffer(base64.b64decode(data["vertices"], validate=True), SOURCE_FORMAT)
    images = material_maps(data, maps)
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
            doc.doc["materials"] = [
                {"name":"Residente · Mercado", "normalTexture":normal,
                 "pbrMetallicRoughness":{"baseColorTexture":color, "metallicRoughnessTexture":orm}},
                {"name":"Piel interdigital", "doubleSided":True,
                 "pbrMetallicRoughness":{"baseColorTexture":skin, "metallicFactor":0,
                                        "roughnessFactor":source["materials"][1]["pbrMetallicRoughness"]["roughnessFactor"]}},
            ]
            ids = np.frombuffer(base64.b64decode(level["indices"], validate=True), "<u2")
            if len(ids) != 3 * level["triangles"]:
                raise ValueError("Truncated street index buffer")
            doc.doc["meshes"].append({"name":name, "primitives":primitives(doc, rows, ids)})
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
