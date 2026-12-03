"""Check the shaved side of Nómada's undercut against the visible anatomical scalp."""
import argparse
import base64
import json
from hashlib import sha256
from io import BytesIO
from pathlib import Path

import numpy as np
from PIL import Image

from capture_cast_lighting import SAMPLE, SCRIPT, SET_LIGHT
from capture_face_cast import PREPARE
from capture_market_pedestrian import ROOT, SETUP, launch_options, load_page, sync_playwright
from capture_street_hair import SET_LOOK


# Label only the upper, right-hand scalp on the actual player. This bind-space
# patch is above the shaved side's intended hairline and excludes the forehead.
# The marker runs after cutouts and leaves vertex positions and depth untouched.
MARK = """(() => {
 const proto=WebGL2RenderingContext.prototype, set=proto.shaderSource;
 proto.shaderSource=function(shader,code){
   if(code.includes('uniform sampler2D uSkinAlbedo') && code.includes('out vec4 frag;')){
     const end=code.lastIndexOf('}');
     code=code.slice(0,end)+`
       bool scalp=vDetail==200. && (vMaterial==40 || vMaterial==30)
         && vSurface.x>.035 && vSurface.y>1.729 && vSurface.z>-.080 && vSurface.z<.064;
       if(uTime>=0.)frag.rgb=scalp?vec3(1.,0.,1.):vec3(0.);
     `+code.slice(end);
   }
   set.call(this,shader,code);
 };
})();"""


def marked(png):
    rgb = np.array(Image.open(BytesIO(png)).convert('RGB'))
    return (rgb[:,:,0]>170) & (rgb[:,:,1]<45) & (rgb[:,:,2]>170)


def capture(html, out):
    out.mkdir(parents=True, exist_ok=False)
    data=html.read_bytes()
    slot=ROOT/'specs/008-jugador-personalizable/partidas/nomada-urbano.json'
    identity=json.loads(slot.read_bytes())['data']['identity']
    identity['look'].update(hairStyle=8, hair=0)
    report={'htmlSha256':sha256(data).hexdigest(),'slotSha256':sha256(slot.read_bytes()).hexdigest(),'hairStyle':8,'hair':0,'frames':{},'scalp':{}}
    errors=[]
    with sync_playwright() as pw, pw.chromium.launch(**launch_options()) as browser:
        for ids in (False, True):
            page=load_page(browser,data.decode(),errors,fault=MARK if ids else '')
            page.evaluate(SETUP)
            report['environment']=page.evaluate(PREPARE)
            page.evaluate(SCRIPT.read_text())
            page.evaluate(SET_LIGHT,'day')
            for volume,label in [(-1,'minimo'),(0,'medio'),(1,'maximo')]:
                identity['look']['hairVolume']=volume
                page.evaluate(SET_LOOK,identity)
                for omit in (None,'playerHair'):
                    if not ids and omit and label!='minimo':
                        continue
                    frame=page.evaluate(SAMPLE,{'view':'crown','who':'player','omit':omit})
                    name=label+('-sin-pelo' if omit else '')+('-id' if ids else '')
                    png=base64.b64decode(frame.pop('png'))
                    (out/(name+'.png')).write_bytes(png)
                    if frame['look']!=identity['look']:
                        raise ValueError('Unexpected appearance')
                    if 'groom_8_0_root' not in frame['geometry']['player']:
                        raise ValueError('Wrong haircut or detail level')
                    report['frames'][name]={'pngSha256':sha256(png).hexdigest(),'camera':frame['shot'],'look':frame['look'],'time':frame['time'],'player':frame['player']}
                    if ids:
                        report['scalp'][name]=int(marked(png).sum())
                    print(name,report['scalp'].get(name,''),flush=True)
            page.close()
    if errors:
        raise RuntimeError(errors)
    valid=[report['scalp'][label+'-sin-pelo-id'] for label in ('minimo','medio','maximo')]
    if min(valid)<1000 or len(set(valid))!=1:
        raise ValueError('The unoccluded scalp landmark changed across hair volumes')
    (out/'mediciones.json').write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--html',type=Path,required=True)
    parser.add_argument('--out',type=Path,required=True)
    args=parser.parse_args()
    capture(args.html,args.out)
