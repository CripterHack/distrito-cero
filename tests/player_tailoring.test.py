#!/usr/bin/env python3
"""Render the real player and check the rear panel join and independent fabric dyes."""
import argparse
import hashlib
import json
from pathlib import Path
import sys

import numpy as np
from PIL import Image
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "tests")]
from tools.qa import render_native_neck as native
from tools.qa.render_lod_seam import EXTRACT_SETUP

# All views use the ordinary actor palettes, mesh and studio lighting.
# Centre height and distance are in metres in the character benchmark scene.
VIEWS = [
    ("torso-front", "front", "idle", 1.23, 1.08, 0, 0, 0),
    ("torso-back", "back", "idle", 1.23, 1.08, 0, 0, 0),
    ("pants-back", "back", "idle", .55, 1.58, 0, 0, 0),
    ("walking", "three-quarter", "walk", .90, 3.15, .70, 3, 2),
    ("coat-bone", "front", "idle", 1.23, 1.08, 0, 3, 0),
    ("pants-stone", "back", "idle", .55, 1.58, 0, 0, 3),
]


def capture(page, output, matrix):
    frames = []
    for label, view, pose, height, distance, build, coat, pants in VIEWS:
        look = {**matrix["profiles"]["neutral"], "outfit": 1, "build": build, "coat": coat, "pants": pants}
        case = {"id": label, "profile": "neutral", "pose": pose, "light": "neutral", "camera": view,
                "look": look, "sample": matrix["poses"][pose], "yaw": matrix["cameras"][view],
                "daylight": .5, "seed": matrix["seed"], "time": matrix["time"], "bodyGeometryLOD": 0,
                "closeup": {"targetY": height, "distance": distance, "eyeOffsetY": .035, "fov": .62}}
        result = page.evaluate(native.CAPTURE, case)
        if any(result["appearance"][k] != v for k, v in look.items()):
            raise AssertionError("Renderer selected a different appearance")
        if label == "torso-front":
            geometry = page.evaluate("""() => {
              const r = DC_APP.renderer;
              return qaExtractWorld(r, r.lodParts[0].filter(p => ['jacket','pants'].includes(p.name)));
            }""")
            arrays = {part + "_" + key: np.asarray(stream[key], dtype=np.float32).reshape(-1,3)
                      for part, stream in geometry.items() for key in ("rest","world")}
            np.savez_compressed(output / "geometry.npz", **arrays)
        target = output / (label + ".png")
        page.screenshot(path=str(target), timeout=120000)
        frames.append({"file": target.name, "sha256": native.digest(target), "appearance": look,
                       "pose": pose, "camera": result["camera"], "triangles": result["triangles"],
                       "drawBatches": result["drawBatches"], "storageUntouched": result["storageUntouched"],
                       "liveSimulationUntouched": result["liveSimulationUntouched"]})
    return frames


def inspect_images(directory):
    def rgb(name):
        with Image.open(directory / (name + ".png")) as im:
            return np.asarray(im.convert("RGB"), dtype=float)
    with Image.open(directory / "torso-back.png") as im:
        luma = np.asarray(im.convert("L"), dtype=float)
    # At this camera the middle four centimetres of the yoke spans columns
    # 340..379. Compare its raised/recessed edge against fabric on either side.
    profile = np.median(luma[:, 340:380], axis=1)
    contrast = max(abs(profile[y] - .5*(profile[y-6]+profile[y+6])) for y in range(159, 293))
    front = rgb("torso-front")
    jacket_delta = np.abs(rgb("coat-bone") - front)
    pants_delta = np.abs(rgb("pants-stone") - rgb("pants-back"))
    return {"yokeLocalLumaContrast": float(contrast),
            "coatDyeMedianRgbDelta": float(np.median(jacket_delta[270:410, 285:415])),
            "pantsDyeMedianRgbDelta": float(np.median(pants_delta[220:360, 240:280]))}


def measure_geometry(reference, target):
    result = {}
    with np.load(reference) as before, np.load(target) as after:
        for part in ("jacket", "pants"):
            rest = before[part+"_rest"]
            if not np.array_equal(rest, after[part+"_rest"]):
                raise AssertionError("Unexpected change in source garment triangles")
            x,y,_ = rest.T
            if part == "jacket":
                zone = (abs(x)>.19) & (y>.965) & (y<1.235)
            else:
                zone = ((y>.109) & (y<.25)) | ((y>.34) & (y<.61))
            delta = np.linalg.norm(after[part+"_world"]-before[part+"_world"],axis=1)*1000
            def face_normals(positions):
                faces = positions.reshape(-1,3,3).astype(np.float64)
                return np.cross(faces[:,1]-faces[:,0],faces[:,2]-faces[:,0])
            old_normals = face_normals(before[part+"_world"])
            new_normals = face_normals(after[part+"_world"])
            oppositions = np.count_nonzero(np.sum(old_normals*new_normals, axis=1) < 0.)
            result[part] = {"reversedRelativeToReference":int(oppositions), "maxFoldMm":float(delta[zone].max()),
                            "movedCorners":int(np.count_nonzero(delta>.1)),
                            "maxOutsideZoneMm":float(delta[~zone].max())}
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--html", type=Path, default=ROOT / "index.html")
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--browser", type=Path)
    parser.add_argument("--reference", type=Path, help="Optional neutral geometry.npz from the original build")
    args = parser.parse_args()
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    raw = args.html.read_bytes()
    matrix = native.load_matrix(ROOT / "tests/benchmarks/characters.json")
    errors, requests = [], []
    with sync_playwright() as pw:
        options = native.launch_options(["--no-sandbox", "--use-gl=angle", "--use-angle=swiftshader",
                                         "--enable-unsafe-swiftshader", "--disable-dev-shm-usage"])
        if args.browser:
            options["executable_path"] = str(args.browser.resolve())
        browser = pw.chromium.launch(**options)
        try:
            page = browser.new_page(viewport=native.VIEWPORT, device_scale_factor=1)
            page.set_default_timeout(120000)
            page.on("pageerror", lambda exc: errors.append(str(exc)))
            page.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
            page.on("request", lambda r: requests.append(r.url) if r.url.startswith(("http:", "https:")) else None)
            page.set_content(raw.decode().replace("<script>", "<script>" + native.FIX, 1), timeout=120000)
            page.wait_for_function("!!window.DC_APP")
            page.evaluate("DC_APP.renderer.humanReady")
            page.evaluate("()=>{DC_APP.stopFrame?.();qaStopFrames();window.requestAnimationFrame=()=>0;}")
            page.add_script_tag(content=(ROOT / "tools/qa/character_stage.js").read_text())
            environment = {"browser": browser.version, **page.evaluate("DCCharacterBenchmark.init()")}
            page.evaluate(EXTRACT_SETUP)
            frames = capture(page, output, matrix)
        finally:
            browser.close()
    metrics = inspect_images(output)
    checks = {"yokeVisible": metrics["yokeLocalLumaContrast"] >= 4,
              "coatRespondsToDye": metrics["coatDyeMedianRgbDelta"] >= 12,
              "pantsRespondToDye": metrics["pantsDyeMedianRgbDelta"] >= 12,
              "browserHealthy": not errors and not requests}
    if args.reference:
        metrics["geometry"] = measure_geometry(args.reference, output / "geometry.npz")
        for part, value in metrics["geometry"].items():
            checks[part+"FoldInMetres"] = 4 <= value["maxFoldMm"] <= 18
            checks[part+"WindingPreserved"] = value["reversedRelativeToReference"] == 0
            checks[part+"SurroundingsUnchanged"] = value["maxOutsideZoneMm"] < .005
    report = {"htmlSha256": hashlib.sha256(raw).hexdigest(), "environment": environment,
              "frames": frames, "measurements": metrics, "checks": checks, "errors": errors, "requests": requests}
    (output / "report.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({"checks": checks, "measurements": metrics}))
    return 0 if all(checks.values()) else 1


if __name__ == "__main__":
    sys.exit(main())
