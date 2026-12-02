"""Captura la misma prenda bajo luz diurna cambiando sólo el tinte de chaqueta."""

import argparse
import base64
import hashlib
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools/qa"))
from capture_cast_lighting import (
    SETUP,
    SET_LIGHT,
    SCRIPT,
    SAMPLE,
    VIEWS,
    load_page,
    launch_options,
    sync_playwright,
)


def capture(html, output):
    output.mkdir(parents=True, exist_ok=False)
    raw = html.read_bytes()
    report = {"htmlSha256": hashlib.sha256(raw).hexdigest(), "frames": {}}
    errors = []
    with sync_playwright() as pw, pw.chromium.launch(**launch_options()) as browser:
        page = load_page(browser, raw.decode(), errors)
        page.evaluate(SETUP)
        if not page.evaluate(
            "async()=>{const r=DC_APP.renderer;await r.playerOutfitReady;return r.playerOutfitLoaded}"
        ):
            raise RuntimeError("No se ha cargado el vestuario urbano")
        page.evaluate(SCRIPT.read_text())
        page.evaluate("playerCompare.setProfile('dark')")
        page.evaluate(SET_LIGHT, "day")
        report["chromium"] = browser.version
        reference = None
        for coat in (0, 5, 6):
            page.evaluate(
                """coat=>{
              const sim=marketQA.sim;
              sim.setIdentity('Prueba', {...sim.appearance,coat});
            }""",
                coat,
            )
            record = page.evaluate(SAMPLE, VIEWS["neck"])
            image = base64.b64decode(record.pop("png"))
            (output / f"{coat}.png").write_bytes(image)
            record["pngSha256"] = hashlib.sha256(image).hexdigest()
            if record["look"]["outfit"] != 0 or record["look"]["coat"] != coat:
                raise AssertionError("El modelo no utiliza los ajustes solicitados")
            unchanged = {k: record[k] for k in ("shot", "time", "light", "player", "resident", "geometry")}
            unchanged["look"] = {k: v for k, v in record["look"].items() if k != "coat"}
            if reference is not None and unchanged != reference:
                raise AssertionError("La identidad, geometría, pose, cámara o iluminación ha variado")
            reference = unchanged
            report["frames"][str(coat)] = record
    if errors:
        raise RuntimeError(errors)
    (output / "report.json").write_text(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("html", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    capture(args.html, args.output)
