"""Isolate the projected street shadow on the original bent trouser knee."""
import argparse
import base64
from hashlib import sha256
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

from capture_tailored_folds import (CROUCH, PREPARE, SAMPLE, SAVE, SCRIPT, SET_LIGHT, SET_LOOK,
                                    SETUP, launch_options, load_page, sync_playwright)
from compose_player_comparison import PAPER, label

# Intercept the final street colour program only. The native shadow pass still runs.
SHADOW = """off => {
  const {r}=marketQA, gl=r.gl, original=r.sceneUniforms;
  let writes=0;
  r.sceneUniforms=function(vp,eye,pass,sim,program=this.sceneProgram) {
    const result=original.call(this,vp,eye,pass,sim,program);
    if (pass===0 && program===r.sceneProgram) {
      const loc=this.uniform(program,'uShadows');
      if(gl.getUniform(program,loc)!==1)throw Error('Unexpected shadow switch');
      if(off)gl.uniform1i(loc,0);
      writes++;
    }
    return result;
  };
  try {
    const frame=playerCompare.frame({who:'player',view:'knee'}), program=r.sceneProgram;
    const get=key=>gl.getUniform(program,r.uniform(program,key));
    const uniforms=Object.fromEntries(['uVP','uLightVP','uSun','uEye','uLights[0]'].map(k=>[k,Array.from(get(k))]));
    if(writes!==1 || get('uShadows')!==(off?0:1))throw Error('Failed to set the colour shadow switch');
    return {...frame,uniforms,pose:Array.from(r.heroPalette),shadows:get('uShadows')};
  } finally { r.sceneUniforms=original; }
}"""
LIGHTS = [('day', 'flexion-24'), ('raking', 'rodilla-rasante')]
RECT = (140, 275, 452, 452)


def capture(html, output):
    report = {'html': sha256(html.read_bytes()).hexdigest(), 'frames': {}}
    errors = []
    with sync_playwright() as pw, pw.chromium.launch(**launch_options()) as browser:
        page = load_page(browser, html.read_text(), errors)
        page.evaluate(SETUP)
        page.evaluate(PREPARE)
        page.evaluate(SCRIPT.read_text())
        page.evaluate(SET_LOOK, json.loads(SAVE.read_bytes())['data']['identity'])
        page.evaluate(SET_LIGHT, 'day')
        page.evaluate(SAMPLE, {'view':'street','who':'group'})
        page.evaluate(SAMPLE, {'view':'lapel','who':'player'})
        for ticks in [3, 6, 12, 24]:
            page.evaluate(CROUCH, ticks)
        for light, _ in LIGHTS:
            page.evaluate(SET_LIGHT, light)
            for off in (False, True):
                name = light + ('-sin' if off else '-con')
                frame = page.evaluate(SHADOW, off)
                png = base64.b64decode(frame.pop('png'))
                state = {k: frame[k] for k in ['uniforms','pose','shot','time','player','resident','look']}
                report['frames'][name] = dict(pngSha256=sha256(png).hexdigest(),
                                               registeredState=sha256(json.dumps(state).encode()).hexdigest(),
                                               shadows=frame['shadows'])
                (output / (name+'.png')).write_bytes(png)
        if errors:
            raise RuntimeError(errors)
    return report


def compare(reference, output, report):
    capture_report = json.loads((reference/'capture.json').read_bytes())
    assert report['html'] == capture_report['htmlSha256']
    board = Image.new('RGB', (812, 814), PAPER)
    ink = ImageDraw.Draw(board)
    label(ink, (16, 8), 'La rodilla y su sombra proyectada · v'+capture_report['version'], 24, True)
    report['sample'] = RECT
    report['comparison'] = {}
    for i, (light, reference_key) in enumerate(LIGHTS):
        native = reference / (reference_key + '.png')
        normal = report['frames'][light + '-con']
        alternate = report['frames'][light + '-sin']
        assert normal['registeredState'] == alternate['registeredState']
        assert normal['shadows'] == 1 and alternate['shadows'] == 0
        assert normal['pngSha256'] == sha256(native.read_bytes()).hexdigest()
        control = np.array(Image.open(reference / (reference_key+'-control.png')).convert('RGB').crop(RECT), dtype=np.int16)
        images = []
        for j, suffix in enumerate(('-con', '-sin')):
            path = output / (light + suffix + '.png')
            assert report['frames'][light+suffix]['pngSha256'] == sha256(path.read_bytes()).hexdigest()
            with Image.open(path) as im:
                rgb = im.convert('RGB')
                x, y = 16 + j*397, 53 + i*380
                title = ('Día' if i == 0 else 'Luz rasante') + (' · sombra activa' if j == 0 else ' · sombra desactivada')
                label(ink, (x,y), title, 16, True)
                board.paste(rgb.crop((75, 145, 456, 493)), (x, y+26))
                images.append(np.array(rgb.crop(RECT), dtype=np.int16))
        mask = np.max(np.abs(images[0] - control), axis=2) > 6
        delta = np.max(np.abs(images[0] - images[1]), axis=2)
        report['comparison'][light] = {'visibleClothPixels': int(mask.sum()),
                                       'changedPixels': int((delta[mask] > 0).sum()),
                                       'maximumChange': int(delta[mask].max())}
    board.save(output/'control-sombra.webp', lossless=True, method=5)
    (output/'control-sombra.json').write_text(json.dumps(report, indent=2)+'\n')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for opt in ('html', 'reference', 'output'):
        parser.add_argument('--'+opt, required=True, type=Path)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    compare(args.reference, args.output, capture(args.html, args.output))
