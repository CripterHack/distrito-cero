"""Exercise player appearance in the real creator, street, editor, and save library.

DC_QA_BROWSER=/usr/bin/chromium python3 tests/player_identity_browser.py
Use --root for another directory containing a built index.html. Chromium uses
fresh contexts, native storage, and manually advanced production WebGL frames.
"""
import argparse
import hashlib
import json
from pathlib import Path
from urllib.parse import urlsplit

from playwright.sync_api import sync_playwright

from native_support import game_origin, navigate_and_hash
from qa_support import launch_options

ROOT = Path(__file__).resolve().parents[1]
PROFILES = [
    # Preset, name, skin, hair, coat, trousers, eyes, hairstyle, garment cut.
    (0, 'Noa', 4, 0, 5, 1, 0, 3, 0),
    (1, 'Ariel', 3, 4, 3, 3, 2, 1, 1),
    (2, 'Luz', 5, 5, 6, 2, 3, 10, 0),
    (3, 'Sol', 6, 2, 0, 0, 1, 8, 0),
]
SWATCHES = ('skin', 'hair', 'coat', 'pants', 'eyes')
MORPHS = {'build': 'Build', 'face': 'Face', 'neck': 'Neck',
          'neckLength': 'NeckLength', 'hairVolume': 'HairVolume'}

# Read actual instance buffers after production draws. The player has instance
# detail 200 (palette row zero), even when pedestrians share geometry batches.
FRAME = '''() => {
  const a = DC_APP, r = a.renderer, gl = r.gl;
  a.loop(performance.now());
  const sim = a.creator?.preview || a.sim, look = sim.appearance, A = DC.Appearance;
  const skin = A.skin[look.skin].rgb, hair = A.hair[look.hair].rgb;
  const coats = A.coats[look.coat].rgb, pants = A.pants[look.pants].rgb;
  const expected = {face: DC.HumanMaterials.tint(skin), skin, iris: A.eyes[look.eyes].rgb,
    hair: A.hair[look.browMatch ? look.hair : 1].rgb};
  if (look.outfit === 1) Object.assign(expected, {jacket:coats, pants});
  else Object.assign(expected, {playerOutfit_jacket:coats, playerOutfit_jeans:pants});
  const urban = {playerOutfit_jacket:54, playerOutfit_shirt:55, playerOutfit_jeans:56, playerOutfit_shoes:57};
  const fitted = ['jacket','pants','rubber','sole','metal'];
  const parts = [...r.lodParts[0], ...[...r.hairParts.values()].flat(), ...(r.playerOutfitParts || [])];
  const checked = [], grooms = [], garments = [], bad = [];
  for (const part of parts) {
    const groom = part.key.startsWith('groom_'), mesh = r.meshes[part.key];
    const id = part.key in urban ? part.key : part.name;
    const garment = id in urban || fitted.includes(id);
    if ((!groom && !garment && !(id in expected)) || !mesh.dynamicCount) continue;
    const data = new Float32Array(mesh.dynamicCount * 16);
    gl.bindBuffer(gl.ARRAY_BUFFER, mesh.dynamicBuffer);
    gl.getBufferSubData(gl.ARRAY_BUFFER, 0, data);
    for (let i = 0; i < data.length; i += 16) {
      if (data[i + 15] !== 200) continue;
      const color = groom ? hair : expected[id];
      if (color && !color.every((c, j) => Math.abs(c - data[i+8+j]) < 0.00001)) bad.push(part.key);
      if (id in urban && data[i+7] !== urban[id]) bad.push(part.key);
      if (groom) grooms.push(part.key);
      else if (color) checked.push(id);
      if (garment) garments.push(id);
    }
  }
  const controls = [look.build, look.face, look.hairStyle, look.neck, look.neckLength,
    look.hairVolume, Number(look.browMatch)];
  return {name: sim.characterName, look, studio: !!r.previewStudio,
    current: r.currentSim === sim, checked: checked.sort(), expected: Object.keys(expected).sort(),
    garments: garments.sort(), expectedGarments: (look.outfit === 0 ? Object.keys(urban) : fitted).sort(),
    outfitLoaded: !!r.playerOutfitLoaded, grooms: grooms.sort(), bad, morphs: controls.every((v, i) => Math.abs(r.appearancePixels[i]-v)<1e-6),
    maps: r.humanTextureStatus.loaded, gl: gl.getError(), mode: a.mode};
}'''


def boot(context, origin, size, sha, errors, external):
    context.add_init_script("localStorage.setItem('distrito-cero:settings:v1', JSON.stringify({quality:'eco',sound:false,rain:false,bloom:false}));")
    page = context.new_page()
    page.set_default_timeout(45000)
    page.on('pageerror', lambda error: errors.append(str(error)))
    page.on('console', lambda msg: errors.append(msg.text) if msg.type == 'error' else None)
    page.on('request', lambda req: external.append(req.url) if req.url.startswith(('http:', 'https:')) and urlsplit(req.url).netloc != urlsplit(origin).netloc else None)
    response, actual_sha = navigate_and_hash(page, origin, size)
    assert response.ok and actual_sha == sha
    page.wait_for_function('!!window.DC_APP', timeout=120000)
    page.evaluate('DC_APP.stopFrame(); DC_APP.scheduleFrame = () => {}; Promise.all([DC_APP.renderer.humanReady, DC_APP.renderer.playerOutfitReady])')
    assert page.evaluate('DC_APP.getStore().list().length === 0 && Object.getPrototypeOf(localStorage)===Storage.prototype')
    return page


def frame(page, name, look, studio, report):
    sample = page.evaluate(FRAME)
    assert sample['current'] and sample['name'] == name and sample['look'] == look, sample
    assert sample['mode'] == ('creator' if studio else 'play') and sample['studio'] == studio, sample
    assert sample['checked'] == sample['expected'] and not sample['bad'], sample
    assert sample['outfitLoaded'] and sample['garments'] == sample['expectedGarments'], sample
    assert sample['maps'] == 3 and sample['gl'] == 0 and sample['morphs'], sample
    if look['hairStyle'] == 3:
        assert not sample['grooms'], sample
    else:
        prefix = f'groom_{look["hairStyle"]}_0_'
        assert sample['grooms'] and all(k.startswith(prefix) for k in sample['grooms']), sample
    report.append(sample)


def select_color(page, key, index):
    page.locator(f'[data-key="{key}"][data-value="{index}"]').click()


def set_slider(page, key, value):
    page.locator('#character' + MORPHS[key]).fill(str(value))


def pause(page):
    if page.locator('#tutorial').is_visible():
        page.click('#dismissTutorial')
    page.keyboard.press('Escape')
    assert page.evaluate('DC_APP.mode === "pause"')


def create(page, profile, report):
    preset, name, *colors, style, outfit = profile
    page.click(f'[data-preset="{preset}"]')
    look = page.evaluate('i => ({...DC.Appearance.presets[i].look})', preset)
    select_color(page, 'skin', look['skin'])
    assert page.locator(f'[data-preset="{preset}"]').get_attribute('aria-pressed') == 'true'
    if preset == 0:
        page.locator('#characterBrowMatch').uncheck()
        assert page.locator('#previewPreset').text_content() == 'A medida', page.locator('#previewPreset').text_content()
        page.click(f'[data-preset="{preset}"]')
    for key, value in zip(SWATCHES, colors, strict=True):
        select_color(page, key, value)
        if key == 'skin' and look[key] != value:
            assert page.locator('#previewPreset').text_content() == 'A medida', page.locator('#previewPreset').text_content()
            assert page.locator('.preset-choice[aria-pressed="true"]').count() == 0
        look[key] = value
    cut = page.get_by_role('combobox', name='Corte', exact=True)
    assert cut.locator('option').all_text_contents() == ['Urbano', 'Entallado']
    assert cut.input_value() == str(look['outfit']) == '0'
    look['outfit'] = outfit
    cut.select_option(str(outfit))
    page.select_option('#characterHairStyle', str(style))
    look['hairStyle'] = style
    assert page.locator('#characterHairVolume').is_disabled() == (style in (1, 3))
    for key, value in zip(MORPHS, ([84, -74, 49, -73, 61] if preset % 2 else [-60, 89, -83, 74, -46])):
        if key == 'hairVolume' and style in (1, 3):
            continue
        set_slider(page, key, value)
        look[key] = value / 100
    look['browMatch'] = bool(preset % 2)
    page.locator('#characterBrowMatch').set_checked(look['browMatch'])
    page.fill('#characterName', name)
    page.fill('#newSaveName', f'Prueba {name}')
    frame(page, name, look, True, report)
    page.click('#commitCreator')
    frame(page, name, look, False, report)
    slot = page.evaluate('DC_APP.getStore().active()')
    assert slot['data']['identity'] == {'version': 1, 'name': name, 'look': look}
    pause(page)
    return {'id':slot['id'], 'name':name, 'look':look}


def edit(page, slot, report, output):
    original = page.evaluate('DC_APP.getStore().active()')
    live = page.evaluate('DC_APP.sim.serialize()')
    page.click('#editAppearance')
    page.click('[data-preset="0"]')
    page.fill('#characterName', 'Descartar')
    next_cut = 1 - slot['look']['outfit']
    page.get_by_role('combobox', name='Corte', exact=True).select_option(str(next_cut))
    assert page.evaluate('DC_APP.creator.preview.appearance.outfit') == next_cut
    page.click('#compareAppearance')
    frame(page, slot['name'], slot['look'], True, report)
    page.click('#closeCreator')
    assert page.evaluate('DC_APP.getStore().active()') == original
    page.click('#editAppearance')
    assert page.get_by_role('combobox', name='Corte', exact=True).input_value() == str(slot['look']['outfit'])
    look = {**slot['look'], 'outfit':next_cut, 'coat':4, 'skin':7, 'hairStyle':6, 'hairVolume':.9, 'browMatch':False}
    name = slot['name'] + ' Río'
    page.get_by_role('combobox', name='Corte', exact=True).select_option(str(next_cut))
    for key in ('coat', 'skin'):
        select_color(page, key, look[key])
    page.select_option('#characterHairStyle', '6')
    set_slider(page, 'hairVolume', 90)
    page.locator('#characterBrowMatch').uncheck()
    page.fill('#characterName', name)
    page.select_option('#characterFocus', 'face')
    frame(page, name, look, True, report)
    page.screenshot(path=output/'editor.png')
    page.click('#commitCreator')
    changed = page.evaluate('DC_APP.getStore().active()')
    assert changed['id'] == original['id'] and changed['revision'] == original['revision'] + 1
    assert changed['data']['identity'] == {'version':1, 'name':name, 'look':look}
    changed_progress = {k for k in live if k != 'identity' and live[k] != changed['data'][k]}
    assert not changed_progress, changed_progress
    slot.update(name=name, look=look)


def import_file(page, file, count):
    with page.expect_file_chooser() as chooser:
        page.click('#libraryImport')
    chooser.value.set_files(file)
    page.wait_for_function('n => DC_APP.getStore().list().length === n', arg=count)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=ROOT)
    parser.add_argument('--out', type=Path, default=ROOT/'artifacts/player-identity')
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    data = (args.root/'index.html').read_bytes()
    sha = hashlib.sha256(data).hexdigest()
    errors, external, samples, slots = [], [], [], []
    with game_origin(args.root) as origin, sync_playwright() as pw:
        browser = pw.chromium.launch(**launch_options())
        def fresh():
            ctx = browser.new_context(viewport={'width':960, 'height':720}, reduced_motion='reduce', accept_downloads=True)
            return ctx, boot(ctx, origin, len(data), sha, errors, external)
        ctx, page = fresh()
        page.click('#freeRoam')
        for i, profile in enumerate(PROFILES):
            if i:
                page.click('#pauseSaves')
                page.click('#libraryNew')
            slots.append(create(page, profile, samples))
            print(profile[1], 'created and drawn', flush=True)
        edit(page, slots[-1], samples, args.out)
        page.click('#pauseSaves')
        with page.expect_download() as dl:
            page.click('#libraryExportAll')
        exported = args.out/'perfiles.json'
        dl.value.save_as(exported)
        bundle = json.loads(exported.read_text())
        assert bundle['format'] == 'distrito-cero-collection' and len(bundle['slots']) == len(slots)
        identities = {s['data']['identity']['name']:s['data']['identity']['look'] for s in bundle['slots']}
        assert identities == {s['name']:s['look'] for s in slots}
        ctx.close()
        ctx, page = fresh()
        page.click('#landingSaves')
        import_file(page, exported, len(slots))
        imported = page.evaluate('DC_APP.getStore().list()')
        assert not ({s['id'] for s in slots} & {s['id'] for s in imported})
        for slot in slots:
            card = page.locator('.save-card').filter(has=page.get_by_text(slot['name'], exact=True))
            card.locator('.slot-load').click()
            frame(page, slot['name'], slot['look'], False, samples)
            if slot is slots[-1]:
                page.screenshot(path=args.out/'partida-importada.png')
            pause(page)
            page.click('#pauseSaves')
        legacy = next(s['data'] for s in bundle['slots'] if s['data']['identity']['look']['outfit'] == 1)
        legacy['identity']['name'] = 'Histórica'
        del legacy['identity']['look']['outfit']
        old = args.out/'partida-anterior.json'
        old.write_text(json.dumps({'format':'distrito-cero-slot','version':1,'name':'Partida anterior','data':legacy},ensure_ascii=False))
        import_file(page, old, len(slots) + 1)
        card = page.locator('.save-card').filter(has=page.get_by_text('Histórica', exact=True))
        card.locator('.slot-load').click()
        frame(page, 'Histórica', {**legacy['identity']['look'], 'outfit':0}, False, samples)
        ctx.close()
        browser.close()
    assert not errors and not external, (errors, external)
    (args.out/'reporte.json').write_text(json.dumps({'htmlSha256':sha, 'profiles':len(slots), 'frames':samples, 'runtimeErrors':errors, 'externalRequests':external}, indent=2, ensure_ascii=False)+'\n')
    print(f'{len(slots)} profiles, {len(samples)} verified WebGL frames, export/import round-trip, SHA-256 {sha}', flush=True)


if __name__ == '__main__':
    main()
