"""Export the playable Nómada and Aurora looks with their actual rendered clothing and fitted geometry."""

import argparse
import base64
import copy
import hashlib
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
from playwright.sync_api import sync_playwright
from scipy.ndimage import distance_transform_edt
from skinned_glb import SkinnedDocument, png, read_glb, rgb_image, write_with_tangents

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tests"))
from character_benchmark import FIX
from qa_support import launch_options


def decode_bake(encoded, *, keep_coverage=False):
    size = encoded["size"]
    pixels = (
        np.frombuffer(base64.b64decode(encoded["rgba"]), np.uint8).reshape(size, size, 4)[::-1].copy()
    )
    valid = pixels[:, :, 3] > 0
    if not valid.any():
        raise ValueError("Native UV bake has no covered pixels")
    if not valid.all():
        # Continue edge colours beyond the UV islands for bilinear filtering and mipmaps.
        nearest = distance_transform_edt(~valid, return_distances=False, return_indices=True)
        pixels = pixels[tuple(nearest)]
    if keep_coverage:
        # RGB and roughness bleed across cut edges for filtering; the fifth channel keeps the actual silhouette.
        if "coverage" in encoded:
            coverage = np.frombuffer(base64.b64decode(encoded["coverage"]), np.uint8).reshape(size, size)[::-1]
        else:
            coverage = valid.astype(np.uint8) * 255
        pixels = np.dstack((pixels, coverage))
    return pixels


def hand_albedo(texels, tint):
    # R8 encodes gain around the player's linear tint. Keep lighting and pores out of base colour.
    gain = 1 + (texels.astype(np.float64) - 128) / 256
    linear = np.clip(gain[..., None] * np.asarray(tint), 0, 1)
    srgb = np.where(linear <= 0.0031308, linear * 12.92, 1.055 * linear ** (1 / 2.4) - 0.055)
    return np.rint(srgb * 255).astype(np.uint8)


def brow_rgba(pattern):
    # WebGL stores linear reflectance and coverage from the bottom row; glTF base colour is sRGB.
    native = np.frombuffer(base64.b64decode(pattern["rg"]), np.uint8)
    native = native.reshape(pattern["height"], pattern["width"], 2)[::-1]
    linear = native[:, :, 0].astype(np.float64) / 255
    srgb = np.where(linear <= 0.0031308, linear * 12.92, 1.055 * linear ** (1 / 2.4) - 0.055)
    rgba = np.empty((*linear.shape, 4), np.uint8)
    rgba[:, :, :3] = np.rint(srgb[:, :, None] * 255).astype(np.uint8)
    rgba[:, :, 3] = native[:, :, 1]
    return rgba


def fitted_chart(part, source):
    name = part["name"]
    with np.load(ROOT / "tools/data/fitted-cloth-uv.npz", allow_pickle=False) as charts:
        coordinates = charts[name]
        if (hashlib.sha256(source).hexdigest() != charts[name + "_source"].item()
                or coordinates.shape != (part["vertices"], 2) or coordinates.dtype != np.dtype("<u2")):
            raise ValueError("Regenerate fitted clothing charts for " + name)
        return base64.b64encode(coordinates.tobytes()).decode("ascii")


class PlayerDocument(SkinnedDocument):
    def __init__(self, neutral, profile):
        source, binary = neutral
        self.binary = bytearray()
        self.doc = {
            name: copy.deepcopy(source[name]) for name in ("asset", "skins", "animations", "samplers")
        }
        self.doc.update(
            scene=0,
            scenes=[{"nodes": [0]}],
            meshes=[],
            materials=[],
            images=[],
            textures=[],
            bufferViews=[],
            accessors=[],
        )
        # The neutral rig already promotes skinned meshes to scene roots. Keep its bones, inverse binds and clips.
        joints = source["skins"][0]["joints"]
        if joints != list(range(1, 50)):
            raise ValueError("Unexpected native player skeleton")
        self.doc["nodes"] = copy.deepcopy(source["nodes"][:50])
        self.doc["nodes"][0]["name"] = profile["name"] + " · " + str(profile["outfit"])
        self.doc["asset"]["generator"] = "Distrito Cero · perfiles del jugador " + profile["version"]
        if profile["look"]["outfit"] == 0:
            self.doc["asset"]["copyright"] = (
                "MakeHuman HM08 and adult target CC0; Aksel Skin by Mindfront CC0; "
                "urban clothing derived from the Distrito Cero Mercado resident, generated with "
                "Higgsfield/Tripo; player adaptation, eyes, groom and procedural motion by Distrito Cero"
            )
        self.doc["extras"] = {
            "units": "metres",
            "up": "+Y",
            "forward": "+Z",
            "preset": profile["preset"],
            "appearance": profile["look"],
            "htmlSha256": profile["htmlSha256"],
        }
        if profile.get("fittedRelief"):
            self.doc["asset"]["copyright"] = (
                "MakeHuman HM08 and adult target CC0; Aksel Skin by Mindfront CC0; "
                "fitted clothing by Distrito Cero with crease relief adapted from the Mercado resident "
                "generated with Higgsfield/Tripo; eyes, groom and procedural motion by Distrito Cero"
            )
            self.doc["extras"]["fittedRelief"] = profile["fittedRelief"]
        self.copy_rig_accessors(source, binary)
        self.face_material = copy.deepcopy(next(m for m in source["materials"] if m["name"] == "face"))
        self.face_images = []
        for ref in source["images"]:
            view = source["bufferViews"][ref["bufferView"]]
            start = view.get("byteOffset", 0)
            self.face_images.append(binary[start : start + view["byteLength"]])
        self.cached_textures = {}
        self.groom_sampler = None
        if profile.get("directionalGroom"):
            # Align the glTF tangent with hair growth and turn its two textures
            # through the same angle. Longitude wraps around the scalp after the turn.
            sampler = self.doc["samplers"][0]
            self.groom_sampler = len(self.doc["samplers"])
            self.doc["samplers"].append({**sampler, "wrapS": sampler["wrapT"], "wrapT": sampler["wrapS"]})
            self.doc["extensionsUsed"] = ["KHR_materials_anisotropy"]

    def material(self, part, maps, baked):
        name, mat, tint = part["name"], part["material"], np.array(part["color"])
        if mat == 40:
            m = copy.deepcopy(self.face_material)
            pbr = m["pbrMetallicRoughness"]
            pbr["baseColorFactor"] = [1, 1, 1, 1]
            pbr["baseColorTexture"] = self.texture("Piel · tono del perfil", png(baked[:, :, :3]))
            orm = np.zeros_like(baked[:, :, :3])
            orm[:, :, 0] = 255
            orm[:, :, 1] = baked[:, :, 3]
            pbr["metallicRoughnessTexture"] = self.texture("Piel · rugosidad", png(orm))
            m["normalTexture"].update(self.texture("Piel · normal", self.face_images[1]))
        elif mat in (31, 32):
            orm = np.zeros_like(baked[:, :, :3])
            orm[:, :, 0] = 255
            orm[:, :, 1] = baked[:, :, 3]
            m = {
                "pbrMetallicRoughness": {
                    "baseColorTexture": self.texture(name + " · tejido", png(baked[:, :, :3])),
                    "metallicRoughnessTexture": self.texture(name + " · rugosidad", png(orm)),
                    "metallicFactor": 0,
                    "roughnessFactor": 1,
                },
                "normalTexture": self.texture(name + " · relieve", png(maps)),
            }
        elif mat == 33 and baked is not None:
            m = {
                "pbrMetallicRoughness": {
                    "baseColorFactor": [*tint.tolist(), 1],
                    "baseColorTexture": self.texture("Ceja · fibras", png(baked)),
                    "metallicFactor": 0,
                    "roughnessFactor": 0.78,
                },
                "alphaMode": "BLEND",
                "doubleSided": True,
            }
        elif mat in (46, 47):
            if self.groom_sampler is not None:
                baked = np.rot90(baked, k=-1)
            rgba = baked[:, :, [0, 1, 2, 4]]
            orm = np.zeros_like(baked[:, :, :3])
            orm[:, :, 0] = 255
            orm[:, :, 1] = baked[:, :, 3]
            m = {
                'pbrMetallicRoughness': {
                    'baseColorTexture': self.texture(name + ' · fibras y cobertura', png(rgba)),
                    'metallicRoughnessTexture': self.texture(name + ' · rugosidad', png(orm)),
                    'roughnessFactor': 1, 'metallicFactor': 0,
                },
                'alphaMode': 'MASK', 'alphaCutoff': .5, 'doubleSided': True,
            }
            if self.groom_sampler is not None:
                pbr = m["pbrMetallicRoughness"]
                for info in [pbr["baseColorTexture"], pbr["metallicRoughnessTexture"]]:
                    self.doc["textures"][info["index"]]["sampler"] = self.groom_sampler
                # The game's sheen is broad across fibres and narrow along them.
                # Supply the transverse axis explicitly so importers also connect
                # the UV tangent. Values of R=128 and G=255 encode (0.004,1).
                direction = self.texture("Pelo · brillo transversal", png(np.array([[[128, 255, 255]]], np.uint8)))
                m["extensions"] = {"KHR_materials_anisotropy": {
                    "anisotropyStrength": .64 if mat == 46 else .48,
                    "anisotropyTexture": direction,
                }}
        elif mat == 41:
            m = {
                "pbrMetallicRoughness": {
                    "baseColorTexture": self.texture("Iris · fibras y limbo", png(baked[:, :, :3])),
                    "metallicFactor": 0,
                    "roughnessFactor": 0.23,
                }
            }
        elif mat in (54, 55, 56, 57):
            normal, orm = maps
            color_name = "Tejido · " + name if mat in (54, 56) else "Conjunto · colores originales"
            tex = self.texture("Conjunto · oclusión, rugosidad, metal", png(orm))
            pbr = {
                "metallicFactor": 1,
                "roughnessFactor": 1,
                "baseColorTexture": self.texture(color_name, png(baked[:, :, :3])),
                "metallicRoughnessTexture": tex,
            }
            m = {
                "pbrMetallicRoughness": pbr,
                "normalTexture": self.texture("Conjunto · normal", png(normal)),
            }
        else:
            rough = {
                3: 0.28,
                30: 0.66,
                31: 0.83,
                32: 0.9,
                33: 0.78,
                34: 0.12,
                41: 0.19,
                44: 0.31,
                46: 0.58,
                47: 0.74,
            }.get(mat, 0.75)
            m = {
                "pbrMetallicRoughness": {
                    "baseColorFactor": [*tint.tolist(), 1],
                    "roughnessFactor": rough,
                    "metallicFactor": 0.32 if mat == 3 else 0,
                }
            }
            if mat == 30 and baked is not None:
                ref = self.texture("Manos · pigmento del perfil", png(baked))
                samplers = self.doc["samplers"]
                self.doc["textures"][ref["index"]]["sampler"] = len(samplers)
                samplers.append({**samplers[0], "wrapS": 33071, "wrapT": 33071})
                m["pbrMetallicRoughness"].update(
                    baseColorFactor=[1, 1, 1, 1], baseColorTexture={**ref, "texCoord": 1}
                )
            if mat == 33:
                m["doubleSided"] = True
                # Older HTML carries the original procedural silhouette.
                y, x = np.mgrid[0:128, 0:512]
                u, v = (x + 0.5) / 512, 1 - (y + 0.5) / 128
                lay = u * (28 + u * 6) + v * (0.18 + 0.5 * u)
                coverage = (
                    abs(2 * v - 1) <= 0.76 + 0.15 * np.sin(lay * 6.28318) + 0.06 * np.sin(lay * 11)
                ) & (u >= 0.024 + 0.022 * np.sin(v * 21))
                rgba = np.full((128, 512, 4), 255, np.uint8)
                rgba[:, :, 3] = coverage * 255
                m.update(alphaMode="MASK", alphaCutoff=0.5)
                m["pbrMetallicRoughness"]["baseColorTexture"] = self.texture(
                    name + " · máscara", png(rgba)
                )
        m["name"] = name
        self.doc["materials"].append(m)
        return len(self.doc["materials"]) - 1

    def add(self, part, raw, maps, baked):
        rows = np.frombuffer(raw, dtype="<f4").reshape(-1, 16)
        if rows.shape[0] != part["vertices"] or len(rows) % 3 or not np.isfinite(rows).all():
            raise ValueError("Invalid native buffer " + part["key"])
        dropped = 0
        if part["material"] in (40, 54, 55, 56, 57):
            # Mixed UV handedness on a triangle of zero surface area is undefined.
            # Remove a triangle only if two corners coincide and have identical joint influences;
            # it then stays collapsed in every pose. Keep all folds that can open under animation.
            triangles = rows.reshape(-1, 3, 16)
            weighted_points = triangles[:, :, [0, 1, 2, 8, 9, 10, 11, 12, 13, 14, 15]]
            same = np.zeros(len(triangles), dtype=bool)
            for a, b in ((0, 1), (1, 2), (2, 0)):
                same |= np.all(weighted_points[:, a] == weighted_points[:, b], axis=1)
            dropped = int(same.sum())
            rows = triangles[~same].reshape(-1, 16)
        part["omittedCollapsedTriangles"] = dropped
        data, indices = np.unique(rows, axis=0, return_inverse=True)
        uv = data[:, 6:8].copy()
        if part["material"] in (46, 47) and self.groom_sampler is not None:
            # Native (u across, v along) becomes glTF (u along, v across).
            # This is a 90-degree turn of the usual, vertically flipped glTF UV.
            uv = uv[:, ::-1].copy()
        else:
            uv[:, 1] = 1 - uv[:, 1]
        joints = data[:, 8:12].copy()
        weights = data[:, 12:16]
        if (
            np.max(abs(weights.sum(axis=1) - 1)) > 1e-5
            or weights.min() < 0
            or not np.all(joints == joints.astype(int))
            or joints.max() >= 49
        ):
            raise ValueError("Invalid native skin " + part["key"])
        joints[weights == 0] = 0
        attributes = {
            "POSITION": self.accessor(data[:, :3], "VEC3", 5126, 34962, True),
            "NORMAL": self.accessor(data[:, 3:6], "VEC3", 5126, 34962),
            "TEXCOORD_0": self.accessor(uv, "VEC2", 5126, 34962),
            "JOINTS_0": self.accessor(joints, "VEC4", 5121, 34962),
            "WEIGHTS_0": self.accessor(weights, "VEC4", 5126, 34962),
        }
        if part["material"] == 30 and baked is not None:
            # Keep TEXCOORD_0 in HM08 space. The forearm UVs outside the hand
            # chart clamp to the neutral perimeter, just as in the native shader.
            chart = (uv * 2048 - [1158, 1636]) / [416, 400]
            attributes["TEXCOORD_1"] = self.accessor(chart, "VEC2", 5126, 34962)
        primitive = {
            "attributes": attributes,
            "indices": self.accessor(
                indices.ravel(), "SCALAR", 5123 if len(data) <= 65535 else 5125, 34963
            ),
            "material": self.material(part, maps, baked),
        }
        mesh = len(self.doc["meshes"])
        self.doc["meshes"].append({"name": part["name"], "primitives": [primitive]})
        index = len(self.doc["nodes"])
        self.doc["scenes"][0]["nodes"].append(index)
        self.doc["nodes"].append({"name": part["name"], "mesh": mesh, "skin": 0})


def export(project, html, output, mikk, neutral_file=None):
    source = html.read_bytes()
    sha = hashlib.sha256(source).hexdigest()
    output.mkdir(parents=True, exist_ok=True)
    names = [("nomada", 0, "nomada-urbano"), ("aurora", 1, "aurora-entallado")]
    files = [file + ext for _, _, file in names for ext in (".glb", ".json")]
    if any((output / name).exists() for name in files):
        raise FileExistsError("Output already contains a player profile")
    script = (ROOT / "tools/qa/player_profile_buffers.js").read_text()
    with tempfile.TemporaryDirectory(prefix=".dc-profile-", dir=output) as temp:
        staged = Path(temp)
        if neutral_file is None:
            subprocess.run(
                [
                    sys.executable,
                    project / "tools/export_current_human.py",
                    "--output",
                    staged / "neutral",
                ],
                check=True,
                stdout=subprocess.DEVNULL,
            )
            neutral_file = next((staged / "neutral").glob("*.glb"))
        neutral = read_glb(neutral_file)
        hashes = neutral[0]["extras"]["sourceManifest"]
        for name in (
            "src/skin-rig.js",
            "src/character-fit.js",
            "src/character-motion.js",
            "src/human-materials.js",
        ):
            required = (project / name).read_bytes()
            if required not in source or hashlib.sha256(required).hexdigest() != hashes[name]:
                raise ValueError("Neutral rig or map snapshot does not match " + name)
        with sync_playwright() as pw, pw.chromium.launch(**launch_options()) as browser:
            for preset, outfit, file in names:
                page = browser.new_page(viewport={"width": 384, "height": 384})
                page.set_content(source.decode().replace("<script>", "<script>" + FIX, 1), timeout=180000)
                page.wait_for_function("!!window.DC_APP", timeout=180000)
                profile = page.evaluate(script, {"preset": preset, "outfit": outfit})
                profile["htmlSha256"] = sha
                doc = PlayerDocument(neutral, profile)
                maps = None
                if outfit == 0:
                    encoded = page.evaluate(
                        'Object.fromEntries(["normal","orm"].map(k=>[k,DC.PlayerOutfitMaps[k]]))'
                    )
                    maps = [
                        rgb_image(base64.b64decode(encoded[k].split(",", 1)[1]))
                        for k in ("normal", "orm")
                    ]
                    maps[0][:, :, 1] = 255 - maps[0][:, :, 1]
                for part in profile["drawn"]:
                    fitted = part["material"] in (31, 32)
                    if fitted:
                        source_blob = page.evaluate("n=>DC.HeroAsset.parts.find(p=>p.name===n).data", part["name"])
                        page.evaluate("args=>setFittedChart(...args)", [part["key"], fitted_chart(part, base64.b64decode(source_blob))])
                    data = base64.b64decode(page.evaluate("k=>readProfilePart(k)", part["key"]))
                    baked = None
                    groom = part["material"] in (46, 47)
                    if fitted or groom or part["material"] in (40, 41, 54, 55, 56, 57):
                        baked = decode_bake(page.evaluate("k=>readProfileColor(k)", part["key"]), keep_coverage=groom)
                    if part["key"] == "hero_skin":
                        packed = page.evaluate("readProfileHand()")
                        if packed is not None:
                            texels = np.frombuffer(base64.b64decode(packed, validate=True), np.uint8)
                            baked = hand_albedo(texels.reshape(400, 416)[::-1], part["color"])
                    if part["material"] == 33:
                        brow = page.evaluate("readProfileBrow()")
                        if brow is not None:
                            baked = brow_rgba(brow)
                    part_maps = maps
                    if fitted:
                        normal = decode_bake(page.evaluate("k=>readProfileColor(k,true)", part["key"]))
                        part_maps = normal[:, :, :3]
                    doc.add(part, data, part_maps, baked)
                page.close()
                raw = staged / (file + "-sin-tangentes.glb")
                doc.write(raw)
                path = staged / (file + ".glb")
                write_with_tangents(raw, path, mikk)
                result = {
                    "sourceTriangles": sum(p["vertices"] // 3 for p in profile["drawn"]),
                    "file": file + ".glb",
                    "bytes": path.stat().st_size,
                    "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
                    "triangles": sum(
                        p["vertices"] // 3 - p["omittedCollapsedTriangles"] for p in profile["drawn"]
                    ),
                    **profile,
                }
                (staged / (file + ".json")).write_text(
                    json.dumps(result, indent=2, ensure_ascii=False) + "\n"
                )
        published = []
        try:
            for name in files:
                target = output / name
                os.link(staged / name, target)
                published.append(target)
        except OSError:
            for target in published:
                target.unlink()
            raise


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--neutral", type=Path, help="Reuse a neutral GLB from export_current_human.py")
    parser.add_argument("--project", type=Path, default=ROOT)
    parser.add_argument("--html", type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument(
        "--mikk",
        type=Path,
        default=Path(
            os.environ.get("DC_MIKKTSPACE_MODULE", "artifacts/gltf-tools/node_modules/mikktspace")
        ),
    )
    args = parser.parse_args()
    export(
        args.project.resolve(),
        (args.html or args.project / "index.html").resolve(),
        args.output.resolve(),
        args.mikk.resolve(),
        args.neutral,
    )
