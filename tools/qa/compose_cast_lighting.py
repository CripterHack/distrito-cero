"""Make matched-light plates and measure differences in two live-engine captures."""

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

from capture_cast_lighting import LIGHTS, pixels
from compose_player_comparison import LANCZOS, MUTED, PAPER, label, load, motion

LIGHT_NAMES = {"day": "Día", "raking": "Rasante", "night": "Noche"}
# Inclusive/exclusive source-pixel bounds on the same 774 × 528 street canvas.
REGIONS = {
    "player": (313, 233, 460, 272),
    "resident": (300, 231, 463, 279),
    "neck": (266, 204, 508, 309),
    "shirtCenter": (307, 301, 443, 503),
}


def validate(before, after):
    for key in ("environment", "stage", "chromium"):
        if before[key] != after[key]:
            raise ValueError("Capture conditions changed: " + key)
    if set(before["frames"]) != set(after["frames"]):
        raise ValueError("Frame inventories differ")
    for name, left in before["frames"].items():
        right = after["frames"][name]
        for key in ("shot", "player", "resident", "time", "light", "look", "visits"):
            if left[key] != right[key]:
                raise ValueError(f"Unmatched acquisition: {name}, {key}")
    for report in (before, after):
        lights = [report["frames"][mode + "-pair"]["light"] for mode in LIGHTS]
        day, raking, night = lights
        if day["day"] != raking["day"] or day["day"] <= night["day"] or day["sun"] != night["sun"]:
            raise ValueError("Invalid daylight or ambient brightness")
        altitude = np.degrees(np.arcsin(raking["sun"][1]))
        if not 11.99 < altitude < 12.01 or day["shadowVP"] == raking["shadowVP"]:
            raise ValueError("The low-angle source did not move the shadow camera")
        still = report["frames"]["day-pair"]
        for mode in LIGHTS:
            for actor in ("player", "resident"):
                hidden = report["frames"][mode + "-without-" + actor]
                present = report["frames"][mode + "-pair"]
                control = hidden["colorControl"]
                if control["hidden"] != actor or control["instances"] < 1:
                    raise ValueError(f"Missing native color-buffer control for {mode}/{actor}")
                for key in ("shot", "player", "resident", "time", "light"):
                    if present[key] != hidden[key]:
                        raise ValueError(f"Control changed {key} for {mode}/{actor}")
            for key in ("shot", "player", "resident", "time"):
                if report["frames"][mode + "-pair"][key] != still[key]:
                    raise ValueError("An actor or camera moved with the light")


def luma(rgb):
    srgb = rgb.astype(float) / 255
    linear = np.where(srgb <= 0.04045, srgb / 12.92, ((srgb + 0.055) / 1.055) ** 2.4)
    return linear @ np.array([0.2126, 0.7152, 0.0722])


def changed(a, b, threshold):
    return np.abs(a.astype(np.int16) - b.astype(np.int16)).max(axis=2) > threshold


def measures(folders):
    result = {}
    for mode in LIGHTS:
        row = {"actors": {}, "closeups": {}}
        present = [pixels(folder / (mode + "-pair.png")) for folder in folders]
        difference = changed(*present, 8)
        for actor in ("player", "resident"):
            masks = [
                changed(image, pixels(folder / f"{mode}-without-{actor}.png"), 6)
                for folder, image in zip(folders, present)
            ]
            union = masks[0] | masks[1]
            common = masks[0] & masks[1]
            row["actors"][actor] = {
                "visiblePixels": [int(m.sum()) for m in masks],
                "union": int(union.sum()),
                "common": int(common.sum()),
                "changedOver8": int((difference & union).sum()),
                "meanDisplayLuma": [round(float(luma(image[common]).mean()), 5) for image in present],
            }
        for region, (x0, y0, x1, y1) in REGIONS.items():
            view = "neck" if region == "shirtCenter" else region
            crop = [pixels(folder / f"{mode}-{view}.png")[y0:y1, x0:x1] for folder in folders]
            row["closeups"][region] = {
                "view": view,
                "bounds": [x0, y0, x1, y1],
                "changedOver8": int(changed(*crop, 8).sum()),
                "maxChannelDelta": int(
                    np.abs(crop[0].astype(np.int16) - crop[1].astype(np.int16)).max()
                ),
                "meanDisplayLuma": [round(float(luma(image).mean()), 5) for image in crop],
            }
        result[mode] = row
    return result


def plate(folders, versions, output, view):
    faces = view == "faces"
    columns = [(view, idx, version) for idx, version in enumerate(versions)]
    if faces:
        columns = [
            (who, idx, actor + " · " + version)
            for who, actor in (("player", "Jugador"), ("resident", "Residente"))
            for idx, version in enumerate(versions)
        ]
    title, subtitle, crop, tile = {
        "faces": (
            "Rostros bajo tres luces",
            "Jugador Ébano y residente del Mercado, a la misma distancia de cámara.",
            (231, 85, 543, 445),
            (300, 346),
        ),
        "neck": (
            "Escote y costura bajo tres luces",
            "Corte urbano borgoña con cuello ancho, torso en reposo.",
            (83, 112, 691, 466),
            (530, 309),
        ),
        "pair": (
            "Dos actores en la acera del Mercado",
            "Residente a la izquierda y jugador a la derecha.",
            (0, 0, 774, 528),
            (532, 363),
        ),
    }[view]
    margin, gutter, gap, top = 20, 92, 9, 112
    w, h = tile
    board = Image.new(
        "RGB",
        (
            2 * margin + gutter + len(columns) * w + (len(columns) - 1) * gap,
            top + 3 * h + 2 * gap + margin,
        ),
        PAPER,
    )
    draw = ImageDraw.Draw(board)
    label(draw, (margin, 11), title, 29, True)
    label(draw, (margin, 54), subtitle, 17, color=MUTED)
    for col, (source, idx, heading) in enumerate(columns):
        x = margin + gutter + col * (w + gap)
        label(draw, (x, 85), heading, 17, True)
        for row, mode in enumerate(LIGHTS):
            y = top + row * (h + gap)
            if col == 0:
                label(draw, (margin, y + 8), LIGHT_NAMES[mode], 17, True)
            image = load(folders[idx], mode + "-" + source)
            board.paste(image.crop(crop).resize(tile, LANCZOS), (x, y))
    board.save(output, quality=94, method=6)


def compose(before, after, out):
    folders = (before, after)
    reports = [json.loads((folder / "report.json").read_text()) for folder in folders]
    validate(*reports)
    versions = ["v" + r["version"] for r in reports]
    if versions[0] == versions[1]:
        raise ValueError("Expected two different release versions")
    out.mkdir(parents=True, exist_ok=True)
    products = {"faces": "rostros.webp", "neck": "escote.webp", "pair": "calle.webp"}
    for view, name in products.items():
        plate(folders, versions, out / name, view)
    frames = len([n for n in reports[0]["frames"] if n.startswith("walk-")])
    motion(folders, versions, out / "marcha.mp4", frames)
    metadata = {
        "builds": dict(zip(versions, reports)),
        "lightingComparison": measures(folders),
        "files": {
            name: hashlib.sha256((out / name).read_bytes()).hexdigest()
            for name in [*products.values(), "marcha.mp4"]
        },
    }
    (out / "captura.json").write_text(json.dumps(metadata, separators=(",", ":")) + "\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--before", type=Path, required=True)
    parser.add_argument("--after", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    compose(args.before, args.after, args.output)
