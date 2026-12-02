"""Assemble two native captures without retouching their pixels or changing their perspectives."""

import argparse
from hashlib import sha256
import json
from pathlib import Path
import subprocess

from PIL import Image, ImageChops, ImageDraw, ImageFont


PAPER = "#edf0ed"
INK = "#172623"
MUTED = "#4c635c"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
LANCZOS = Image.Resampling.LANCZOS


def label(draw, xy, text, size=17, bold=False, color=INK):
    draw.text(xy, text, font=ImageFont.truetype(BOLD if bold else SANS, size), fill=color)


def load(folder, name):
    with Image.open(folder / f"{name}.png") as image:
        return image.convert("RGB")


def gallery(folders, versions, output, view, title):
    cell_w, cell_h, gap, margin, head, gutter = 350, 395, 10, 24, 126, 95
    image = Image.new(
        "RGB", (2 * margin + gutter + 4 * cell_w + 3 * gap, head + 2 * cell_h + gap + margin), PAPER
    )
    draw = ImageDraw.Draw(image)
    label(draw, (margin, 13), title, 32, True)
    label(
        draw,
        (margin, 60),
        "Mismo encuadre relativo, luz de calle y escala en ambas versiones.",
        18,
        color=MUTED,
    )
    headings = ("Trigo · clásico", "Ébano · media melena", "Marfil · undercut", "Residente del Mercado")
    actors = ("standard", "dark", "fair", "resident")
    for col, heading in enumerate(headings):
        x = margin + gutter + col * (cell_w + gap)
        label(draw, (x, 97), heading, 18, True)
        for row, folder in enumerate(folders):
            y = head + row * (cell_h + gap)
            if col == 0:
                label(draw, (margin, y + 8), versions[row], 18, True)
            frame = load(folder, f"{view}-{actors[col]}")
            # Fixed center crop in source pixels for all versions / profiles of this view.
            w, h = frame.size
            crop_w = round(h * cell_w / cell_h)
            tile = frame.crop(((w - crop_w) // 2, 0, (w - crop_w) // 2 + crop_w, h))
            image.paste(tile.resize((cell_w, cell_h), LANCZOS), (x, y))
    image.save(output, quality=93, method=6)


def clothes(folders, versions, output):
    cell_w, cell_h = 344, 340
    margin, gap, head, gutter = 24, 11, 128, 112
    page = Image.new(
        "RGB", (2 * margin + gutter + 4 * cell_w + 3 * gap, head + 3 * cell_h + 2 * gap + margin), PAPER
    )
    draw = ImageDraw.Draw(page)
    label(draw, (margin, 14), "Vestuario sobre tres identidades", 33, True)
    label(
        draw,
        (margin, 63),
        "El jugador mantiene manos y cabeza. El residente lleva sus prendas habituales.",
        18,
        color=MUTED,
    )
    for col, name in enumerate(
        (
            "Original · " + versions[0],
            "Urbano · " + versions[1],
            "Entallado · " + versions[1],
            "Residente del Mercado",
        )
    ):
        label(draw, (margin + gutter + col * (cell_w + gap), 99), name, 17, True)
    for row, (profile, tone) in enumerate(
        (("standard", "Trigo"), ("dark", "Ébano"), ("fair", "Marfil"))
    ):
        y = head + row * (cell_h + gap)
        label(draw, (margin, y + 10), tone, 20, True)
        shots = [
            load(folders[0], "clothes-" + profile),
            load(folders[1], "clothes-" + profile),
            load(folders[1], "clothes-fit-" + profile),
            load(folders[1], "clothes-resident"),
        ]
        for col, shot in enumerate(shots):
            w, h = shot.size
            crop_w = round(h * cell_w / cell_h)
            tile = shot.crop(((w - crop_w) // 2, 0, (w - crop_w) // 2 + crop_w, h))
            page.paste(
                tile.resize((cell_w, cell_h), LANCZOS), (margin + gutter + col * (cell_w + gap), y)
            )
    page.save(output, quality=93, method=6)


def street_cuts(folder, output):
    margin, gap, head, label_h = 20, 12, 77, 34
    w, h = 690, 471
    page = Image.new("RGB", (2 * margin + 2 * w + gap, head + 2 * (h + label_h) + gap + margin), PAPER)
    draw = ImageDraw.Draw(page)
    label(draw, (margin, 12), "Los dos cortes en la acera del Mercado", 32, True)
    label(
        draw,
        (margin, 52),
        "El jugador está a la derecha de frente y a la izquierda de espaldas.",
        18,
        color=MUTED,
    )
    for row, (view, angle) in enumerate((("street", "Frente"), ("back", "Espalda"))):
        for col, (suffix, cut) in enumerate((("", "Urbano"), ("-fit", "Entallado"))):
            x = margin + col * (w + gap)
            y = head + row * (h + label_h + gap)
            label(draw, (x, y + 4), cut + " · " + angle, 18, True)
            page.paste(load(folder, view + suffix).resize((w, h), LANCZOS), (x, y + label_h))
    page.save(output, quality=93, method=6)


def gait(folder, output):
    times = (0, 6, 12, 18, 24)
    tile_w, tile_h = 225, 365
    margin, head, gap, gutter = 22, 118, 8, 104
    page = Image.new(
        "RGB",
        (
            2 * margin + gutter + len(times) * tile_w + (len(times) - 1) * gap,
            head + 2 * tile_h + gap + margin,
        ),
        PAPER,
    )
    draw = ImageDraw.Draw(page)
    label(draw, (margin, 13), "Los dos cortes durante la marcha", 32, True)
    label(
        draw,
        (margin, 60),
        "Detalle del jugador en los mismos cinco instantes de la vuelta.",
        18,
        color=MUTED,
    )
    for col, t in enumerate(times):
        x = margin + gutter + col * (tile_w + gap)
        label(draw, (x, 91), f"{t / 15:.1f} s".replace(".", ","), 16, True)
        for row, (prefix, cut) in enumerate((("walk", "Urbano"), ("fit-walk", "Entallado"))):
            y = head + row * (tile_h + gap)
            if col == 0:
                label(draw, (margin, y + 8), cut, 17, True)
            shot = load(folder, f"{prefix}-{t:02}")
            w, h = shot.size
            # The player walks on the left for the return leg. Keep the crop fixed across time/cuts.
            side = round(h * tile_w / tile_h)
            mid = round(w * 0.34)
            tile = shot.crop((mid - side // 2, 0, mid - side // 2 + side, h))
            page.paste(tile.resize((tile_w, tile_h), LANCZOS), (x, y))
    page.save(output, quality=93, method=6)


def pair(folders, versions, name, motion=False):
    shots = [load(folder, name) for folder in folders]
    w, h = shots[0].size
    if any(i.size != (w, h) for i in shots):
        raise ValueError("Canvas sizes do not match")
    pad, gap, top = 20, 12, 98
    result = Image.new("RGB", (w * 2 + pad * 2 + gap, h + top + pad), PAPER)
    draw = ImageDraw.Draw(result)
    label(
        draw,
        (pad, 10),
        "Marcha en la acera del Mercado" if motion else "Jugador y residente en la acera del Mercado",
        30,
        True,
    )
    actor_order = (
        "Jugador a la izquierda · residente a la derecha"
        if motion
        else "Residente a la izquierda · jugador a la derecha"
    )
    label(draw, (pad, 53), actor_order, 18, color=MUTED)
    for idx, shot in enumerate(shots):
        x = pad + idx * (w + gap)
        label(draw, (x, 74), versions[idx], 17, True)
        result.paste(shot, (x, top))
    return result


def legacy_look(look):
    return {key: value for key, value in look.items() if key != "outfit"}


def compare(before, after):
    stage_before = {**before["stage"], "look": legacy_look(before["stage"]["look"])}
    stage_after = {**after["stage"], "look": legacy_look(after["stage"]["look"])}
    if before["environment"] != after["environment"] or stage_before != stage_after:
        raise ValueError("Environment or original staging differs")
    rows = {}
    for name, baseline in before["frames"].items():
        final = after["frames"][name]
        if (
            legacy_look(baseline["look"]) != legacy_look(final["look"])
            or final["look"].get("outfit", 0) != 0
        ):
            raise ValueError(f"{name} differs in legacy identity or default wardrobe")
        for key in ("shot", "time", "resident", "player"):
            if baseline[key] != final[key]:
                raise ValueError(f"{name} differs in {key}")
        rows[name] = {"identicalPng": baseline["pngSha256"] == final["pngSha256"]}
    for name, final in after["frames"].items():
        alternate = (
            name.startswith("fit-walk-")
            or name.startswith("clothes-fit-")
            or name in ("street-fit", "back-fit")
        )
        if not alternate:
            continue
        standard_name = (
            name.replace("fit-walk-", "walk-")
            .replace("clothes-fit-", "clothes-")
            .replace("street-fit", "street")
            .replace("back-fit", "back")
        )
        standard = after["frames"][standard_name]
        for key in ("shot", "time", "resident", "player"):
            if final[key] != standard[key]:
                raise ValueError(f"Cortes desincronizados en {name}, {key}")
        if (
            final["look"].get("outfit") != 1
            or standard["look"]["outfit"] != 0
            or legacy_look(final["look"]) != legacy_look(standard["look"])
            or final["drawSet"] == standard["drawSet"]
        ):
            raise ValueError(f"{name} no intercambió las prendas en el mismo perfil")
    return rows


def visible_change(folders):
    images = [load(folder, "street") for folder in folders]

    def above(a, b, threshold):
        red, green, blue = ImageChops.difference(a, b).split()
        return ImageChops.lighter(ImageChops.lighter(red, green), blue).point(
            lambda n: 255 if n > threshold else 0
        )

    changed = above(*images, 8)
    measures = {}
    for actor in ("player", "resident"):
        masks = [
            above(image, load(folder, "street-without-" + actor), 6)
            for image, folder in zip(images, folders)
        ]
        union = ImageChops.lighter(*masks)
        affected = ImageChops.darker(changed, union)
        measures[actor] = {
            "visiblePixelUnion": union.histogram()[255],
            "changedPixelsOver8": affected.histogram()[255],
        }
    return measures


def motion(folders, versions, output, total):
    first = pair(folders, versions, "walk-00", True)
    # Dimensions are even for 4:2:0 H.264 compatibility.
    w, h = first.size
    command = [
        "ffmpeg",
        "-hide_banner",
        "-loglevel",
        "error",
        "-y",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "rgb24",
        "-s",
        f"{w}x{h}",
        "-r",
        "15",
        "-i",
        "-",
        "-an",
        "-vf",
        "pad=ceil(iw/2)*2:ceil(ih/2)*2",
        "-c:v",
        "libx264",
        "-threads",
        "2",
        "-crf",
        "16",
        "-preset",
        "fast",
        "-pix_fmt",
        "yuv420p",
        "-movflags",
        "+faststart",
        str(output),
    ]
    with subprocess.Popen(command, stdin=subprocess.PIPE) as encoder:
        for i in range(total):
            frame = first if i == 0 else pair(folders, versions, f"walk-{i:02}", True)
            encoder.stdin.write(frame.tobytes())
        encoder.stdin.close()
        if encoder.wait():
            raise RuntimeError("ffmpeg failed")


def compose(folders, versions, output):
    output.mkdir(parents=True, exist_ok=True)
    reports = [json.loads((f / "report.json").read_text()) for f in folders]
    for version, report in zip(versions, reports):
        if version != "v" + report["version"]:
            raise ValueError(f"La etiqueta {version} difiere de la versión {report['version']} del HTML")
    comparisons = compare(*reports)
    for view, file, title in [
        ("front", "rostro-frente", "Rostro de frente"),
        ("threeQuarter", "rostro-tres-cuartos", "Rostro a tres cuartos"),
    ]:
        gallery(folders, versions, output / f"{file}.webp", view, title)
    clothes(folders, versions, output / "vestuario.webp")
    gait(folders[1], output / "marcha-cortes.webp")
    street_cuts(folders[1], output / "cortes-calle.webp")
    pair(folders, versions, "street").save(output / "calle.webp", quality=94, method=6)
    motion(
        folders, versions, output / "marcha.mp4", len([k for k in comparisons if k.startswith("walk-")])
    )
    products = (
        "rostro-frente.webp",
        "rostro-tres-cuartos.webp",
        "vestuario.webp",
        "calle.webp",
        "marcha.mp4",
        "marcha-cortes.webp",
        "cortes-calle.webp",
    )
    files = {name: sha256((output / name).read_bytes()).hexdigest() for name in products}
    evidence = {
        "versions": dict(zip(versions, reports)),
        "comparison": comparisons,
        "streetChange": visible_change(folders),
        "files": files,
    }
    (output / "captura.json").write_text(
        json.dumps(evidence, ensure_ascii=False, separators=(",", ":")) + "\n"
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--before", type=Path, required=True)
    parser.add_argument("--after", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--before-version", default="v0.20.31")
    parser.add_argument("--after-version", default="v0.20.32")
    args = parser.parse_args()
    compose([args.before, args.after], [args.before_version, args.after_version], args.output)
