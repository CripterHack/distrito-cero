"""Measure the visible ocular surfaces while the actual player blinks in WebGL.

DC_QA_BROWSER=/usr/bin/chromium python3 tools/qa/capture_player_eyes.py --html index.html --output artifacts/player-eyes
"""
import argparse
import base64
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path

import numpy as np
from PIL import Image
from playwright.sync_api import sync_playwright

from capture_market_pedestrian import launch_options, load_page


SETUP = """async () => {
  const app=DC_APP, r=app.renderer;
  app.stopFrame();qaStopFrames();window.requestAnimationFrame=()=>0;
  const s=new DC.Simulation(new DC.World(1337));
  const {x,z}=s.peds.find(n=>n.visualModel==='mercado-higgsfield');
  const preset=DC.Appearance.presets.find(p=>p.id==='nomada');
  s.setIdentity(preset.name,preset.look);
  s.free=true;s.wanted=s.heat=0;s.dynamics.props=[];
  s.cars.forEach((c,i)=>Object.assign(c,{x:5000+i*6,z:5000,driver:null}));
  s.peds.forEach(n=>{n.hidden=true;});
  Object.assign(s.player,{x,z,y:0,yaw:0,walk:0,moveSpeed:0,car:null,crouch:0});
  await Promise.all([r.humanReady,r.marketPedReady,r.mercadoReady]);
  r.quality='high';r.world=s.world;r.previewStudio=false;r.previewSize={width:450,height:435};
  r.resize();r.daylight=.82;r.rain=r.bloom=0;
  s.world.focus(x,z,1);r.resetSectors();r.syncSectors(100);
  const target=[x,(r.playerSurface(x,z).lift||0)+1.65,z+.022];
  const initial=JSON.stringify(app.sim.serialize()),storage=JSON.stringify([...qaCharacterStorage]);
  const add=r.add.bind(r);
  const eyes=['hero_eye','hero_iris','hero_pupil'];
  let omit=[];
  r.add=function(list,key,...rest){if(!omit.includes(key))return add(list,key,...rest);};
  window.captureEyes=(time,skip)=>{
    omit=skip;s.time=time;
    r.motionTracker.clear();r.motionScene=s;r.frame=0;r.lightTime=-1;r.lightVP=null;
    r.camera.eye=[x,target[1]+.023,target[2]+.75];
    r.camera.target=target;r.camera.initialized=true;r.fovOverride=.49;r.render(s);r.gl.finish();
    if(!r.meshes.hero_face.dynamicCount||!eyes.every(key=>!!r.meshes[key].dynamicCount===!omit.includes(key)))
      throw Error('Expected native player head and controlled ocular draws');
    if(r.gl.getError()||r.gl.isContextLost()||JSON.stringify(app.sim.serialize())!==initial
       ||JSON.stringify([...qaCharacterStorage])!==storage)throw Error('Invalid capture state');
    return r.canvas.toDataURL('image/png').split(',')[1];
  };
  return {width:r.canvas.width,height:r.canvas.height,seed:1337,x,z,target,fov:.49,daylight:r.daylight};
}"""


def capture(page, ms, skip):
    payload = page.evaluate("([t,skip])=>captureEyes(t,skip)", [ms / 1000, skip])
    return Image.open(BytesIO(base64.b64decode(payload))).convert("RGB")


def difference(before, after):
    delta = np.abs(np.asarray(before, dtype=np.int16) - np.asarray(after, dtype=np.int16))
    return int((delta.max(axis=-1) > 5).sum())


def run(html, output):
    raw = html.read_bytes()
    output.mkdir(exist_ok=False, parents=True)
    eyes = ["hero_eye", "hero_iris", "hero_pupil"]
    report = {"htmlSha256": sha256(raw).hexdigest(), "visibleEyePixels": {}, "surfacePixels": {}}
    with sync_playwright() as playwright, playwright.chromium.launch(**launch_options()) as browser:
        errors = []
        page = load_page(browser, raw.decode(), errors)
        report["camera"] = page.evaluate(SETUP)
        for ms in [0, 29, 48, 66, 85, 105, 120, 145, 170]:
            full = capture(page, ms, [])
            hidden = capture(page, ms, eyes)
            report["visibleEyePixels"][ms] = difference(full, hidden)
            full.save(output / f"blink-{ms:03d}.png")
        full = capture(page, 1000, [])
        for eye in eyes:
            report["surfacePixels"][eye] = difference(full, capture(page, 1000, [eye]))
        assert not errors, errors
    (output / "mediciones.json").write_text(json.dumps(report, indent=2) + "\n")
    visible = list(report["visibleEyePixels"].values())
    assert visible[0] > 0 and visible[-1] > 0 and visible[4] == 0, "Eyes fail to close or reopen"
    assert all(a > b for a,b in zip(visible[:4],visible[1:5])), "Lid coverage should increase on closing"
    assert all(a < b for a,b in zip(visible[4:-1],visible[5:])), "Lid coverage should decrease on opening"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--html", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    run(args.html, args.output)
