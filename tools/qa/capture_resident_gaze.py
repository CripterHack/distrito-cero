"""Photograph the seeded resident looking at three player positions with registered street cameras."""
import argparse
import base64
from hashlib import sha256
import json
from pathlib import Path
import struct

from capture_face_cast import PREPARE
from capture_cast_lighting import SCRIPT
from capture_market_pedestrian import SETUP, launch_options, load_page, sync_playwright


# Capture the actual street draw and its skin palette. No camera input enters the gaze target.
PHOTO = """({angle, view, neutral, reset, azimuth, portraitHeight=1.721, streetRange,
             expectedLOD=view==='detail0'?0:1}) => {
 const {r,sim,ped,live,storage}=marketQA, gl=r.gl, p=sim.player;
 if(sim.actor()!==p||p.car!==null) throw Error('Expected an on-foot attention target');
 const a=ped.yaw+angle*Math.PI/180;
 p.x=ped.x+2.6*Math.sin(a);p.z=ped.z+2.6*Math.cos(a);
 if(sim.world.blocked(p.x,p.z,.18)) throw Error('Blocked position of player');
 // The distant-mesh detail uses the same optical camera as the close-mesh detail.
 // The separate street view allows the normal distance selector to choose a LOD.
 const optical=view!=='street', theta=ped.yaw+(azimuth??(optical?0:.23));
 const height=optical?portraitHeight:1.00, lift=optical?.012:.55;
 // The LOD selector measures from a point 90 cm above the pavement.
 const distance=streetRange===undefined?(optical?.84:24.0):Math.sqrt(streetRange**2-(height+lift-.9)**2);
 const ground=ped.groundY||0;
 const target=[ped.x,ground+height,ped.z],eye=[ped.x+Math.sin(theta)*distance,target[1]+lift,ped.z+Math.cos(theta)*distance];
 if(streetRange!==undefined && (optical||!Number.isFinite(distance)||
    sim.world.blocked(eye[0],eye[2],.1)||!sim.world.visible(eye[0],eye[2],ped.x,ped.z)))
   throw Error('Invalid street camera');
 Object.assign(r.camera,{eye,target,initialized:true});r.fovOverride=streetRange===undefined?(optical?.265:.47):null;
 if(reset) r.marketPedMotion.delete(ped);
 const prevSave=JSON.stringify(sim.serialize()),lod=r.chooseLOD,add=r.add,bind=gl.bindVertexArray;
 const arrays=gl.drawArraysInstanced,elements=gl.drawElementsInstanced;
 const vaos=[r.meshes.marketPed0.vao,r.meshes.marketPed1.vao],calls=[];
 let vao;
 const farDetail=view==='detail1';
 if(farDetail)r.chooseLOD=function(n,...args){return n===ped?1:lod.call(this,n,...args)};
 if(neutral)r.add=function(list,mesh,...args){
   if(list===r.dynamic && (mesh==='marketPed0'||mesh==='marketPed1'))args[6]=[1,args[6][1],args[6][2]];
   return add.call(this,list,mesh,...args);
 };
 gl.bindVertexArray=function(v){vao=v;return bind.call(this,v)};
 function observe(count,instances){
   const index=vaos.indexOf(vao);
   if(index>=0 && gl.getParameter(gl.DRAW_FRAMEBUFFER_BINDING)===r.scene.fb)calls.push({lod:index,count,instances});
 }
 gl.drawArraysInstanced=function(mode,first,count,instances){observe(count,instances);return arrays.call(this,mode,first,count,instances)};
 gl.drawElementsInstanced=function(mode,count,type,off,instances){observe(count,instances);return elements.call(this,mode,count,type,off,instances)};
 try{r.frame=0;r.lightTime=-1;r.lightVP=null;r.render(sim);gl.finish()}
 finally{r.chooseLOD=lod;r.add=add;gl.bindVertexArray=bind;gl.drawArraysInstanced=arrays;gl.drawElementsInstanced=elements}
 if(calls.length!==1||calls[0].instances!==1||calls[0].lod!==expectedLOD)throw Error('Missing native mesh '+JSON.stringify(calls));
 const instance=r.dynamic['marketPed'+expectedLOD],slot=instance[15]-200,stride=DC.SkinRig.paletteStride;
 if(slot<1||slot>=r.castCursor||!Number.isInteger(slot))throw Error('Missing pose row');
 if(gl.isContextLost()||gl.getError()||r.streamStats.pending)throw Error('Incomplete WebGL frame');
 if(prevSave!==JSON.stringify(sim.serialize())||live!==JSON.stringify(DC_APP.sim.serialize())||
    storage!==JSON.stringify([...qaCharacterStorage]))throw Error('Render mutated simulation or save');
 return {png:r.canvas.toDataURL('image/png').split(',')[1],pose:Array.from(r.posePixels.slice(slot*stride,(slot+1)*stride)),
  instance:Array.from(instance),actor:ped.personId,player:[p.x,p.z],yaw:ped.yaw,time:sim.time,
  eye,target,fov:r.fovOverride,light:{sun:r.sun,day:r.daylight},calls};
}"""


def capture(html, out, optical_only=False):
    document = html.read_bytes()
    out.mkdir(parents=True, exist_ok=False)
    errors = []
    report = {'htmlSha256': sha256(document).hexdigest(), 'frames': {}}
    with sync_playwright() as pw, pw.chromium.launch(**launch_options()) as browser:
        page = load_page(browser, document.decode(), errors)
        env = page.evaluate(SETUP)
        env.pop('clips')
        env.update(page.evaluate(PREPARE))
        report.update(environment=env, stage=page.evaluate(SCRIPT.read_text()), browser=browser.version,
                      version=page.locator('meta[name="application-version"]').get_attribute('content'))

        print('Prepared Mercado camera and resident', flush=True)

        def photo(name, view, angle, *, neutral=False, reset=True):
            frame = page.evaluate(PHOTO, dict(angle=angle, view=view, neutral=neutral, reset=reset))
            pixels = base64.b64decode(frame.pop('png'))
            (out / f'{name}.png').write_bytes(pixels)
            palette = frame.pop('pose')
            frame['poseSha256'] = sha256(struct.pack(f'<{len(palette)}f', *palette)).hexdigest()
            report['frames'][name] = dict(**frame, pngSha256=sha256(pixels).hexdigest(), angle=angle,
                                          view=view, neutralControl=neutral)
            print(name, flush=True)

        views = ('detail0', 'detail1') if optical_only else ('detail0', 'detail1', 'street')
        for view in views:
            for direction, angle in (('positive', 45), ('center', 0), ('negative', -45)):
                name = f'{view}-{direction}'
                photo(name, view, angle)
                if angle:
                    photo(name + '-control', view, angle, neutral=True)
            photo(view + '-repeat', view, 0)
        # Move a live attention target across the native stop. The repeat uses the same
        # player position and game time, to exercise any smoothing under pause.
        for i in range(0 if optical_only else 12):
            angle = 45 if i < 3 else -45 if i < 9 else 0
            if i:
                page.evaluate('marketQA.settle(2/60)')
            photo(f'seq-{i:02d}', 'detail0', angle, reset=(i == 0))
        if not optical_only:
            photo('seq-pause', 'detail0', 0, reset=False)
        if errors:
            raise RuntimeError(errors)
    report['errors'] = errors
    (out / 'captures.json').write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--html', required=True, type=Path)
    parser.add_argument('--out', required=True, type=Path)
    parser.add_argument('--optical-only', action='store_true', help='Capture both meshes in the optical camera only')
    args = parser.parse_args()
    capture(args.html, args.out, args.optical_only)
