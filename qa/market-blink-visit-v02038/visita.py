"""Observe a natural blink during Aurora's original Mercado visit through native game inputs."""
import argparse
import base64
import hashlib
import json
import math
import sys
from contextlib import nullcontext
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.parse import urljoin

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'qa/market-gaze-visit-v02037'))
from comprobar import READ, camera_heading, walk
from check_saved_wardrobe import VISIT, VISIT_SHA, activate, open_game
from native_support import game_origin
from player_identity_browser import frame, import_file, pause
from qa_support import launch_options

# Read the production instance after drawing. Green is its second tint component.
READ_FACE = """() => {
  const s=(%s)(), r=DC_APP.renderer, g=r.gl, green=new Float32Array(1);
  g.bindBuffer(g.ARRAY_BUFFER,r.meshes['marketPed'+s.lod].dynamicBuffer);
  g.getBufferSubData(g.ARRAY_BUFFER,9*4,green);
  const readError=g.getError();
  return {...s,closure:1-green[0],glError:s.glError||readError};
}""" % READ
FIELDS = ('time', 'mode', 'closure', 'gpuGazeM', 'faceYaw', 'faceAzimuth', 'player', 'resident',
          'projectedHead', 'cameraYaw', 'lod', 'instances', 'material', 'residentId', 'inFrame')
SHOTS = {0: 'abierto', 3: 'cierre', 6: 'cerrado', 12: 'reabierto'}


def digest(data):
    return hashlib.sha256(data).hexdigest()


def capture(page, path):
    # The street renderer refreshes its shadow map on frame % 3 == 1.
    sample = page.evaluate("""() => {
      const a=DC_APP,r=a.renderer,time=a.sim.time;
      if(r.quality!=='balanced') throw Error('Expected the balanced street shadow pass');
      function residentPalette(){
        const name=['marketPed0','marketPed1'].find(k=>r.meshes[k].dynamicCount===1);
        const stride=DC.SkinRig.paletteStride,start=(r.dynamic[name][15]-200)*stride;
        return r.posePixels.subarray(start,start+stride);
      }
      const pose=residentPalette().slice();
      for(let draws=1;draws<=3;draws++){
        const previous=r.frame,lastLightVP=r.lightVP;
        r.render(a.sim);
        if(r.frame!==previous+1 || a.sim.time!==time) throw Error('Expected a single draw at fixed simulation time');
        if(r.frame%3===1){
          if(r.lightVP===lastLightVP) throw Error('Shadow matrix did not refresh on the selected draw');
          const captured=residentPalette();
          if(!pose.length || pose.length!==captured.length || !pose.every((v,i)=>v===captured[i]))
            throw Error('Resident pose changed during shadow refresh');
          r.gl.finish();
          return {time,frame:r.frame,draws,png:r.canvas.toDataURL('image/png').split(',')[1]};
        }
      }
      throw Error('Street shadow did not refresh within three draws');
    }""")
    path.write_bytes(base64.b64decode(sample.pop('png')))
    return sample


def check_blink(samples):
    closures = [s['closure'] for s in samples]
    assert closures[0] == closures[-1] == 0 and max(closures) == 1, closures
    peak = closures.index(1)
    assert 0 < closures[3] < 1 and closures[:peak+1] == sorted(closures[:peak+1]), closures
    assert closures[peak:] == sorted(closures[peak:], reverse=True), closures


def visit(html, out, reference, public_url):
    out.mkdir(parents=True, exist_ok=True)
    raw = html.read_bytes()
    identity = json.loads(VISIT.read_bytes())['data']['identity']
    assert digest(VISIT.read_bytes()) == VISIT_SHA and len(identity['look']) == 14
    errors, external, route, blink, drawn, favicon_errors = [], [], {}, [], [], []
    shadow_frames = {}
    with TemporaryDirectory() as tmp, sync_playwright() as pw:
        site = Path(tmp)
        (site / 'index.html').write_bytes(raw)
        server = nullcontext(public_url) if public_url else game_origin(site)
        with server as origin, pw.chromium.launch(**launch_options()) as browser:
            context = browser.new_context(viewport={'width': 1100, 'height': 720}, reduced_motion='reduce')
            context.add_init_script("""const stop=setInterval(()=>{
              if(window.DC_APP){DC_APP.stopFrame();DC_APP.scheduleFrame=()=>{};clearInterval(stop);}},10);""")
            if public_url:
                # Chromium also probes the domain's optional root favicon on Pages.
                favicon = urljoin(origin, '/favicon.ico')
                def note_favicon(message):
                    if (message.type == 'error' and message.location.get('url') == favicon
                            and '404' in message.text):
                        favicon_errors.append({'url': favicon, 'message': message.text})
                context.new_page().on('console', note_favicon)
            page = open_game(context, origin, len(raw), digest(raw), errors, external)
            assert page.evaluate('DC_APP.getStore().list().length === 0')
            activate(page, '#landingSaves')
            import_file(page, VISIT, 1)
            activate(page, '.save-card .slot-load')
            assert page.evaluate('DC_APP.getStore().active().data.identity') == identity
            if page.locator('#tutorial').is_visible():
                activate(page, '#dismissTutorial')
            page.evaluate('DC_APP.loop(DC_APP.last)')
            def read():
                s = page.evaluate(READ_FACE)
                assert s['residentId'] == 'ped:38' and s['inFrame'] and s['glError'] == 0, s
                assert s['material'] == 52 and s['instances'] == 1 and s['lod'] == 0, s
                assert abs(s['actorGazeM']-s['gpuGazeM']) < 1.2e-7, s
                return {key: s[key] for key in FIELDS}
            route['llegada'] = read()
            camera_heading(page, 0)
            walk(page, ['w', 'Shift'], 72)
            camera_heading(page, math.pi)
            walk(page, [], 12)
            walk(page, ['d'], 25)
            walk(page, [], 8)
            route['primer-lado'] = read()
            walk(page, ['a'], 52)
            walk(page, [], 8)
            route['segundo-lado'] = read()
            print('resident in frame on both sides', flush=True)
            # Step aside and let the resident approach, remaining within the native street camera.
            walk(page, ['s'], 30)
            walk(page, [], 79)
            assert abs(read()['time'] - 6.5) < 1e-6
            for tick in range(13):
                if tick:
                    walk(page, [], 1)
                blink.append(read())
                if tick in SHOTS:
                    name = SHOTS[tick]
                    shadow_frames[name] = capture(page, out / (name + '.png'))
                    assert shadow_frames[name]['frame'] % 3 == 1 and read() == blink[-1]
                    print(name, blink[-1]['time'], blink[-1]['closure'], flush=True)
                if tick == 3:
                    pause(page)
                    page.keyboard.down('d')
                    try:
                        page.evaluate('''() => {const a=DC_APP;for(let i=0;i<12;i++)a.loop(a.last+100);}''')
                    finally:
                        page.keyboard.up('d')
                    route['pausa'] = read()
                    assert route['pausa'] == {**blink[-1], 'mode': 'pause'}
                    page.keyboard.press('Escape')
                    assert page.evaluate('DC_APP.mode') == 'play'
            walk(page, ['w', 'Shift'], 90)
            camera_heading(page, 0)
            walk(page, [], 36)
            route['detras'] = read()
            frame(page, 'Aurora', identity['look'], False, drawn)
            assert page.evaluate('DC_APP.sim.serialize().identity') == identity
            assert page.evaluate('DC_APP.getStore().active().data.identity') == identity
            environment = page.evaluate(READ_FACE)
            version = page.evaluate('DC.BuildInfo.version')
            engine = browser.version
    for event in favicon_errors:
        errors.remove(event['message'])
    assert not errors and not external, (errors, external)
    assert route['primer-lado']['gpuGazeM'] > .0004 and route['segundo-lado']['gpuGazeM'] < -.0004
    assert route['detras']['gpuGazeM'] == route['llegada']['gpuGazeM'] == 0
    assert all(b['time'] > a['time'] for a, b in zip(blink, blink[1:]))
    if reference:
        assert all(s['closure'] == 0 for s in blink)
    else:
        check_blink(blink)
    print('closure:', [round(s['closure'], 4) for s in blink], flush=True)
    return {'version': version, 'htmlSha256': digest(raw), 'saveSha256': VISIT_SHA, 'browser': 'Chromium '+engine,
            'canvas': environment['resolution'], 'quality': environment['quality'], 'seed': environment['seed'],
            'renderer': environment['renderer'], 'storage': 'native, fresh browser context',
            'identity': identity, 'drawnIdentity': drawn[0], 'route': route, 'blink': blink, 'shadowFrames': shadow_frames,
            'origin': public_url or 'localhost', 'browserFaviconErrors': favicon_errors,
            'runtimeErrors': errors, 'externalRequests': external}


def compare_images(out, before, report):
    controls = {}
    for tick, name in SHOTS.items():
        with Image.open(out/(name+'.png')) as new, Image.open(before/(name+'.png')) as old:
            a, b = np.asarray(new.convert('RGB')), np.asarray(old.convert('RGB'))
        h, w = a.shape[:2]
        delta = np.abs(a.astype('int16')-b).max(axis=2)
        y, x = np.nonzero(delta)
        px, py, _ = report['blink'][tick]['projectedHead']
        center = [round((px+1)*w/2), round((1-py)*h/2)]
        # Record the face separately from quantization differences elsewhere on the street.
        radius = round(h*.032)
        face = (np.abs(x-center[0]) <= radius) & (np.abs(y-center[1]) <= radius)
        changes = delta[y, x]
        controls[name] = {'changedPixels': len(x), 'maxRgbDifference': int(delta.max()), 'headProjectionPx': center,
                          'headRadiusPx': radius, 'headChangedPixels': int(face.sum()),
                          'headMaxRgbDifference': int(changes[face].max(initial=0)),
                          'otherChangedPixels': int((~face).sum()),
                          'otherMaxRgbDifference': int(changes[~face].max(initial=0)),
                          'changedBounds': [int(x.min()), int(y.min()), int(x.max()), int(y.max())] if len(x) else None}
    return controls


def street_sheet(out, before, report, old_version):
    with Image.open(out/'cerrado.png') as street:
        w, h = street.size
        sheet = Image.new('RGB', (w, h+165), '#eff1ec')
        sheet.paste(street.convert('RGB'), (0, 0))
    draw = ImageDraw.Draw(sheet)
    bold = ImageFont.truetype('DejaVuSans-Bold.ttf', 15)
    small = ImageFont.truetype('DejaVuSans.ttf', 13)
    draw.text((16,h+10), 'El residente en la calle · Recortes de 26 × 23 píxeles ampliados 3×', font=bold, fill='#17241f')
    width = w//4
    labels = ['Abierto', 'Cierre', 'Contacto', 'Reapertura']
    for col, ((tick, name), label) in enumerate(zip(SHOTS.items(), labels, strict=True)):
        cx, cy = report['frameComparison'][name]['headProjectionPx']
        x = col*width+18
        stamp = f"{report['blink'][tick]['time']:.3f}".replace('.', ',')
        draw.text((x,h+44), f'{label} · {stamp} s', font=bold, fill='#17241f')
        for side, (directory, version) in enumerate(((before, old_version), (out, report['version']))):
            left = x+side*98
            draw.text((left,h+67), 'v'+version, font=small, fill='#394b42')
            with Image.open(directory/(name+'.png')) as im:
                face = im.crop((cx-13,cy-7,cx+13,cy+16))
                sheet.paste(face.convert('RGB').resize((78,69),Image.Resampling.NEAREST), (left,h+88))
    sheet.save(out/'calle.webp', lossless=True)
    with Image.open(out/'calle.webp') as saved:
        assert saved.convert('RGB').tobytes() == sheet.tobytes()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--html', required=True, type=Path)
    parser.add_argument('--out', required=True, type=Path)
    parser.add_argument('--reference', action='store_true', help='Require the fixed lids shipped in v0.20.37.')
    parser.add_argument('--compare', type=Path, help='Directory containing the previous version’s visit.')
    parser.add_argument('--url', help='Play a published page and require the same document bytes as --html.')
    args = parser.parse_args()
    if args.compare and args.compare.resolve() == args.out.resolve():
        parser.error('--compare and --out must refer to different directories')
    result = visit(args.html, args.out, args.reference, args.url)
    previous = None
    if args.compare:
        with (args.compare/'visita.json').open() as file:
            previous = json.load(file)
        result['frameComparison'] = compare_images(args.out, args.compare, result)
    # Keep the observed samples and image differences when a comparison fails.
    (args.out/'visita.json').write_text(json.dumps(result, ensure_ascii=False, indent=2)+'\n')
    if previous is not None:
        assert result['identity'] == previous['identity'] and result['drawnIdentity'] == previous['drawnIdentity']
        stages = [*result['route'].values(), *result['blink']]
        old_stages = [*previous['route'].values(), *previous['blink']]
        assert len(stages) == len(old_stages)
        for current, old in zip(stages, old_stages, strict=True):
            assert current == {**old, 'closure': current['closure']}, (current, old)
        if result['htmlSha256'] == previous['htmlSha256']:
            assert stages == old_stages
            assert all(s['changedPixels'] == 0 for s in result['frameComparison'].values())
        else:
            differences = result['frameComparison']
            assert all(differences[s]['headChangedPixels'] == 0 for s in ('abierto', 'reabierto'))
            assert all(differences[s]['headChangedPixels'] > 0 for s in ('cierre', 'cerrado'))
            street_sheet(args.out, args.compare, result, previous['version'])
