"""Inspect the original Aurora save through Pause, wardrobe edits and a browser restart."""
import argparse
import base64
import hashlib
import json
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.parse import urlsplit

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tests'))
from native_support import game_origin, navigate_and_hash
from player_identity_browser import frame, import_file, pause
from qa_support import launch_options

VISIT = ROOT / 'specs/008-jugador-personalizable/partidas/aurora-entallado.json'
VISIT_SHA = '5ebd2669fcbabef3c881f10a26602feaf7bdb933ee1e5a3c334a98364c6399dd'


def digest(data):
    return hashlib.sha256(data).hexdigest()


def activate(page, selector):
    button = page.locator(selector)
    assert button.is_visible() and button.is_enabled(), selector
    button.focus()
    button.press('Enter')


def open_game(context, origin, size, sha, errors, external):
    page = context.pages[0] if context.pages else context.new_page()
    page.bring_to_front()
    page.set_default_timeout(120000)
    page.on('pageerror', lambda exc: errors.append(str(exc)))
    page.on('console', lambda message: errors.append(message.text) if message.type == 'error' else None)
    page.on('request', lambda request: external.append(request.url) if request.url.startswith(('http:', 'https:')) and urlsplit(request.url).netloc != urlsplit(origin).netloc else None)
    response, original_sha = navigate_and_hash(page, origin, size)
    assert response.ok and original_sha == sha
    print('verified document', original_sha, flush=True)
    page.wait_for_function('!!window.DC_APP', timeout=120000)
    page.evaluate('''() => { const a=DC_APP,r=a.renderer; a.stopFrame(); a.scheduleFrame=()=>{};
      return Promise.all([r.humanReady,r.playerOutfitReady,r.marketPedReady,r.mercadoReady]); }''')
    assert page.evaluate('Object.getPrototypeOf(localStorage)===Storage.prototype')
    print('renderer ready', flush=True)
    return page


def capture(page, path):
    data = page.evaluate('''() => { const r=DC_APP.renderer; r.gl.finish();
      return r.canvas.toDataURL('image/png').split(',')[1]; }''')
    path.write_bytes(base64.b64decode(data))


def compare_studio(out, version):
    stages = [('original','Visita importada','Salvia · Tierra'),
              ('chaqueta','Tinte de chaqueta','Borgoña · Tierra'),
              ('entallado','Tinte de pantalón','Borgoña · Piedra'),
              ('urbano','Cambio a Urbano','Borgoña · Piedra')]
    images = [Image.open(out/(label+'.png')).convert('RGB') for label, _, _ in stages]
    returned = Image.open(out/'entallado-otra-vez.png').convert('RGB')
    assert images[2].tobytes() == returned.tobytes()
    arrays = [np.asarray(im, dtype=np.int16) for im in images]
    h, w, _ = arrays[0].shape
    differences = []
    for previous, current in zip(arrays, arrays[1:]):
        delta = np.abs(current-previous).max(axis=2)
        y, x = np.where(delta > 8)
        assert x.size and np.all(delta[:int(h*.28)] == 0)
        differences.append({'changedPixelsAbove8':int(x.size),
                            'boundsXYInclusive':[int(x.min()),int(y.min()),int(x.max()),int(y.max())]})

    crop = (round(w*.34), round(h*.12), round(w*.66), round(h*.94))
    tile_width, tile_height = crop[2]-crop[0], crop[3]-crop[1]
    gap, margin, header = 10, 18, 112
    sheet = Image.new('RGB', (2*margin+4*tile_width+3*gap, header+tile_height+margin), '#eef0ea')
    draw = ImageDraw.Draw(sheet)
    title = ImageFont.truetype('DejaVuSans-Bold.ttf', 24)
    label = ImageFont.truetype('DejaVuSans-Bold.ttf', 15)
    detail = ImageFont.truetype('DejaVuSans.ttf', 14)
    draw.text((margin,15), f'Aurora en el editor de vestuario · v{version}', font=title, fill='#17241f')
    for i, (image, (_, caption, colors)) in enumerate(zip(images, stages, strict=True)):
        x = margin+i*(tile_width+gap)
        draw.text((x,61), caption, font=label, fill='#17241f')
        draw.text((x,84), colors, font=detail, fill='#394b42')
        sheet.paste(image.crop(crop), (x,header))
    sheet.save(out/'vestuario.webp', lossless=True)
    with Image.open(out/'vestuario.webp') as written:
        assert written.convert('RGB').tobytes() == sheet.tobytes()
    return {'dimensions':[w,h], 'changesInOrder':differences, 'identicalRowsFromTop':int(h*.28),
            'returnToFittedIdenticalRgbPixels':w*h,
            'nativeFrameSha256':{p.stem:digest(p.read_bytes()) for p in sorted(out.glob('*.png'))}}


def verify(html, out):
    out.mkdir(parents=True, exist_ok=True)
    raw = html.read_bytes()
    sha = digest(raw)
    data = json.loads(VISIT.read_bytes())['data']
    assert digest(VISIT.read_bytes()) == VISIT_SHA
    original = data['identity']['look']
    assert original['outfit'] == 1 and len(original) == 14
    looks = {'original': original, 'chaqueta': {**original, 'coat': 5},
             'entallado': {**original, 'coat': 5, 'pants': 3},
             'urbano': {**original, 'coat': 5, 'pants': 3, 'outfit': 0}}
    samples, errors, external = [], [], []
    with TemporaryDirectory() as directory, sync_playwright() as playwright:
        root = Path(directory)
        (root / 'index.html').write_bytes(raw)
        with game_origin(root) as origin:
            def launch():
                context = playwright.chromium.launch_persistent_context(
                    root/'perfil', viewport={'width': 1280, 'height': 800}, reduced_motion='reduce', **launch_options())
                return context, open_game(context, origin, len(raw), sha, errors, external)

            ctx, page = launch()
            def check(label, look, studio):
                frame(page, 'Aurora', look, studio, samples)
                samples[-1]['stage'] = label
                capture(page, out / (label+'.png'))
                print(label, samples[-1]['mode'], flush=True)

            activate(page, '#landingSaves')
            import_file(page, VISIT, 1)
            print('native import completed', flush=True)
            activate(page, '.save-card .slot-load')
            check('calle-original', original, False)
            pause(page)
            slot = page.evaluate('DC_APP.getStore().active()')
            progress = page.evaluate('DC_APP.sim.serialize()')

            activate(page, '#editAppearance')
            assert page.locator('#characterOutfit').input_value() == '1'
            assert page.locator('#characterOutfit option').all_text_contents() == ['Urbano','Entallado']
            check('original', original, True)
            for key, value, label in [('coat', 5, 'chaqueta'), ('pants', 3, 'entallado')]:
                selector = f'[data-key="{key}"][data-value="{value}"]'
                activate(page, selector)
                assert page.locator(selector).get_attribute('aria-pressed') == 'true'
                check(label, looks[label], True)

            page.locator('#characterOutfit').select_option('0')
            check('urbano', looks['urbano'], True)
            page.locator('#characterOutfit').select_option('1')
            check('entallado-otra-vez', looks['entallado'], True)
            assert page.evaluate('DC_APP.getStore().active()') == slot
            activate(page, '#commitCreator')
            assert page.evaluate("DC_APP.mode === 'pause'")
            changed = page.evaluate('DC_APP.getStore().active()')
            assert changed['id'] == slot['id'] and changed['revision'] == slot['revision']+1
            assert changed['data']['identity'] == {**data['identity'], 'look': looks['entallado']}
            assert changed['data'] == {**progress, 'identity': changed['data']['identity']}
            catalogue = page.evaluate('DC_APP.getStore().list()')
            assert len(catalogue) == 1
            version = page.evaluate('DC.BuildInfo.version')
            ctx.close()

            ctx, page = launch()
            assert page.evaluate('DC_APP.getStore().list()') == catalogue
            activate(page, '#landingSaves')
            activate(page, '.save-card .slot-load')
            check('calle-reabierta', looks['entallado'], False)
            resident_distance = page.evaluate('''() => {const s=DC_APP.sim;
              return DC.distance(s.player,s.peds.find(p=>p.visualModel==='mercado-higgsfield'));}''')
            assert 2.8 < resident_distance < 4.8
            ctx.close()
    assert not errors and not external, (errors, external)
    return {'version':version, 'htmlSha256':sha, 'sourceSaveSha256':VISIT_SHA,
            'studioPixels':compare_studio(out, version),
            'catalogueAfterProcessRestart':'identical', 'commitRevisionIncrement':1,
            'savedProgressWithoutIdentity':'identical', 'distanceToMarketResidentMetres':resident_distance,
            'frames':samples, 'runtimeErrors':errors, 'externalRequests':external}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--html', type=Path, required=True)
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    report = verify(args.html,args.out)
    (args.out/'mediciones.json').write_text(json.dumps(report, indent=2, ensure_ascii=False)+'\n')
