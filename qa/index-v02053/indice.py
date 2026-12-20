"""El índice derecho durante la recarga y la pulsación en WebGL 2."""
import argparse
import base64
from hashlib import sha256
import json
from pathlib import Path
import struct
import sys

from playwright.sync_api import sync_playwright

ROOT = Path.cwd()
sys.path.insert(0, str(ROOT/'qa/reload-v02048'))
import tomas

IDS = ['rifle', 'smg', 'sniper', 'gauss', 'emp']
TICKS = [0, 1, 2, 3, 5, 6, 7, 10, 18]
VIEWS = {
    'perfil': ([.28, -.067, .04], [.04, -.067, .036]),
    'bajo': ([.21, -.164, .188], [.04, -.067, .036]),
    'pulsacion': ([.225, -.074, .043], [.04, -.073, .034]),
    'apoyo': ([-.425, .05, .152], [-.027, -.045, .066]),
    'plano': ([.86, -.142, .67], [.04, -.067, .036]),
}


def cases(profiles, mode):
    presets = dict(tomas.cases(profiles))

    def shot(name, item, view, tick=None):
        actor = presets[name+'_perfil']
        return dict(actor, tick=tick, eye=VIEWS[view][0], target=VIEWS[view][1], view=view,
                    sample=dict(actor['sample'], weapon=item, aim=1, reload=.52 if tick is None else 0))

    if mode == 'apoyo':
        yield 'tambor_52', shot('nomada', 'revolver', 'apoyo')
        return
    if mode == 'revolver':
        for tick in [0, 5]:
            yield f'revolver_{tick}', shot('nomada', 'revolver', 'perfil', tick)
        return
    for item in IDS:
        actor = 'aurora' if item in ('gauss', 'emp') else 'nomada'
        yield f'{item}_perfil', shot(actor, item, 'perfil')
    yield 'rifle_plano', shot('aurora', 'rifle', 'plano')
    yield 'rifle_bajo', shot('nomada', 'rifle', 'bajo')
    shot13 = shot('nomada', 'rifle', 'perfil')
    shot13['sample']['reload'] = .13
    yield 'rifle_13', shot13
    for tick in TICKS:
        yield f'paso{tick}', shot('nomada', 'rifle', 'pulsacion', tick)


def stage():
    source = tomas.setup()
    charge = """if(spec.reload){e.reloading=(1-spec.reload)*D.Equipment.get(spec.weapon).reload;e.reloadId=spec.weapon;}"""
    setup = """
   e.handling.longarmAim=1;
   s.weaponEffects=[];s.weaponMarks=[];s.weaponRng=D.rng(17821);
   if(spec.reload){
    e.ammo[spec.weapon].loaded--;
    if(!s.reloadWeapon())throw Error('Inicio de recarga fallido');
    e.reloading*=1-spec.reload;
   }else for(let i=0;i<c.tick;i++){
    s.time+=1/60;
    s.equipmentStep(1/60,{aim:true,fire:i<5,firePressed:i===0});
   }"""
    render = """
  const pose=D.WeaponHandling.present(s,r.handlingActor(s));
  // El renderer aplica el desnivel de la calle al final, después de calcular el agarre.
  const p=q=>pose.point(...q).map((v,i)=>v-(i===1?.042:0));
  r.camera.eye=p(c.eye);r.camera.target=p(c.target);
  let mount,magazine;
  const draw=r.drawEquipment;
  r.drawEquipment=function(sim,m,e){
    mount={origin:m.origin,axes:[[1,0,0],[0,1,0],[0,0,1]].map(v=>m.direction(v)),grip:m.grips.R};
    const origin=m.partPoint('magazine',[0,0,0]);
    const axes=[[1,0,0],[0,1,0],[0,0,1]].map(q=>m.partPoint('magazine',q).map((v,i)=>v-origin[i]));
    magazine={origin,axes};
    return draw.call(this,sim,m,e);
  };
  try{r.render(s);r.gl.finish();}finally{r.drawEquipment=draw;}
  """
    for old, new in [
        (charge, setup), ("D.Equipment.get('pistol').reload", "D.Equipment.get(spec.weapon).reload"),
        ('r.render(s);r.gl.finish();', render), ("if(spec.weapon==='rifle'&&", "if(!c.tick&&spec.weapon==='rifle'&&"),
        ('return {glError,', '''return {mount,magazine,time:s.time,loaded:s.equipment.ammo[spec.weapon].loaded,
        trigger:s.equipment.handling.triggerWeight,shots:s.equipment.shots,glError,''')
    ]:
        assert source.count(old) == 1, old
        source = source.replace(old, new)
    return source


FRAME = """c=>{
 const r=DC_APP.renderer,m=DCCharacterBenchmark.applyCase(c),e=r.equipmentStats;
 const item=c.sample.weapon,def=DC.Equipment.get(item);
 if(m.selected!==item||e.selected!==item||!m.storageUntouched||!m.liveSimulationUntouched||
    m.actors!==1||m.characterLOD[0]!==1||m.glError||!m.mount||!r.playerOutfitLoaded||
    m.aimWeight!==1||!r.gl.isTexture(r.handDetailTexture))throw Error('Escena incorrecta');
 if(c.tick===null){
   if(e.phase!=='Recargar'||m.reloadId!==item||Math.abs(m.progress-c.sample.reload)>1e-8||
      m.loaded!==def.mag-1||m.shots!==0||m.trigger!==0)throw Error('Recarga inesperada');
 }else{
   if(m.reloadId||m.shots!==Number(c.tick>0)||m.loaded!==def.mag-m.shots||
      !['Apuntar','Recuperar'].includes(e.phase))throw Error('Pulsación inesperada');
 }
 const dq=DC.DualQuaternion.pack(r.heroPalette),R=DC.SkinRig;
 // Cajas de SPEC-029 en el marco local del objeto. Corroborar sus ocho
 // esquinas contra la geometría que el renderer carga para el mismo equipo.
 const boxes={
   trigger:{center:[0,-.055,.052],size:[.026,.065,.024]},
   guard:{center:[0,-.086,.066],size:[.059,.019,.11]},
   magazine:{center:[0,-.135,.12],size:[.058,.18,.095]},
 };
 // Para el revólver, leer el centro del tambor en el aro de la propia malla.
 const geometry=DC.EquipmentGeometry.build(item);
 const gaps={},points={};
 let drumY=null;
 if(item==='revolver'){
   delete boxes.magazine;
   const rims=[];
   for(const {data,role} of geometry)if(role==='body'){
     for(let i=0;i<data.length;i+=8){
       const [x,y,z]=data.subarray(i,i+3);
       if(Math.abs(Math.abs(z-.08)-.045)<1e-7){
         rims.push([x,y,z]);
         if(Math.abs(x-.057)<1e-7)drumY=y;
       }
     }
   }
   if(drumY===null)throw Error('Falta el aro del tambor');
   for(let j=0;j<16;j++)for(const plane of [.035,.125]){
     const a=j*Math.PI/8;
     if(!rims.some(([x,y,z])=>Math.hypot(x-.057*Math.cos(a),y-drumY-.057*Math.sin(a),z-plane)<1e-7))
       throw Error('Tambor inesperado');
   }
   gaps.drum=Infinity;
 }
 // Distancia a un prisma de dieciséis caras laterales. Simetría respecto al centro
 // de la cara más cercana. El borde se incluye al limitar la coordenada tangencial.
 function drumDistance([x,y,z]){
   const a=Math.PI/16;
   const h=y-drumY,angle=Math.atan2(h,x),normal=(2*Math.floor(angle/(2*a))+1)*a;
   const u=x*Math.cos(normal)+h*Math.sin(normal)-.057*Math.cos(a);
   const v=Math.abs(-x*Math.sin(normal)+h*Math.cos(normal))-.057*Math.sin(a);
   const radial=v>0?Math.hypot(u,v):u,axial=Math.abs(z-.08)-.045;
   return 1000*(Math.hypot(Math.max(0,radial),Math.max(0,axial))+Math.min(0,Math.max(radial,axial)));
 }
 for(const [id,{center,size}] of Object.entries(boxes)){
   const corners=new Set();
   for(const {data,role} of geometry){
     if(role!==(id==='magazine'?'magazine':'body'))continue;
     for(let i=0;i<data.length;i+=8){
       const delta=center.map((v,j)=>data[i+j]-v);
       if(delta.every((v,j)=>Math.abs(Math.abs(v)-size[j]/2)<1e-7))corners.add(delta.map(Math.sign).join());
     }
   }
   if(corners.size!==8)throw Error('Caja inesperada en '+id);
   gaps[id]=Infinity;
 }
 for(const part of [DC.PlayerHands.skin,DC.PlayerHands.nails]){
   const a=DC.Realism.decode(part);
   for(let i=0;i<a.length;i+=16){
     const left=c.view==='apoyo';
     if(left!==(a[i]<0))continue;
     const b=a.subarray(i+8,i+12),w=a.subarray(i+12,i+16);
     const bone=R.bones[b[w.indexOf(Math.max(...w))]][0];
     if(!left&&!/^index[012]R$/.test(bone))continue;
     const v=DC.DualQuaternion.transform(dq,a.subarray(i,i+3),b,w);
     const world=v.map((n,j)=>n+[4,r.motionDebug.rootY,36][j]);
     if(drumY!==null){
       const d=world.map((n,j)=>n-m.mount.origin[j]);
       const gap=drumDistance(m.mount.axes.map(u=>DC.dot(u,d)));
       if(gap<gaps.drum){gaps.drum=gap;points.drum={bone,world};}
     }
     for(const [id,{center,size}] of Object.entries(boxes)){
       const frame=id==='magazine'?m.magazine:m.mount;
       const delta=world.map((n,j)=>n-frame.origin[j]);
       const local=frame.axes.map(u=>DC.dot(u,delta));
       const q=local.map((v,j)=>Math.abs(v-center[j])-size[j]/2);
       const gap=1000*(Math.hypot(...q.map(t=>Math.max(0,t)))+Math.min(0,Math.max(...q)));
       if(gap<gaps[id]){
         gaps[id]=gap;
         points[id]={bone,world};
       }
     }
   }
 }
 if(!Object.values(gaps).every(Number.isFinite))throw Error('Faltan vértices de la mano');
 return {png:r.canvas.toDataURL('image/png').split(',')[1],camera:m.camera,
   bones:Array.from(r.heroPalette),rootY:r.motionDebug.rootY,skin:r.dynamic.hero_skin.slice(),
   selected:m.selected,visible:e.selected,loaded:m.loaded,glError:m.glError,trigger:m.trigger,
   stage:e.phase,mount:m.mount,magazine:m.magazine,shots:m.shots,time:m.time,
   reloadId:m.reloadId,progress:m.reloadId?m.progress:0,drumY:drumY??undefined,points,gaps};
}"""


def capture(html, root, mode):
    raw = html.read_bytes()
    errors = []
    with sync_playwright() as playwright, playwright.chromium.launch(**tomas.captura.launch_options()) as browser:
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
        page.add_script_tag(content=stage())
        # La escena y la simulación se inicializan por lote. Compartir la sesión
        # de Chromium conserva la caché de sombreadores entre las tres series.
        for kind in (['', 'revolver', 'apoyo'] if mode == 'todos' else [mode]):
            output = root.with_name(root.name+'-'+kind) if kind else root
            output.mkdir(parents=True, exist_ok=False)
            env = dict(browser=browser.version, **page.evaluate('DCCharacterBenchmark.init()'))
            version = page.locator('meta[name="application-version"]').get_attribute('content')
            report = dict(html=sha256(raw).hexdigest(), environment=env, version=version, frames=[])
            print(version, env, flush=True)
            profiles = page.evaluate('Object.fromEntries(DC.Appearance.presets.map(p=>[p.id,p.look]))')
            for key, case in cases(profiles, kind):
                row = page.evaluate(FRAME, case)
                png = base64.b64decode(row.pop('png'))
                assert struct.unpack('>II', png[16:24]) == (720, 624) and not errors, errors
                (output / (key+'.png')).write_bytes(png)
                report['frames'].append(dict(key=key, section=case['view'], tick=case['tick'],
                                             case=case,
                                             sha256=sha256(png).hexdigest(), **row))
                print(key, row['trigger'], row['gaps'], flush=True)
                (output/'parcial.json').write_text(json.dumps(report, allow_nan=False)+'\n')
            (output/'parcial.json').rename(output/'report.json')
    assert not errors, errors


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('html', type=Path)
    parser.add_argument('output', type=Path)
    mode = parser.add_mutually_exclusive_group()
    for name in ['revolver', 'apoyo', 'todos']:
        mode.add_argument('--'+name, dest='mode', action='store_const', const=name)
    args = parser.parse_args()
    capture(args.html, args.output, args.mode)
