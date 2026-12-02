"""Capture the authored resident's face and clothes at the real Mercado street stop."""

import argparse
import base64
import hashlib
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from capture_market_pedestrian import SETUP, launch_options, load_page, sync_playwright


def capture(html, output):
    source = html.read_bytes()
    output.mkdir(parents=True, exist_ok=True)
    report = {"htmlSha256": hashlib.sha256(source).hexdigest(), "shots": {}}
    with sync_playwright() as pw, pw.chromium.launch(**launch_options()) as browser:
        errors = []
        page = load_page(browser, source.decode(), errors)
        scene = page.evaluate(SETUP)
        report.update(
            seed=scene["seed"], actor=scene["actor"], renderer=scene["renderer"], browser=browser.version
        )
        if not page.evaluate("DC_APP.renderer.playerOutfitReady"):
            raise RuntimeError("Missing shared PBR maps")
        page.evaluate(Path(__file__).with_name("player_comparison_stage.js").read_text())
        page.evaluate("() => playerCompare.setProfile('standard',1)")

        def frame(name, view, who="resident"):
            sample = page.evaluate("o=>playerCompare.frame(o)", {"who": who, "view": view})
            image = base64.b64decode(sample.pop("png"))
            (output / (name + ".png")).write_bytes(image)
            report["shots"][name] = {"sha256": hashlib.sha256(image).hexdigest(), **sample}

        # Start with the fitted player so the control keeps its own clothes when the shared maps fail.
        frame("control-jugador", "front", "player")
        frame("dia-frente", "front")
        frame("dia-tres-cuartos", "threeQuarter")
        frame("dia-chaqueta", "clothes")
        page.evaluate("marketQA.r.playerOutfitLoaded=false")
        frame("atlas-reserva", "front")
        page.evaluate("marketQA.r.playerOutfitLoaded=true")
        report["sideLight"] = page.evaluate(
            """() => {
            const {sim,r,ped}=marketQA;
            const light={x:ped.x-3.2, y:ped.groundY+2.35, z:ped.z+1.2, warm:true};
            sim.world.lights=[light];r.daylight=.23;
            return {daylight:r.daylight, point:light};
        }"""
        )
        frame("lateral-frente", "front")
        frame("lateral-chaqueta", "clothes")
        if errors:
            raise RuntimeError(errors)
        page.close()
    (output / "captura.json").write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n")


def compare(before, after, output):
    output.mkdir(parents=True, exist_ok=True)
    directories = (before, after)
    reports = [json.loads((directory / "captura.json").read_text()) for directory in directories]
    for field in ("seed", "actor", "renderer", "browser", "sideLight"):
        if reports[0][field] != reports[1][field]:
            raise ValueError(f"Changed capture condition: {field}")
    manifest = {
        field: reports[0][field] for field in ("seed", "actor", "renderer", "browser", "sideLight")
    }
    manifest["htmlSha256"] = [r["htmlSha256"] for r in reports]
    manifest["shots"] = {}
    for name, previous in reports[0]["shots"].items():
        current = reports[1]["shots"][name]
        for field, value in previous.items():
            if field != "sha256" and current[field] != value:
                raise ValueError(f"{name}: capture moved or changed actors ({field})")
        hashes = []
        for directory, shot in zip(directories, (previous, current)):
            digest = hashlib.sha256((directory / (name + ".png")).read_bytes()).hexdigest()
            if digest != shot["sha256"]:
                raise ValueError(f"Changed PNG for {directory}/{name}")
            hashes.append(digest)
        control = name in ("control-jugador", "atlas-reserva")
        if (hashes[0] == hashes[1]) != control:
            raise ValueError(f"Unexpected identical/different frames: {name}")
        manifest["shots"][name] = {
            "camera": previous["shot"],
            "player": previous["player"],
            "resident": previous["resident"],
            "time": previous["time"],
            "sha256": hashes,
        }

    # All three windows use the exact same native pixels and time in both rows.
    crops = [
        ("dia-frente", "Rostro · día", (231, 82, 555, 431)),
        ("lateral-frente", "Rostro · luz lateral", (231, 82, 555, 431)),
        ("lateral-chaqueta", "Chaqueta · luz lateral", (227, 45, 551, 394)),
    ]
    manifest["crops"] = {name: box for name, _, box in crops}
    sheet = Image.new("RGB", (1020, 837), "#101719")
    pen = ImageDraw.Draw(sheet)

    def font(name, size):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            return ImageFont.load_default(size=size)

    bold = font("DejaVuSans-Bold.ttf", 23)
    label = font("DejaVuSans.ttf", 15)
    pen.text((16, 12), "Material del residente del Mercado", font=bold, fill="#eff2e8")
    for i, (_, title, _) in enumerate(crops):
        pen.text((16 + 332 * i, 46), title, font=label, fill="#c2d0cd")
    for row, directory in enumerate(directories):
        y = 96 + 382 * row
        pen.text((16, y - 23), ("v0.20.32", "Material revisado")[row], font=label, fill="#eff2e8")
        for column, (key, _, box) in enumerate(crops):
            with Image.open(directory / (key + ".png")) as source:
                sheet.paste(source.convert("RGB").crop(box), (16 + 332 * column, y))
    sheet.save(output / "material-residente.webp", quality=94, method=6)
    (output / "captura.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    subcommands = parser.add_subparsers(dest="command", required=True)
    shot = subcommands.add_parser("capture")
    shot.add_argument("--html", type=Path, required=True)
    shot.add_argument("--output", type=Path, required=True)
    pair = subcommands.add_parser("compare")
    pair.add_argument("--before", type=Path, required=True)
    pair.add_argument("--after", type=Path, required=True)
    pair.add_argument("--output", type=Path, required=True)
    options = parser.parse_args()
    if options.command == "capture":
        capture(options.html, options.output)
    else:
        compare(options.before, options.after, options.output)
