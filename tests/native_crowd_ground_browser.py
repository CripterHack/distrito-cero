"""Measure a moving native pedestrian's shoe soles against the real streamed street.

Use --baseline to require the clipping seen in v0.20.32. Frames use the actual
seed-1337 pedestrian, its simulation path, streamed meshes and production WebGL.
The observer and camera are positioned for the inspection; time is stepped.
"""
import argparse
import hashlib
import json
from pathlib import Path

from playwright.sync_api import sync_playwright
from native_support import game_origin, navigate_and_hash
from qa_support import launch_options

ROOT = Path(__file__).resolve().parents[1]
SETUP = '''() => {
  const a=DC_APP, r=a.renderer;
  a.stopFrame(); a.scheduleFrame=()=>{};
  const s=new DC.Simulation(new DC.World(1337)); a.sim=s; a.world=s.world; r.world=s.world;
  r.resetSectors(); r.lodHistory.clear(); a.setMode('play'); a.started=true; s.free=true;
  const n=s.peds.find(n=>n.personId==='ped:29');
  if (!n||n.visualModel||n.seated||n.hidden) throw Error('Expected the native on-foot bystander');
  // Only the observer is moved. The existing civilian starts on its own route.
  s.player.x=n.x-3; s.player.z=n.z-4; r.daylight=.72; r.rain=0; r.bloom=0;
  window.streetPed=n;
  return Promise.all([r.humanReady,r.marketPedReady,r.playerOutfitReady]);
}'''
SAMPLE = '''([ticks,detail]) => {
  const a=DC_APP,s=a.sim,r=a.renderer,n=window.streetPed,g=r.gl;
  for(let i=0;i<ticks;i++)s.step(1/60,{});
  const x=n.x,z=n.z;
  r.camera.eye=detail?[x-1.12,.47,z+.63]:[x-2.6,1.06,z+2.6];
  r.camera.target=detail?[x,.18,z]:[x,.85,z];
  for(let i=0;i<4;i++)r.syncSectors(5);
  r.render(s);
  const lod=r.lodHistory.get(n.personId), sole=r.lodParts[lod].find(p=>p.name==='sole');
  const mesh=r.meshes[sole.key], origin=r.renderOrigin;
  function instance(key){
    const m=r.meshes[key],packed=new Float32Array(m.dynamicCount*16);
    g.bindBuffer(g.ARRAY_BUFFER,m.dynamicBuffer);g.getBufferSubData(g.ARRAY_BUFFER,0,packed);
    for(let i=0;i<packed.length;i+=16){
      if(Math.hypot(packed[i]+origin[0]-x,packed[i+2]+origin[1]-z)<.0001)return packed.slice(i,i+16);
    }
    throw Error('Missing '+key+' at the actor');
  }
  const draw=instance(sole.key), shadow=instance('smoke');
  const row=draw[15]-200, stride=DC.SkinRig.bones.length*8;
  const palette=r.dualPixels.subarray(stride*row,stride*(row+1));
  const verts=new Float32Array(mesh.count*16);g.bindBuffer(g.ARRAY_BUFFER,mesh.vbo);g.getBufferSubData(g.ARRAY_BUFFER,0,verts);
  const feet=[Infinity,Infinity];
  for(let i=0;i<verts.length;i+=16){
    const p=DC.DualQuaternion.transform(palette,verts.subarray(i,i+3),verts.subarray(i+8,i+12),verts.subarray(i+12,i+16));
    const side=verts[i]>0?1:0; feet[side]=Math.min(feet[side],p[1]*draw[5]+draw[1]);
  }
  // Get the pavement top from the visible sector geometry shared by the street.
  const surface=r.playerSurface(x,z); const ground=surface.shadow-.003;
  return {x,z,lod,frameTime:s.time,phase:n.phase,speed:n.moveSpeed,rootY:draw[1],soleY:feet,
    clearanceM:Math.min(...feet)-ground,ground,shadowM:shadow[1]-ground,gl:g.getError(),contextLost:g.isContextLost()};
}'''


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root',type=Path,default=ROOT)
    parser.add_argument('--out',type=Path,required=True)
    parser.add_argument('--baseline',action='store_true')
    args=parser.parse_args();args.out.mkdir(parents=True,exist_ok=True)
    html=(args.root/'index.html').read_bytes();sha=hashlib.sha256(html).hexdigest();errors=[];samples=[]
    with game_origin(args.root) as origin,sync_playwright() as pw:
        browser=pw.chromium.launch(**launch_options());page=browser.new_page(viewport={'width':750,'height':490},reduced_motion='reduce')
        page.on('pageerror',lambda e: errors.append(str(e)))
        page.on('console',lambda m:errors.append(m.text) if m.type=='error' else None)
        page.add_init_script("localStorage.setItem('distrito-cero:settings:v1',JSON.stringify({quality:'eco',sound:false,rain:false,bloom:false}));")
        response,actual=navigate_and_hash(page,origin,len(html));assert response.ok and actual==sha
        page.wait_for_function('!!window.DC_APP',timeout=120000);page.evaluate(SETUP)
        page.add_style_tag(content='body>*:not(canvas){visibility:hidden!important} #world{visibility:visible!important}')
        for i in range(15):
            sample=page.evaluate(SAMPLE,[6,True]);samples.append(sample)
            if i==7:
                page.locator('#world').screenshot(path=args.out/'shoes.png',timeout=60000)
                page.evaluate(SAMPLE,[0,False]);page.locator('#world').screenshot(path=args.out/'street.png',timeout=60000)
        browser.close()
    clearance=[s['clearanceM']for s in samples];shadows=[s['shadowM']for s in samples]
    report={'htmlSha256':sha,'seed':1337,'actor':'ped:29','baseline':args.baseline,'samples':samples,'runtimeErrors':errors,
            'clearanceRangeM':[min(clearance),max(clearance)],'shadowRangeM':[min(shadows),max(shadows)]}
    (args.out/'ground.json').write_text(json.dumps(report,indent=2)+'\n');print(report['clearanceRangeM'],report['shadowRangeM'])
    assert not errors and all(s['gl']==0 and not s['contextLost'] and s['speed']>.5 for s in samples),report
    assert samples[-1]['z']-samples[0]['z']>.5 and all(s['lod']==0 for s in samples)
    if args.baseline:
        assert max(clearance)<-.065 and max(shadows)<-.13,report
    else:
        assert min(clearance)>-.018 and max(clearance)<.055 and all(abs(v-.003)<.00001 for v in shadows),report


if __name__=='__main__':
    main()
