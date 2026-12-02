"""Capture the normal player and the seeded Mercado pedestrian with the game's WebGL renderer."""

import argparse
import base64
import json
from hashlib import sha256
from pathlib import Path

from PIL import Image, ImageChops

from capture_market_pedestrian import SETUP, launch_options, load_page, sync_playwright


def capture(html, output, diagnostic=False):
    raw = html.read_bytes()
    output.mkdir(parents=True, exist_ok=True)
    report = {"htmlSha256": sha256(raw).hexdigest(), "frames": {}}
    errors = []
    with sync_playwright() as pw, pw.chromium.launch(**launch_options()) as browser:
        page = load_page(browser, raw.decode(), errors)
        report["environment"] = page.evaluate(SETUP)
        report["environment"].pop("clips")
        report["outfits"] = page.evaluate("""async () => {
          const r=DC_APP.renderer,supported=Object.hasOwn(DC.Appearance.default(),'outfit');
          if(!supported)return {supported:false};
          await r.playerOutfitReady;
          if(!r.playerOutfitLoaded)throw Error('Embedded player outfit failed to load');
          return {supported,loaded:true,default:DC.Appearance.default().outfit};
        }""")
        report["version"] = page.locator('meta[name="application-version"]').get_attribute("content")
        report["stage"] = page.evaluate(
            Path(__file__).with_name("player_comparison_stage.js").read_text()
        )
        report["chromium"] = browser.version
        draws = {}

        def render(name, **opts):
            frame = page.evaluate("opts => playerCompare.frame(opts)", opts)
            png = base64.b64decode(frame.pop("png"))
            (output / (name + ".png")).write_bytes(png)
            keys = frame.pop("geometry")
            inventory = json.dumps(keys, sort_keys=True)
            if inventory not in draws:
                draws[inventory] = f"cast{len(draws)}"
            report["frames"][name] = {
                **frame,
                "drawSet": draws[inventory],
                "pngSha256": sha256(png).hexdigest(),
            }
            print(name, flush=True)

        if diagnostic and report["outfits"]["supported"]:
            render("front-standard", view="front", who="player", profile="standard")
            render("clothes-urban", view="clothes", who="player")
            render("street", profile="standard")
            render("back", view="back")
            render("street-fit", profile="standard", outfit=1)
            render("front-resident", view="front", who="resident")
        else:
            render("street", profile="standard")
            render("front-standard", view="front", who="player")
            render("front-resident", view="front", who="resident")
            if report["outfits"]["supported"]:
                render("back", view="back", profile="standard")
                render("street-fit", profile="standard", outfit=1)
                render("back-fit", view="back", profile="standard", outfit=1)
                page.evaluate("() => playerCompare.setProfile('standard')")
        if not diagnostic:
            render("street-without-player", omit="player")
            render("street-without-resident", omit="resident")
            for key in ("standard", "dark", "fair"):
                for view in ("front", "threeQuarter", "clothes"):
                    if key == "standard" and view == "front":
                        continue
                    render(f"{view}-{key}", view=view, who="player", profile=key)
            if report["outfits"]["supported"]:
                for key in ("standard", "dark", "fair"):
                    render(f"clothes-fit-{key}", view="clothes", who="player", profile=key, outfit=1)
            for view in ("threeQuarter", "clothes"):
                render(f"{view}-resident", view=view, who="resident", profile="fair")
            # Both actors advance with the normal 60 Hz simulation and a 15 fps camera.
            page.evaluate("() => playerCompare.startMotion()")
            for i in range(25):
                if i:
                    page.evaluate("() => playerCompare.walkTicks(4)")
                if report["outfits"]["supported"] and i in (0, 6, 12, 18, 24):
                    render(f"fit-walk-{i:02}", profile="standard", outfit=1)
                render(f"walk-{i:02}", profile="standard")
            for name in ("player", "resident"):
                base = Image.open(output / "street.png").convert("RGB")
                control = Image.open(output / f"street-without-{name}.png").convert("RGB")
                bands = ImageChops.difference(base, control).split()
                difference = ImageChops.lighter(ImageChops.lighter(bands[0], bands[1]), bands[2])
                mask = difference.point(lambda u: 255 if u > 6 else 0)
                area = mask.histogram()[255]
                if area < 2500:
                    raise RuntimeError(f"{name} has insufficient visible pixels: {area}")
                report.setdefault("visiblePixels", {})[name] = {
                    "area": area,
                    "bounds": mask.getbbox(),
                    "threshold": 6,
                }
        native = page.evaluate("() => playerCompare.sources")
        report["linkedPrograms"] = [
            [{"type": s["type"], "sha256": sha256(s["source"].encode()).hexdigest()} for s in program]
            for program in native
        ]
        report["drawSets"] = {idx: json.loads(parts) for parts, idx in draws.items()}
        if errors:
            raise RuntimeError(errors)
    (output / "report.json").write_text(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--html", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--diagnostic", action="store_true")
    args = parser.parse_args()
    capture(args.html, args.output, args.diagnostic)
