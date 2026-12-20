"""Agarre del cargador largo en los cinco equipos. Captura WebGL desde la raíz del proyecto."""
import argparse
import base64
from hashlib import sha256
import json
from pathlib import Path
import struct
import sys

from playwright.sync_api import sync_playwright

ROOT = Path.cwd()
sys.path.insert(0, str(ROOT/'qa/reload-v02050'))
import capturar as base

IDS = ['rifle', 'smg', 'sniper', 'gauss', 'emp']
MACROS = ['menique', 'anular']
TICKS = [24, 30, 36, 45, 59, 76, 83, 91, 97]


def cases(profiles):
    presets = dict(base.tomas.cases(profiles))

    def pose(name, item, view, tick=None):
        actor = presets[name+'_perfil']
        amount = .52 if tick is None else tick/114
        return dict(actor, tick=tick, view=view, sample=dict(actor['sample'], weapon=item, aim=1, reload=amount))

    for view in ['borde', 'frente']:
        for item in IDS:
            yield f'{item}_{view}', pose('nomada', item, view)
    for item in IDS:
        yield f'{item}_plano', pose('aurora', item, 'plano')
    for tick in TICKS:
        yield f'paso{tick}', pose('nomada', 'rifle', 'paso', tick)
    for view in MACROS:
        yield f'rifle_{view}', pose('nomada', 'rifle', view)


def stage():
    code = base.tomas.setup()
    charge = """if(spec.reload){e.reloading=(1-spec.reload)*D.Equipment.get(spec.weapon).reload;e.reloadId=spec.weapon;}"""
    reload = """
   e.ammo[spec.weapon].loaded-=1;
   if(!s.reloadWeapon()) throw Error('Inicio de recarga fallido');
   if(c.tick===null)e.reloading*=1-spec.reload;
   else for(let i=0;i<c.tick;i++){
    s.time+=1/60;
    s.equipmentStep(1/60,{aim:true});
   }"""
    camera = """
  const pose=D.WeaponHandling.present(s,r.handlingActor(s));
  // Street lift at (4,36), also checked against the skin transform in medir.py.
  const p=(x,y,z)=>pose.partPoint('magazine',[x,y-.135,z+.12]).map((v,i)=>v-(i===1?.042:0));
  if(c.view==='borde'){
   r.camera.target=p(-.006,-.014,.049);
   r.camera.eye=p(.189,-.018,.050);
  }else if(c.view==='frente'){
   r.camera.target=p(-.013,-.013,.038);
   r.camera.eye=p(.112,-.040,.213);
  }else if(c.view==='menique'){
   r.camera.target=p(-.029,-.050,.051);
   r.camera.eye=p(-.057,-.227,.045);
  }else if(c.view==='anular'){
   r.camera.target=p(-.0008,-.0315,.0491);
   r.camera.eye=p(-.121,-.164,.0491);
  }else if(c.view==='paso'){
   r.camera.target=p(-.012,-.005,.034);
   r.camera.eye=r.camera.target.map((n,i)=>n+[.315,-.133,.256][i]);
  }else if(spec.weapon==='sniper'||spec.weapon==='smg'){
   r.camera.target=[4,1.170,36.224];
   r.camera.eye=[2.921,1.088,37.226];
  }else{
   r.camera.target=[4,1.202,36.224];
   r.camera.eye=[3.170,1.139,36.995];
  }
  """
    render = """
  let magazine;
  const draw=r.drawEquipment;
  r.drawEquipment=function(sim,m,e){
   const point=p=>m.partPoint('magazine',p),pivot=[0,-.135,.12],center=point(pivot);
   const axes=[0,1,2].map(j=>point(pivot.map((v,i)=>v+Number(i===j))).map((v,i)=>v-center[i]));
   magazine={center,axes,offsetMm:1000*Math.hypot(...m.magazine.offset)};
   return draw.call(this,sim,m,e);
  };
  try{r.render(s);r.gl.finish();}finally{r.drawEquipment=draw;}
  """
    for old, new in [
        (charge, reload), ("D.Equipment.get('pistol').reload", "D.Equipment.get(spec.weapon).reload"),
        ('r.render(s);r.gl.finish();', camera+render),
        ('return {glError,', 'return {magazine,time:s.time,loaded:s.equipment.ammo[spec.weapon].loaded,glError,')
    ]:
        assert code.count(old) == 1, old
        code = code.replace(old, new)
    return code


def frame():
    first, detail = base.FRAME.split(' const dq=')
    first = first[:first.index(' const bad=')]
    checks = """
 const item=c.sample.weapon,def=DC.Equipment.get(item);
 if(m.selected!==item||e.selected!==item||m.reloadId!==item||Math.abs(m.progress-c.sample.reload)>1e-8||
    !m.storageUntouched||!m.liveSimulationUntouched||m.actors!==1||m.characterLOD[0]!==1||m.glError||
    m.loaded!==def.mag-1||!m.magazine||!r.playerOutfitLoaded||e.phase!=='Recargar'||
    m.aimWeight!==1||!r.gl.isTexture(r.handDetailTexture))throw Error('Estado de recarga incorrecto');
 """
    assert detail.count('[.028,.040,.036]') == 1 and detail.count('selected:m.selected,') == 1
    return first+checks+' const dq='+detail.replace('[.028,.040,.036]', '[.029,.09,.0475]').replace(
        'selected:m.selected,', 'time:m.time,aim:m.aimWeight,progressActual:m.progress,selected:m.selected,')


def capture(html, output, select=cases):
    output.mkdir(parents=True, exist_ok=False)
    raw = html.read_bytes()
    errors = []
    with sync_playwright() as playwright, playwright.chromium.launch(**base.tomas.captura.launch_options()) as browser:
        page = browser.new_page(viewport={'width': 600, 'height': 520}, offline=True)
        page.on('pageerror', lambda e: errors.append(str(e)))
        page.on('request', lambda r: errors.append(r.url) if r.url.startswith(('http:', 'https:')) else None)
        page.set_content(raw.decode().replace('<script>', '<script>'+base.tomas.captura.FIX, 1), timeout=360000)
        page.wait_for_function('!!window.DC_APP', timeout=360000, polling=50)
        page.evaluate("""async()=>{
          DC_APP.stopFrame();qaStopFrames();window.requestAnimationFrame=()=>0;
          const r=DC_APP.renderer;await r.humanReady;
          if(!(await r.playerOutfitReady))throw Error('Falta la prenda');
          r.quality='high';
        }""")
        page.add_script_tag(content=stage())
        env = dict(browser=browser.version, **page.evaluate('DCCharacterBenchmark.init()'))
        version = page.locator('meta[name="application-version"]').get_attribute('content')
        report = dict(html=sha256(raw).hexdigest(), environment=env, version=version, frames=[])
        print(version, env, flush=True)
        profiles = page.evaluate('Object.fromEntries(DC.Appearance.presets.map(p=>[p.id,p.look]))')
        renderer = frame()
        for key, case in select(profiles):
            row = page.evaluate(renderer, case)
            png = base64.b64decode(row.pop('png'))
            assert struct.unpack('>II', png[16:24]) == (720, 624) and not errors, errors
            (output / (key+'.png')).write_bytes(png)
            report['frames'].append(dict(key=key, section=case['view'], tick=case['tick'],
                                         progress=case['sample']['reload'], case=case,
                                         sha256=sha256(png).hexdigest(), **row))
            print(key, row['distalMm'], flush=True)
            (output/'parcial.json').write_text(json.dumps(report, allow_nan=False)+'\n')
    assert not errors, errors
    (output/'parcial.json').rename(output/'report.json')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('html', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    capture(args.html, args.output)
