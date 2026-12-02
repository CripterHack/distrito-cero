"""Compara PNG nativos con el mismo encuadre y compone las dos cartas de revisión."""

import argparse
from hashlib import sha256
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont


def read(path):
    return json.loads(path.read_text())


def frame(folder, report, name):
    path = folder / (name + ".png")
    record = report["frames"][name]
    if sha256(path.read_bytes()).hexdigest() != record["pngSha256"]:
        raise ValueError(f"El PNG difiere de la captura registrada: {path}")
    with Image.open(path) as im:
        if im.size != (774, 528):
            raise ValueError(f"Dimensiones inesperadas: {path}")
        return im.convert("RGB")


def font(size, bold=False):
    try:
        return ImageFont.truetype("DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf", size)
    except OSError:
        return ImageFont.load_default(size=size)


def board(path, title, columns, rows):
    crop = (242, 188, 534, 391)
    width, height = crop[2] - crop[0], crop[3] - crop[1]
    gutter, margin, label = 14, 24, 112
    image = Image.new(
        "RGB", (2 * margin + label + 3 * width + 2 * gutter, 100 + len(rows) * (height + gutter)), "#f2f3ee"
    )
    draw = ImageDraw.Draw(image)
    draw.text((margin, 16), title, font=font(26, True), fill="#172426")
    for col, heading in enumerate(columns):
        x = margin + label + col * (width + gutter)
        draw.text((x, 60), heading, font=font(18, True), fill="#233636")
    for row, (name, frames) in enumerate(rows):
        y = 91 + row * (height + gutter)
        draw.text((margin, y + height // 2 - 12), name, font=font(17, True), fill="#233636")
        for i, im in enumerate(frames):
            image.paste(im.crop(crop), (margin + label + i * (width + gutter), y))
    image.save(path, lossless=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("antes", "despues", "tintes", "vaquero_antes", "vaquero_despues", "salida"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    args.salida.mkdir(parents=True, exist_ok=True)
    before, after, dye = (read(p / "report.json") for p in (args.antes, args.despues, args.tintes))
    if (
        after["htmlSha256"] != dye["htmlSha256"]
        or before["chromium"] != after["chromium"]
        or after["chromium"] != dye["chromium"]
    ):
        raise ValueError("Las series no comparten la candidata y versión de Chromium registradas")
    lights = ["day-neck", "raking-neck", "night-neck"]
    for name in lights:
        a, b = before["frames"][name], after["frames"][name]
        if any(a[k] != b[k] for k in ("shot", "light", "look", "player", "resident", "time")):
            raise ValueError("Condiciones distintas en " + name)
    versions = (("v" + before["version"], args.antes, before), ("v" + after["version"], args.despues, after))
    board(
        args.salida / "escote.webp",
        "Escote urbano en la acera del Mercado",
        ["Día", "Luz rasante · 12°", "Noche"],
        [(v, [frame(folder, r, k) for k in lights]) for v, folder, r in versions],
    )
    ids = ("0", "5", "6")
    imgs = [frame(args.tintes, dye, k) for k in ids]
    board(
        args.salida / "tintes.webp",
        "Forro de las solapas y ribete de camiseta",
        ["Petróleo", "Borgoña", "Salvia"],
        [("v" + after["version"], imgs)],
    )
    regions = {}
    for region, box in {
        "solapaIzquierda": (278, 244, 290, 253),
        "solapaDerecha": (471, 246, 483, 253),
        "camiseta": (360, 273, 400, 279),
    }.items():
        samples = [np.asarray(img.crop(box), dtype=int) for img in imgs]
        regions[region] = {
            "rectanguloXYXY": box,
            "medianaRGB": {k: np.median(s, axis=(0, 1)).tolist() for k, s in zip(ids, samples)},
            "medianaMaximaDiferenciaDeCanalFrenteAPetroleo": {
                k: float(np.median(np.abs(s - samples[0]).max(axis=2))) for k, s in zip(ids, samples)
            },
        }
    result = {
        "chromium": after["chromium"],
        "htmlSha256": {v: r["htmlSha256"] for v, _, r in versions},
        "pngSha256": {v: {k: r["frames"][k]["pngSha256"] for k in lights} for v, _, r in versions},
        "pngTintesSha256": {k: dye["frames"][k]["pngSha256"] for k in ids},
        "tintes": regions,
        "vaquero": {
            "v" + before["version"]: read(args.vaquero_antes),
            "v" + after["version"]: read(args.vaquero_despues),
        },
    }
    (args.salida / "mediciones.json").write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    main()
