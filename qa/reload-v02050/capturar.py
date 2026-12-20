"""Dedos al extraer, insertar y devolver el cargador de la pistola en WebGL 2."""
import argparse
import base64
import json
from hashlib import sha256
from pathlib import Path
import struct
import sys

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT/'qa/return-v02049'))
from retorno import TICKS, tomas

PHASES = [24, 34, 46, 52, 68, 76, 82]
# Encuadres de recarga preparados en v0.20.49. Se mantienen al cambiar de versión.
TARGETS = [(.006, 1.139), (-.015, 1.081), (-.064, .950), (-.064, .950),
           (-.046, .999), (-.003, 1.115), (.006, 1.136)]
RENDER = """s.equipment.ammo.pistol.loaded-=3;
 if(c.tick!==null){
   if(!s.equipWeapon('rifle'))throw Error('Cambio rechazado');
   for(let i=0;i<c.tick;i++){s.time+=1/60;s.equipmentStep(1/60,{});}
 }
 let magazine;
 const draw=r.drawEquipment;
 r.drawEquipment=function(sim,m,e){
   const point=p=>m.partPoint('magazine',p),pivot=[0,-.18,-.016],center=point(pivot);
   const axes=[0,1,2].map(j=>point(pivot.map((v,i)=>v+Number(i===j))).map((v,i)=>v-center[i]));
   magazine={center,axes,offsetMm:1000*Math.hypot(...m.magazine.offset)};
   return draw.call(this,sim,m,e);
 };
 try{r.render(s);r.gl.finish();}finally{r.drawEquipment=draw;}"""
FRAME = """c=>{
 const r=DC_APP.renderer,m=DCCharacterBenchmark.applyCase(c),e=r.equipmentStats;
 const bad=c.tick===null
   ? m.selected!=='pistol'||m.reloadId!=='pistol'||Math.abs(m.progress-c.sample.reload)>1e-8
   : m.selected!=='rifle'||!e.handoff||m.reloadId!==null;
 if(bad||!m.storageUntouched||!m.liveSimulationUntouched||m.actors!==1||m.characterLOD[0]!==1||
    e.selected!==(c.tick>=34?'rifle':'pistol')||m.loaded!==9||!m.magazine||!r.playerOutfitLoaded||
    !r.gl.isTexture(r.handDetailTexture))throw Error('Estado de recarga incorrecto');
 const dq=DC.DualQuaternion.pack(r.heroPalette),R=DC.SkinRig;
 // Signed distance, in the magazine frame. The same street lift applies
 // to both drawn objects, so use the actor's unlifted origin for both here.
 const distalMm={};
 for(const digit of R.fingers.L)distalMm[digit.name]=Infinity;
 if(!c.recovery)for(const part of [DC.PlayerHands.skin,DC.PlayerHands.nails]){
   const a=DC.Realism.decode(part);
   for(let i=0;i<a.length;i+=16){
     if(a[i]>0)continue;
     const b=a.subarray(i+8,i+12),w=a.subarray(i+12,i+16);
     const bone=R.bones[b[w.indexOf(Math.max(...w))]][0];
     if(!bone.endsWith('2L'))continue;
     const name=bone.slice(0,-2),v=DC.DualQuaternion.transform(dq,a.subarray(i,i+3),b,w);
     const d=v.map((n,j)=>n+[4,r.motionDebug.rootY,36][j]-m.magazine.center[j]);
     const q=m.magazine.axes.map((u,j)=>Math.abs(DC.dot(u,d))-[.028,.040,.036][j]);
     const sd=1000*(Math.hypot(...q.map(t=>Math.max(0,t)))+Math.min(0,Math.max(...q)));
     distalMm[name]=Math.min(distalMm[name],sd);
   }
 }
 if(!c.recovery&&!Object.values(distalMm).every(Number.isFinite))throw Error('Falta una falange');
 return {png:r.canvas.toDataURL('image/png').split(',')[1],camera:m.camera,
   bones:Array.from(r.heroPalette),rootY:r.motionDebug.rootY,skin:r.dynamic.hero_skin.slice(),
   selected:m.selected,visible:e.selected,loaded:m.loaded,glError:m.glError,
   stage:e.phase,magazine:m.magazine,distalMm};
}"""


def cases(profiles):
    base = dict(tomas.cases(profiles))['nomada_perfil']
    for phase, (x, y) in zip(PHASES, TARGETS, strict=True):
        yield f'reload{phase}', dict(base, tick=None, focusX=x, height=y, focusZ=.38,
                                     distance=.325, lift=-.085, yaw=.75,
                                     sample=dict(base['sample'], reload=phase/100))
    for tick in TICKS:
        yield f'cancel{tick}', dict(base, tick=tick, focusX=-.035, height=1.135, focusZ=.34,
                                    distance=.853, lift=.015, yaw=-1.17)


def recovery(profiles):
    base = dict(tomas.cases(profiles))['nomada_perfil']
    yield 'apoyo97', dict(base, recovery=True, tick=None, focusX=.032, height=1.178, focusZ=.42,
                          distance=.29, lift=-.10, yaw=.38, sample=dict(base['sample'], reload=.97))
    for tick in (34, 35):
        yield f'paso{tick}', dict(base, recovery=True, tick=tick, focusX=.035, height=1.208,
                                  focusZ=.455, distance=.209, lift=-.213, yaw=-2.56)


def setup():
    source = tomas.setup()
    for old, new in [('r.render(s);r.gl.finish();', RENDER),
                     ('return {glError,', 'return {magazine,loaded:s.equipment.ammo.pistol.loaded,glError,')]:
        assert source.count(old) == 1
        source = source.replace(old, new)
    return source


def capture(html, out, mode):
    out.mkdir(parents=True, exist_ok=False)
    raw = html.read_bytes()
    report = dict(html=sha256(raw).hexdigest(), frames=[])
    errors = []
    with sync_playwright() as pw, pw.chromium.launch(**tomas.captura.launch_options()) as browser:
        page = browser.new_page(viewport={'width': 600, 'height': 520}, offline=True)
        page.on('pageerror', lambda e: errors.append(str(e)))
        page.on('request', lambda r: errors.append(r.url) if r.url.startswith(('http:', 'https:')) else None)
        page.set_content(raw.decode().replace('<script>', '<script>'+tomas.captura.FIX, 1), timeout=360000)
        page.wait_for_function('!!window.DC_APP', timeout=360000, polling=50)
        page.evaluate("""async()=>{
          DC_APP.stopFrame();qaStopFrames();window.requestAnimationFrame=()=>0;
          const r=DC_APP.renderer;await r.humanReady;
          if(!(await r.playerOutfitReady))throw Error('Falta la prenda');
          r.quality='high';
        }""")
        page.add_script_tag(content=setup())
        report['environment'] = dict(browser=browser.version, **page.evaluate('DCCharacterBenchmark.init()'))
        report['version'] = page.locator('meta[name="application-version"]').get_attribute('content')
        print(report['version'], report['environment'], flush=True)
        profiles = page.evaluate('Object.fromEntries(DC.Appearance.presets.map(p=>[p.id,p.look]))')
        for extra in ([True] if mode == 'only' else [False, True]):
            directory = out/'apoyo' if extra else out
            if extra:
                directory.mkdir()
            frames = []
            for key, case in (recovery if extra else cases)(profiles):
                row = page.evaluate(FRAME, case)
                png = base64.b64decode(row.pop('png'))
                assert struct.unpack('>II', png[16:24]) == (720, 624) and not errors, errors
                (directory / (key+'.png')).write_bytes(png)
                if extra:
                    del row['distalMm'], row['magazine']
                frames.append(dict(key=key, section='reload' if case['tick'] is None else 'cancel',
                                   tick=case['tick'], progress=case['sample']['reload'], case=case,
                                   sha256=sha256(png).hexdigest(), **row))
                print(key, row.get('distalMm', row['visible']), flush=True)
            (directory/'report.json').write_text(json.dumps(dict(report, frames=frames), allow_nan=False)+'\n')
    assert not errors, errors


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('html', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--only-recovery', action='store_true')
    args = parser.parse_args()
    capture(args.html, args.output, 'only' if args.only_recovery else 'all')
