"""Walk Aurora around the market resident using the original save and the game's inputs."""
import argparse
import base64
import hashlib
import json
import math
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

from PIL import Image, ImageStat
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / 'tools/qa'), str(ROOT / 'tests')]
from check_saved_wardrobe import VISIT, VISIT_SHA, activate, open_game
from native_support import game_origin
from player_identity_browser import frame, import_file, pause
from qa_support import launch_options

READ = """() => {
  const a=DC_APP, s=a.sim, r=a.renderer, p=s.player, n=s.peds.find(n=>n.visualModel==='mercado-higgsfield');
  const dx=p.x-n.x, dz=p.z-n.z, q=r.project(n.x,n.groundY+1.71,n.z);
  const lod=[0,1].find(i=>r.meshes['marketPed'+i].dynamicCount===1);
  if(lod===undefined) throw Error('Resident instance missing');
  const g=r.gl, data=new Float32Array(16);
  g.bindBuffer(g.ARRAY_BUFFER,r.meshes['marketPed'+lod].dynamicBuffer);
  g.getBufferSubData(g.ARRAY_BUFFER,0,data);
  const slot=Math.round(data[15])-200, head=slot*DC.SkinRig.paletteStride+4*16;
  const bodyYaw=data[3], faceYaw=bodyYaw+Math.atan2(r.posePixels[head+8],r.posePixels[head+10]);
  const debug=g.getExtension('WEBGL_debug_renderer_info');
  return {mode:a.mode,time:s.time,player:[p.x,p.z],resident:[n.x,n.z],residentId:n.personId,
    faceYaw,faceAzimuth:DC.wrap(Math.atan2(dx,dz)-faceYaw),playerRange:Math.hypot(dx,dz),
    cameraYaw:r.camera.yaw,projectedHead:[q[0],q[1],q[3]],inFrame:q[3]>0&&Math.abs(q[0])<1&&Math.abs(q[1])<1,
    lod,instances:r.meshes.marketPed0.dynamicCount+r.meshes.marketPed1.dynamicCount,material:data[7],
    gpuGazeM:data[8]-1,actorGazeM:r.marketPedMotion.get(n)?.gaze??null,glError:g.getError(),
    renderer:debug?g.getParameter(debug.UNMASKED_RENDERER_WEBGL):g.getParameter(g.RENDERER),
    resolution:[r.canvas.width,r.canvas.height],quality:r.quality,seed:s.world.seed};
}"""


def sha(data):
    return hashlib.sha256(data).hexdigest()


def camera_heading(page, target):
    yaw = page.evaluate('DC_APP.renderer.camera.yaw')
    difference = (target-yaw+math.pi) % (2*math.pi)-math.pi
    pixels = round(-difference/.006)
    start = 800 if pixels < 0 else 260
    page.mouse.move(start, 380)
    page.mouse.down()
    page.mouse.move(start+pixels, 380, steps=4)
    page.mouse.up()
    actual = page.evaluate('DC_APP.renderer.camera.yaw')
    assert abs((target-actual+math.pi) % (2*math.pi)-math.pi) < .004


def walk(page, keys, ticks):
    for key in keys:
        page.keyboard.down(key)
    try:
        page.evaluate("""ticks=>{
          const a=DC_APP;
          if(a.mode!=='play') throw Error('Expected live player input');
          for(let i=0;i<ticks;i++) {
            a.sim.step(1/60,a.input());
            a.renderer.updateCamera(a.sim,1/60,{look:true});
          }
          a.processEvents();
          a.renderer.render(a.sim);
        }""", ticks)
    finally:
        for key in reversed(keys):
            page.keyboard.up(key)


def run(html, out, active):
    raw = html.read_bytes()
    saved = json.loads(VISIT.read_bytes())
    assert sha(VISIT.read_bytes()) == VISIT_SHA
    out.mkdir(parents=True,exist_ok=True)
    samples, errors, external = {}, [], []
    with TemporaryDirectory() as folder, sync_playwright() as pw:
        site = Path(folder)
        (site/'index.html').write_bytes(raw)
        with game_origin(site) as origin, pw.chromium.launch(**launch_options()) as browser:
            context=browser.new_context(viewport={'width':1100,'height':720},reduced_motion='reduce')
            context.add_init_script('''const stopAfterBoot=setInterval(()=>{
              if(!window.DC_APP)return;
              DC_APP.stopFrame();
              DC_APP.scheduleFrame=()=>{};
              clearInterval(stopAfterBoot);
            },10);''')
            page=open_game(context,origin,len(raw),sha(raw),errors,external)
            activate(page,'#landingSaves')
            import_file(page,VISIT,1)
            activate(page,'.save-card .slot-load')
            assert page.evaluate('DC_APP.getStore().active().data.identity') == saved['data']['identity']
            if page.locator('#tutorial').is_visible():
                activate(page,'#dismissTutorial')
            # Initialize the actual street camera at the saved time before the first read.
            page.evaluate('DC_APP.loop(DC_APP.last)')
            def record(label):
                sample=page.evaluate(READ)
                assert sample['inFrame'] and sample['glError']==0 and sample['instances']==1 and sample['material']==52, sample
                samples[label]=sample
                print(label, round(sample['faceAzimuth'],3), round(1000*sample['gpuGazeM'],3),flush=True)
            record('llegada')
            camera_heading(page,0)
            walk(page,['w','Shift'],72)
            camera_heading(page,math.pi)
            walk(page,[],12)
            walk(page,['d'],25)
            walk(page,[],8)
            record('primer-lado')
            pause(page)
            page.keyboard.down('d')
            try:
                page.evaluate('''() => {const a=DC_APP;for(let i=0;i<12;i++)a.loop(a.last+100);}''')
            finally:
                page.keyboard.up('d')
            record('pausa')
            page.keyboard.press('Escape')
            assert page.evaluate('DC_APP.mode') == 'play'
            walk(page,['a'],52)
            walk(page,[],8)
            record('segundo-lado')
            # Draw again at exactly the same simulation time before copying the canvas.
            capture=page.evaluate("""()=>{const a=DC_APP,r=a.renderer;r.render(a.sim);r.gl.finish();
              return r.canvas.toDataURL('image/png').split(',')[1];}""")
            image_file=out/'visita.png'
            image_file.write_bytes(base64.b64decode(capture))
            with Image.open(image_file) as im:
                assert list(im.size)==samples['segundo-lado']['resolution'] and min(ImageStat.Stat(im.convert('RGB')).stddev)>4
            walk(page,['w','Shift'],90)
            camera_heading(page,0)
            walk(page,[],36)
            record('detras')
            look=[]
            frame(page,'Aurora',saved['data']['identity']['look'],False,look)
            assert page.evaluate('DC_APP.sim.serialize().identity') == saved['data']['identity']
            assert page.evaluate('DC_APP.getStore().active().data.identity') == saved['data']['identity']
            version=page.evaluate('DC.BuildInfo.version')
            browser_version=browser.version
    assert not external and not errors, (external,errors)
    start,first,frozen,second,rear=(samples[k] for k in ('llegada','primer-lado','pausa','segundo-lado','detras'))
    assert first['faceAzimuth']>.12 and second['faceAzimuth']<-.12 and abs(rear['faceAzimuth'])>math.pi/2
    assert frozen == {**first, 'mode':'pause'} and second['time']>frozen['time']
    if active:
        assert first['gpuGazeM']>.0004 and second['gpuGazeM']<-.0004
        assert abs(start['gpuGazeM'])<.00001 and abs(rear['gpuGazeM'])<.00001
        assert all(abs(s['actorGazeM']-s['gpuGazeM']) < 1.2e-7 for s in samples.values())
    else:
        assert all(s['gpuGazeM']==0 and s['actorGazeM'] is None for s in samples.values())
    return {'version':version,'htmlSha256':sha(raw),'saveSha256':VISIT_SHA,'browser':'Chromium '+browser_version,
            'quality':first['quality'],'canvas':first['resolution'],'renderer':first['renderer'],
            'saveIdentity':saved['data']['identity'],'drawnIdentity':look[0],'samples':{
                k:{field:v for field,v in sample.items() if field not in ('renderer','resolution','quality')} for k,sample in samples.items()},
            'streetPngSha256':sha(image_file.read_bytes()),'runtimeErrors':errors,'externalRequests':external}


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--html',type=Path,required=True)
    parser.add_argument('--out',type=Path,required=True)
    parser.add_argument('--reference',action='store_true',help='Expect the fixed gaze of v0.20.36.')
    parser.add_argument('--compare',type=Path,help='Check the same walking route against a previous visit report.')
    args=parser.parse_args()
    result=run(args.html,args.out,not args.reference)
    if args.compare:
        reference=json.loads(args.compare.read_bytes())
        for stage, sample in result['samples'].items():
            for field in ('time','player','resident','faceYaw','faceAzimuth','cameraYaw','projectedHead','lod','instances'):
                assert sample[field]==reference['samples'][stage][field], (stage,field)
    (args.out/'visita.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
