"""Measure native portraits produced by capture_eye_contact.py and draw matched crop sheets."""
import argparse
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from capture_eye_contact import GAZE, LIGHT, TIMES, TONES

LABELS = {"trigo": "Trigo", "ebano": "Ébano", "marfil": "Marfil", "residente": "Residente"}
COLOR = {"sclera": (255, 0, 0), "iris": (0, 255, 0), "pupilAndLimbus": (0, 0, 255)}
LUMA = (.2126, .7152, .0722)
RESAMPLE = Image.Resampling.LANCZOS


def load(folder, name):
    with Image.open(folder / (name + ".png")) as source:
        return source.convert("RGB")


def materials(folder, name):
    rgb = np.asarray(load(folder, name))
    return {key: np.all(rgb == label, axis=2) for key, label in COLOR.items()}


def bounds(mask):
    ys, xs = np.nonzero(mask)
    return (int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1)


def band_metrics(image, surfaces):
    rgb = np.asarray(image, dtype=float)
    luma = rgb @ LUMA
    sclera = surfaces["sclera"]
    union = np.logical_or.reduce(list(surfaces.values()))
    band = np.zeros(sclera.shape)
    for x in np.where(union.any(axis=0))[0]:
        y = np.where(union[:, x])[0]
        band[:, x] = (np.arange(union.shape[0]) - y[0] + .5) / (y[-1] - y[0] + 1)
    zones = {"upper": sclera & (band <= .35), "middle": sclera & (band > .35) & (band < .65),
             "lower": sclera & (band >= .65), "iris": surfaces["iris"]}
    return {name: {"pixels": int(mask.sum()), "meanYPrime": round(float(luma[mask].mean()), 2),
                   "medianYPrime": round(float(np.median(luma[mask])), 2)}
            for name, mask in zones.items()}


def analyze(folder):
    capture = json.loads((folder / "captura.json").read_text())
    frames = {}
    for angle in (0, 35):
        masks = materials(folder, f"id-{angle}")
        if min(mask.sum() for mask in masks.values()) < 65:
            raise ValueError(f"Ocular coverage too small in {angle} degree shot")
        for light in LIGHT:
            for tone in TONES:
                key = f"{tone}-{angle}-{light}"
                frames[key] = band_metrics(load(folder, key), masks)
    blink = []
    for t in TIMES:
        masks = materials(folder, f"id-t{t}")
        counts = {key: int(value.sum()) for key, value in masks.items()}
        blink.append({"ms": t, **counts, "total": sum(counts.values())})
    opened, closing, closed, opening, recovered = (frame["total"] for frame in blink)
    if not (0 < closing < opened and closed == 0 and 0 < opening < recovered):
        raise ValueError("Blink failed to close or reopen")
    gaze = {}
    for t in GAZE:
        masks = materials(folder, f"id-g{t}")
        iris = masks["iris"]
        split = (bounds(iris)[0] + bounds(iris)[2]) / 2
        coordinates = np.indices(iris.shape)[1]
        centres = {}
        for eye, side in (("imageLeft", coordinates < split), ("imageRight", coordinates > split)):
            y, x = np.nonzero(iris & side)
            centres[eye] = [round(float(x.mean()), 3), round(float(y.mean()), 3)]
        gaze[t] = {"irisCentresPx": centres, "bands": band_metrics(load(folder, f"gaze-g{t}"), masks)}
    for eye in ("imageLeft", "imageRight"):
        first, next_ = (np.asarray(gaze[t]["irisCentresPx"][eye]) for t in GAZE)
        if np.linalg.norm(next_ - first) < .1:
            raise ValueError("Eye fixation did not change in the frozen skeleton")
    return {**capture, "frames": frames, "blink": blink, "gaze": gaze}


def font(size, bold=False):
    family = "DejaVuSans-Bold" if bold else "DejaVuSans"
    return ImageFont.truetype(f"/usr/share/fonts/truetype/dejavu/{family}.ttf", size)


def heading(canvas, position, text, size=17, bold=False, color="#273641"):
    ImageDraw.Draw(canvas).text(position, text, font=font(size, bold), fill=color)


def eye_box(folder, angle):
    masks = materials(folder, f"id-{angle}")
    x0, y0, x1, y1 = bounds(np.logical_or.reduce(list(masks.values())))
    x, y = (x0 + x1) / 2, (y0 + y1) / 2
    return tuple(round(v) for v in (x - 115, y - 42, x + 115, y + 34))


def create_sheet(before, after, output):
    tile = (238, 79)
    angles = ((0, "día", "dia"), (35, "tarde", "tarde"))
    sheet = Image.new("RGB", (1024, 445), "#f6f3ed")
    heading(sheet, (20, 10), "Contacto del párpado en los ojos del jugador", 27, True)
    for i, (angle, label, light) in enumerate(angles):
        x = 38 + 492*i
        heading(sheet, (x, 60), f"{angle}° · {label}", 17, True)
        for col, (name, folder) in enumerate((("Anterior", before), ("Actual", after))):
            dx = x + col * 242
            heading(sheet, (dx, 87), name, 14)
            box = eye_box(before, angle)
            for row, tone in enumerate(TONES):
                y = 123 + row*104
                strip = load(folder, f"{tone}-{angle}-{light}").crop(box).resize(tile, RESAMPLE)
                sheet.paste(strip, (dx, y))
                if i == 0 and col == 0:
                    heading(sheet, (dx, y + tile[1]), LABELS[tone], 14, True)
    sheet.save(output / "ojos.webp", quality=95, method=6)

    # Larger frontal crop includes the brow and nose so the orbit is legible at face scale.
    portraits = Image.new("RGB", (849, 407), "#f6f3ed")
    heading(portraits, (15, 10), "Ébano y el residente del Mercado", 25, True)
    for i, (folder, who, caption) in enumerate(((before, "ebano", "Ébano anterior"),
                                                (after, "ebano", "Ébano actual"),
                                                (after, "residente", "Residente de referencia"))):
        image = load(folder, f"{who}-0-dia")
        # Same scale in all three; retain the full visible forehead and jaw.
        crop = image.crop((54, 7, 462, 492))
        crop.thumbnail((269, 287), RESAMPLE)
        x = 15 + i * 279
        portraits.paste(crop, (x + (269 - crop.width)//2, 69))
        heading(portraits, (x, 361), caption, 16, True)
    portraits.save(output / "rostros.webp", quality=94, method=6)

    blink_sheet = Image.new("RGB", (1015, 232), "#f6f3ed")
    heading(blink_sheet, (14, 8), "Ébano durante el parpadeo", 23, True)
    box = eye_box(before, 0)
    for i, time in enumerate(TIMES):
        x = 13 + i*201
        heading(blink_sheet, (x, 44), f"{time} ms", 14, True)
        for idx, (folder, caption) in enumerate(((before, "Anterior"), (after, "Actual"))):
            y = 65 + idx*82
            image = load(folder, f"blink-t{time}").crop(box).resize((196, 65), RESAMPLE)
            blink_sheet.paste(image, (x, y))
            if i == 0:
                heading(blink_sheet, (x, y + 64), caption, 12)
    blink_sheet.save(output / "parpadeo.webp", quality=95, method=6)

    # Each column is a fixation. The color crop uses one common image box.
    gazes = Image.new("RGB", (616, 307), "#f6f3ed")
    heading(gazes, (12, 7), "Dos fijaciones con la cabeza inmóvil", 22, True)
    for i, time in enumerate(GAZE):
        x = 12 + i * 302
        heading(gazes, (x, 42), f"{time/1000:.2f} s".replace(".", ","), 15, True)
        for row, (folder, caption) in enumerate(((before, "Anterior"), (after, "Actual"))):
            y = 65 + row * 120
            image = load(folder, f"gaze-g{time}").crop(box).resize((290, 96), RESAMPLE)
            gazes.paste(image, (x, y))
            if i == 0:
                heading(gazes, (x, y + 96), caption, 13)
    gazes.save(output / "mirada.webp", quality=95, method=6)


def verify_contact(baseline, candidate):
    # The gate tests the bright-upper-lid regression on the specified previous
    # release. Thresholds refer to the means of exactly the same visible regions.
    checks = {}
    for light in LIGHT:
        for tone in TONES:
            name = f"{tone}-0-{light}"
            original = baseline["frames"][name]
            final = candidate["frames"][name]
            def mean(record, region):
                return record[region]["meanYPrime"]
            original_gap = mean(original, "upper") - mean(original, "lower")
            final_gap = mean(final, "upper") - mean(final, "lower")
            lower_retained = mean(final, "lower") / mean(original, "lower")
            iris_retained = mean(final, "iris") / mean(original, "iris")
            checks[name] = {"previousUpperMinusLower": round(original_gap, 2),
                            "currentUpperMinusLower": round(final_gap, 2),
                            "lowerRetention": round(lower_retained, 4),
                            "irisRetention": round(iris_retained, 4)}
            if not (original_gap > 0 and final_gap <= -8):
                raise ValueError(f"{name}: upper/lower contact was not reversed: {checks[name]}")
            if lower_retained < .9 or iris_retained < .75:
                raise ValueError(f"{name}: lower sclera or iris dimmed excessively: {checks[name]}")
    for fixation in candidate["gaze"].values():
        measured = fixation["bands"]
        if measured["upper"]["meanYPrime"] > measured["lower"]["meanYPrime"] - 8:
            raise ValueError("Upper lid lost contact during a fixation")
    for name, regions in baseline["frames"].items():
        for zone in ("upper", "middle", "lower", "iris"):
            if regions[zone]["pixels"] != candidate["frames"][name][zone]["pixels"]:
                raise ValueError(f"{name}, {zone}: changed visible eye area")
    return checks


def compare(before, after, output):
    records = [analyze(folder) for folder in (before, after)]
    if records[0]["camera"] != records[1]["camera"]:
        raise ValueError("Camera mismatch")
    output.mkdir(exist_ok=True, parents=True)
    resident = {}
    for angle in (0, 35):
        for light in LIGHT:
            key = f"residente-{angle}-{light}"
            equal = np.array_equal(np.asarray(load(before, key)), np.asarray(load(after, key)))
            resident[key] = bool(equal)
    mask_names = ["id-0", "id-35", *[f"id-t{t}" for t in TIMES], *[f"id-g{t}" for t in GAZE]]
    unchanged = {}
    for name in mask_names:
        lhs, rhs = materials(before, name), materials(after, name)
        unchanged[name] = all(np.array_equal(lhs[key], rhs[key]) for key in COLOR)
    if not all(unchanged.values()):
        raise ValueError("Visible ocular geometry moved between the matched captures")
    checks = verify_contact(records[0], records[1])
    if not all(resident.values()):
        raise ValueError("Resident reference changed")
    report = {"frontalRegression": checks, "ocularMasksEqual": unchanged, "units": "Y' = 0.2126 R' + 0.7152 G' + 0.0722 B', display RGB 0–255",
              "upperLower": "Upper 35% and lower 35% of each visible aperture column, in image space",
              "residentImageEqual": resident, "before": records[0], "after": records[1]}
    (output / "mediciones.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n")
    create_sheet(before, after, output)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--before", type=Path, required=True)
    parser.add_argument("--after", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    compare(args.before, args.after, args.output)
