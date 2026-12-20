"""Capturas del Mercado en el renderizador del juego."""
import argparse
import base64
import hashlib
import json
from pathlib import Path
import sys

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT/'tests'))
from character_benchmark import FIX
from qa_support import launch_options

SETUP = """async () => {
 const app=DC_APP;app.stopFrame();qaStopFrames();
 const r=app.renderer;
 await r.humanReady;
 if(!(await r.playerOutfitReady))throw Error('Ropa');
 if(!(await r.mercadoReady) || !(await r.marketPedReady) || r.heroFallback)throw Error('Atlas');
 r.previewStudio=false;r.quality='high';r.resize();
 const gl=r.gl,ext=gl.getExtension('WEBGL_debug_renderer_info');
 return {quality:r.quality,width:r.canvas.width,height:r.canvas.height,
   webgl:gl.getParameter(gl.VERSION),renderer:ext?gl.getParameter(ext.UNMASKED_RENDERER_WEBGL):gl.getParameter(gl.RENDERER)};
}"""


def start(browser, html):
    page = browser.new_page(viewport=dict(width=800, height=450), device_scale_factor=1)
    errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.on('request', lambda r: errors.append(r.url) if r.url.startswith(('http:', 'https:')) else None)
    raw = html.read_bytes()
    frozen = FIX + 'const firstFrame=window.requestAnimationFrame;window.requestAnimationFrame=fn=>{window.requestAnimationFrame=()=>0;return firstFrame(fn)};'
    page.set_content(raw.decode().replace('<script>', '<script>'+frozen, 1), timeout=600000)
    page.wait_for_function('!!window.DC_APP || !!document.querySelector("#error:not([hidden])")',
                           polling=100, timeout=600000)
    if not page.evaluate('!!window.DC_APP'):
        raise RuntimeError(page.locator('#errorText').text_content())
    env = dict(browser=browser.version, **page.evaluate(SETUP))
    env.update(version=page.locator('meta[name="application-version"]').get_attribute('content'),
               html=hashlib.sha256(raw).hexdigest())
    return page, env, errors


# Coordinates in metres. Camera eye and target are absolute except in the
# actor shots, which set a local offset from the person or the weapon.
def view(eye, target, fov, light, **state):
    return dict(eye=eye, target=target, fov=fov, light=light, rain=0, **state)


VIEWS = {
    'barrio': view([10.35,1.76,7.9], [7.9,1.85,20], .86, .39, street=True),
    'esquina': view([3,2,2], [18.5,5.35,17.5], .82, 1),
    'vitrinas': view([7.4,1.7,22.7], [15.4,2.7,29.7], .79, 0),
    'avenida': view([-4.5,1.8,7], [-.2,6.3,45], .87, .4),
    'asfalto': view([-4.5,.68,7], [-.2,4.2,45], .84, .15),
    'sedan': view([7.5,1.2,35.2], [4,.83,30], .516, .9, car='front'),
    'freno': view([.5,1.25,24.8], [4,.87,30], .55, .3, car='rear'),
    'nexo': view([.735,.105,.345], [0,-.032,.13], .44, .82, actor='nexo'),
    'retrato': view([.41,1.615,1.04], [0,1.566,.03], .47, .86, actor='face'),
    'residente': view([1.17,1.73,1.8], [0,1.55,0], .54, .82, actor='ped', visitor=2.4),
    **{f'carrera-{i}': view([-3,.91,1.45], [0,.965,.12], .68, .79, actor='run', ticks=i)
       for i in range(42,70,4)}
}
for wet in ('asfalto', 'freno'):
    VIEWS[wet]['rain'] = 1

DRAW = """spec=>{
 const D=DC,r=DC_APP.renderer,gl=r.gl,s=new D.Simulation(new D.World(1337)),p=s.player,e=s.equipment;
 const live=JSON.stringify(DC_APP.sim.serialize()),store=JSON.stringify([...qaCharacterStorage]);
 s.time=1.25;s.free=true;s.wanted=0;
 const ped=s.peds.find(n=>n.visualModel==='mercado-higgsfield');
 for(const n of s.peds)n.hidden=true;
 s.cars.forEach((v,i)=>Object.assign(v,{x:6000+i*6,z:6000,driver:null}));
 const c=s.cars[0],offset=(v,q)=>[v[0]+q.x,v[1],v[2]+q.z];
 let eye=spec.eye,target=spec.target;
 Object.assign(p,{x:eye[0]-6,z:eye[2]-7,y:0,car:null,yaw:0});
 if(spec.street){
  p.x=11.45;p.z=12.35;p.yaw=-.27;
  for(const [i,x,z,yaw] of [[0,4,17,0],[1,-4,25,Math.PI],[2,4,48,0]]){
   Object.assign(s.cars[i],{x,z,yaw,speed:0,parked:true});
  }
  for(const [i,x,z,yaw] of [[0,13.55,25,Math.PI],[1,13.36,33,0],[2,-13.4,43,0]]){
   Object.assign(s.peds[i],{x,z,yaw,hidden:false,moveSpeed:1.35});
  }
 }
 if(spec.car){
  const rear=spec.car==='rear';
  Object.assign(c,{x:4,z:30,yaw:0,speed:rear?-1.1:3,brake:+rear,parked:false,
                   color:[.56,.12,.044],steerAngle:.29,wheel:.7});
  p.x=9;p.z=20;
 }
 if(spec.actor){
  Object.assign(p,{x:6,z:26,yaw:0,moveSpeed:0,walk:0});
  if(spec.actor==='ped'){
   p.x=ped.x+spec.visitor;p.z=ped.z+spec.visitor;ped.hidden=false;
   eye=offset(eye,ped);target=offset(target,ped);
  }else if(spec.actor==='nexo'){
   Object.assign(e,{selected:'revolver',aimWeight:1,aiming:true});
   D.WeaponHandling.beginEquip(s).ready=1;
   e.ammo.revolver.loaded--;
   if(!s.reloadWeapon())throw Error('Recarga');
   e.reloading*=.48;
   const m=D.WeaponHandling.present(s);
   eye=m.point(...eye);target=m.point(...target);
  }else{
   if(spec.actor==='run'){
    for(let i=0;i<spec.ticks;i++)s.step(1/60,{throttle:1,sprint:true,lookYaw:0});
    if(p.moveSpeed<5.8)throw Error('Carrera');
   }
   eye=offset(eye,p);target=offset(target,p);
  }
 }
 s.syncRegion();
 if(s.world.blocked(eye[0],eye[2],.10))throw Error('Cámara en pared');
 Object.assign(r.camera,{eye,target,initialized:true});
 Object.assign(r,{world:s.world,daylight:spec.light,rain:spec.rain,bloom:1,fovOverride:spec.fov,
                  frame:0,lightTime:-1,lightVP:null,equipmentStats:{}});
 r.motionTracker.clear();r.resetSectors();r.syncSectors(100);
 const draw=gl.drawArraysInstanced,elements=gl.drawElementsInstanced;
 let calls=0,triangles=0;
 gl.drawArraysInstanced=function(mode,first,count,n){
  ++calls;triangles+=count*n/3;return draw.apply(this,arguments);
 };
 gl.drawElementsInstanced=function(mode,count,type,start,n){
  ++calls;triangles+=count*n/3;return elements.apply(this,arguments);
 };
 try {r.render(s);gl.finish();} finally {gl.drawArraysInstanced=draw;gl.drawElementsInstanced=elements;}
 if(gl.isContextLost()||gl.getError()||r.streamStats.pending||!calls)throw Error('WebGL');
 if(live!==JSON.stringify(DC_APP.sim.serialize()) || store!==JSON.stringify([...qaCharacterStorage]))
    throw Error('Partida alterada');
 return {png:r.canvas.toDataURL('image/png').split(',')[1],eye,target,triangles,calls,
         time:s.time,player:[p.x,p.z,p.yaw,p.walk,p.moveSpeed],stream:r.streamStats,
         cast:r.castStats,actor:spec.actor==='ped'?[ped.x,ped.z,ped.yaw]:null,
         equipment:r.equipmentStats.selected||null,
         car:spec.car?[c.x,c.z,c.yaw,c.speed,c.brake,c.steerAngle]:null};
}"""


def take(page, output, key, spec):
    output.mkdir(exist_ok=True, parents=True)
    result = page.evaluate(DRAW, spec)
    raw = base64.b64decode(result.pop('png'))
    (output/(key+'.png')).write_bytes(raw)
    frame = dict(key=key, spec=spec, sha256=hashlib.sha256(raw).hexdigest(), **result)
    print(key, frame['calls'], frame['triangles'], frame['player'][-1], flush=True)
    return frame


def capture(html, output, views):
    with sync_playwright() as pw, pw.chromium.launch(**launch_options()) as browser:
        page, env, errors = start(browser, html)
        print(env, flush=True)
        report = dict(environment=env, frames=[])
        for key in views:
            report['frames'].append(take(page, output, key, VIEWS[key]))
            if errors:
                raise RuntimeError(errors)
            (output/'parcial.json').write_text(json.dumps(report, allow_nan=False)+'\n')
        (output/'parcial.json').replace(output/'report.json')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('html', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('views', nargs='*')
    args = parser.parse_args()
    capture(args.html, args.output, args.views or VIEWS)
