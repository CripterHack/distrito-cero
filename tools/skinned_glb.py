"""Build-only glTF binary helpers shared by the player and Mercado resident exporters."""
import copy
import io
import json
import struct
from pathlib import Path
import subprocess

import numpy as np
from PIL import Image

def read_glb(path):
    data = path.read_bytes()
    magic, version, total, size, kind = struct.unpack_from("<4s4I", data)
    if (magic, version, total, kind) != (b"glTF", 2, len(data), 0x4E4F534A):
        raise ValueError("Expected an embedded glTF 2.0 document")
    length, kind = struct.unpack_from("<II", data, 20 + size)
    if kind != 0x004E4942 or length + 28 + size != total:
        raise ValueError("Expected one complete binary chunk")
    return json.loads(data[20 : 20 + size]), data[28 + size :]


def rgb_image(data):
    with Image.open(io.BytesIO(data)) as image:
        return np.array(image.convert("RGB"))


def png(pixels):
    stream = io.BytesIO()
    Image.fromarray(pixels).save(stream, format="PNG")
    return stream.getvalue()


class SkinnedDocument:
    def copy_rig_accessors(self, source, binary):
        refs = [(skin, "inverseBindMatrices") for skin in self.doc["skins"]]
        refs += [
            (sampler, key)
            for anim in self.doc["animations"]
            for sampler in anim["samplers"]
            for key in ("input", "output")
        ]
        remap = {}
        for owner, key in refs:
            old = owner[key]
            if old not in remap:
                accessor = copy.deepcopy(source["accessors"][old])
                view = source["bufferViews"][accessor["bufferView"]]
                start = view.get("byteOffset", 0)
                accessor["bufferView"] = self.view(binary[start : start + view["byteLength"]])
                remap[old] = len(self.doc["accessors"])
                self.doc["accessors"].append(accessor)
            owner[key] = remap[old]

    def view(self, data, target=None):
        self.binary.extend(b"\0" * (-len(self.binary) % 4))
        item = {"buffer": 0, "byteOffset": len(self.binary), "byteLength": len(data)}
        if target:
            item["target"] = target
        self.doc["bufferViews"].append(item)
        self.binary.extend(data)
        return len(self.doc["bufferViews"]) - 1

    def accessor(self, values, kind, component, target, bounds=False):
        dtype = {5121: "u1", 5123: "<u2", 5125: "<u4", 5126: "<f4"}[component]
        data = np.asarray(values, dtype=dtype)
        entry = {
            "bufferView": self.view(data.tobytes(), target),
            "type": kind,
            "componentType": component,
            "count": len(data),
        }
        if bounds:
            entry.update(min=data.min(axis=0).tolist(), max=data.max(axis=0).tolist())
        self.doc["accessors"].append(entry)
        return len(self.doc["accessors"]) - 1

    def texture(self, name, data):
        if name not in self.cached_textures:
            i = len(self.doc["images"])
            self.doc["images"].append(
                {"bufferView": self.view(data), "mimeType": "image/png", "name": name}
            )
            self.doc["textures"].append({"source": i, "sampler": 0})
            self.cached_textures[name] = i
        return {"index": self.cached_textures[name]}

    def write(self, path):
        self.doc["buffers"] = [{"byteLength": len(self.binary)}]
        data = json.dumps(self.doc, ensure_ascii=False, separators=(",", ":")).encode()
        data += b" " * (-len(data) % 4)
        self.binary.extend(b"\0" * (-len(self.binary) % 4))
        path.write_bytes(
            struct.pack("<4s4I", b"glTF", 2, 28 + len(data) + len(self.binary), len(data), 0x4E4F534A)
            + data
            + struct.pack("<II", len(self.binary), 0x004E4942)
            + self.binary
        )


TANGENTS = """const [helper,moduleDir,input,output]=process.argv.slice(1),fs=require('node:fs');
const {loadGenerator,addTangents,decodeGlb,encodeGlb}=require(helper),src=decodeGlb(fs.readFileSync(input));
const result=addTangents(src.document,src.binary,loadGenerator(moduleDir).generateTangents);
fs.writeFileSync(output,encodeGlb(result.document,result.binary));"""

def write_with_tangents(source, output, mikk):
    tool = Path(__file__).with_name("export_human_tangents.cjs")
    subprocess.run(["node", "-e", TANGENTS, str(tool), str(mikk), str(source), str(output)], check=True)
