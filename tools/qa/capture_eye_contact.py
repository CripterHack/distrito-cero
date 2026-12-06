"""Compare native ocular shading in controlled Mercado portraits and measure visible eye materials.

Capture each HTML with --html and --output. Compare the two output folders using
compare_eye_contact.py. The color pass uses the
unmodified HTML. A separate diagnostic page labels the visible native materials.
"""
import argparse
import base64
import json
from hashlib import sha256
from pathlib import Path

from playwright.sync_api import sync_playwright

from capture_market_pedestrian import SETUP, launch_options, load_page

# Override only the final fragment output, after normal cutouts and depth testing.
# Black is background, red is sclera, green is iris and blue is pupil. A second
# page keeps the instrumentation out of the ordinary color and lighting pass.
MATERIAL_IDS = """(() => {
  const proto=WebGL2RenderingContext.prototype, native=proto.shaderSource;
  proto.shaderSource=function(shader,code) {
    if(code.includes('uniform sampler2D uSkinAlbedo') && code.includes('out vec4 frag;')) {
      const end=code.lastIndexOf('}');
      code=code.slice(0,end)+`
        frag.rgb=vec3(0.);
        if(vMaterial==34) frag.rgb=dot(vColor.rgb,vec3(1.))>.12 ? vec3(1.,0.,0.) : vec3(0.,0.,1.);
        if(vMaterial==41) frag.rgb=vec3(0.,1.,0.);
      `+code.slice(end);
    }
    return native.call(this,shader,code);
  };
})();"""

PORTRAIT = """async () => {
  const {r,sim,ped,live,storage}=marketQA;
  await r.playerOutfitReady;
  r.quality='high';r.previewSize={width:430,height:410};r.resize();
  r.rain=r.bloom=0;
  const p=sim.player,ground=r.playerSurface(p.x,p.z).lift;
  let gazeTime=null;
  const nativeDraw=r.drawMeshes;
  r.drawMeshes=function(...args){
    const original=r.currentTime;
    if(gazeTime!==null)r.currentTime=gazeTime;
    try{return nativeDraw.apply(this,args);}finally{r.currentTime=original;}
  };
  function rgbaIds(){
    const gl=r.gl,{w,h,fb}=r.scene,raw=new Uint8Array(w*h*4);
    gl.bindFramebuffer(gl.FRAMEBUFFER,fb);
    gl.readPixels(0,0,w,h,gl.RGBA,gl.UNSIGNED_BYTE,raw);
    gl.bindFramebuffer(gl.FRAMEBUFFER,null);
    const canvas=document.createElement('canvas');canvas.width=w;canvas.height=h;
    const ctx=canvas.getContext('2d'),data=ctx.createImageData(w,h);
    for(let y=0;y<h;y++)data.data.set(raw.subarray(y*w*4,(y+1)*w*4),(h-1-y)*w*4);
    ctx.putImageData(data,0,0);
    return canvas;
  }
  window.eyeContact=({skin,eyes=DC.Appearance.default().eyes,angle,light,time,ids,resident,gaze,fov=.48})=>{
    sim.setIdentity('Retrato',Object.assign(DC.Appearance.default(),{skin,eyes}));
    // To isolate a fixation, freeze the identical 1 s skeleton and change only
    // the visual clock during native draws. Shadows see the same ocular pose.
    gazeTime=gaze?time/1000:null;
    sim.time=gaze?1:time/1000;
    r.daylight=light;r.frame=0;r.lightTime=-1;r.lightVP=null;
    r.motionTracker.clear();r.motionScene=sim;
    const actor=resident?ped:p,distance=.63;
    const center=[actor.x,ground+(resident?1.695:1.655),actor.z+.018];
    const rad=angle*Math.PI/180;
    r.camera.eye=[center[0]+Math.sin(rad)*distance,center[1]+.012,center[2]+Math.cos(rad)*distance];
    r.camera.target=center;r.camera.initialized=true;r.fovOverride=fov;
    r.render(sim);r.gl.finish();
    if(!r.meshes.hero_eye.dynamicCount||!r.meshes.hero_iris.dynamicCount||
       !r.meshes.hero_pupil.dynamicCount||!r.meshes.marketPed0.dynamicCount)
      throw Error('Missing native player ocular surface or resident');
    const canvas=ids?rgbaIds():r.canvas;
    if(r.gl.getError()||r.gl.isContextLost()||JSON.stringify(DC_APP.sim.serialize())!==live||
       JSON.stringify([...qaCharacterStorage])!==storage)throw Error('Invalid native capture state');
    return canvas.toDataURL('image/png').split(',')[1];
  };
  return {dimensions:[r.canvas.width,r.canvas.height],player:[p.x,p.z],resident:[ped.x,ped.z],
     targetGround:ground,angleDegrees:[0,35],fov:.48,distance:.63,eyeLift:.012,
     playerHeight:1.655,residentHeight:1.695,targetZOffset:.018,
     sunDirection:r.sun,daylight:[.82,.18],seed:sim.world.seed};
}"""

TONES = {"trigo": 1, "ebano": 4, "marfil": 5}
LIGHT = {"dia": .82, "tarde": .18}
TIMES = (0, 48, 85, 120, 170)
OPEN_TIME = 1000
GAZE = (2390, 2590)


def captures(folder, html):
    folder.mkdir(parents=True, exist_ok=True)
    data = html.read_bytes()
    report = {"htmlSha256": sha256(data).hexdigest()}
    errors = []
    with sync_playwright() as pw, pw.chromium.launch(**launch_options()) as browser:
        for ids in (False, True):
            page = load_page(browser, data.decode(), errors, fault=MATERIAL_IDS if ids else "")
            page.evaluate(SETUP)
            stage = Path(__file__).with_name("player_comparison_stage.js").read_text()
            page.evaluate(stage)
            environment = page.evaluate(PORTRAIT)
            if not ids:
                report["camera"] = environment
            elif environment != report["camera"]:
                raise ValueError("Different camera between diagnostics and native pass")

            def save(name, tone, angle, light, time=OPEN_TIME, resident=False, gaze=False):
                options = dict(skin=TONES[tone], angle=angle, light=LIGHT[light], time=time, ids=ids,
                               resident=resident, gaze=gaze)
                png = page.evaluate("opts => eyeContact(opts)", options)
                (folder / (name + ".png")).write_bytes(base64.b64decode(png))
                print(name, flush=True)

            # Skin pigment, light level and material changes do not move the eye.
            # Each mask comes from the same HTML revision as its native portraits.
            for angle in (0, 35):
                if ids:
                    save(f"id-{angle}", "ebano", angle, "dia")
                else:
                    for light in LIGHT:
                        for tone in ("ebano", "trigo", "marfil"):
                            save(f"{tone}-{angle}-{light}", tone, angle, light)
                        save(f"residente-{angle}-{light}", "trigo", angle, light, resident=True)
            for ms in TIMES:
                save(f"{'id' if ids else 'blink'}-t{ms}", "ebano", 0, "dia", ms)
            for ms in GAZE:
                save(f"{'id' if ids else 'gaze'}-g{ms}", "ebano", 0, "dia", ms, gaze=True)
            page.close()
        report["chromium"] = browser.version
    if errors:
        raise RuntimeError(errors)
    (folder / "captura.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--html", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    opts = p.parse_args()
    captures(opts.output, opts.html)
