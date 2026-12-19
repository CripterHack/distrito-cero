"""Optional SLICE-06 integration check. Two launches, one throwaway native profile."""
from contextlib import contextmanager
import hashlib
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tests'))
from native_support import game_origin, navigate_and_hash
from qa_support import launch_options

SLOT = Path(__file__).with_name('antes-de-la-terminal.json')
BUILD = json.loads((ROOT / 'build-info.json').read_text())
RAW = 'localStorage.getItem(DC.SaveStore.KEY)'
ACTIVE = 'DC_APP.getStore().active()'
NATIVE = """Object.getPrototypeOf(localStorage) === Storage.prototype
    && String(Storage.prototype.setItem).includes('[native code]')"""
SETTINGS = """if (!localStorage.getItem('distrito-cero:settings:v1'))
    localStorage.setItem('distrito-cero:settings:v1', JSON.stringify({
        quality:'eco', sound:false, rain:false, bloom:false
    }));"""


@contextmanager
def game(pw, profile, origin, audit):
    errors = []

    def only_local(route):
        if route.request.url.startswith(origin + '/'):
            route.continue_()
        else:
            audit['externalRequests'] += 1
            route.abort()

    opts = launch_options()
    opts['args'] += ['--disable-background-networking', '--no-proxy-server',
                     '--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE 127.0.0.1']
    with pw.chromium.launch_persistent_context(profile, service_workers='block', **opts) as browser:
        browser.route('**/*', only_local)
        browser.add_init_script(SETTINGS)
        page = browser.pages[0] if browser.pages else browser.new_page()
        page.on('pageerror', lambda exc: errors.append(str(exc)))
        page.set_default_timeout(120000)
        response, digest = navigate_and_hash(page, origin, BUILD['htmlBytes'])
        assert response.status == 200 and digest == BUILD['htmlSha256']
        page.wait_for_function('!!window.DC_APP', polling=50)
        page.evaluate('DC_APP.stopFrame()')
        page.evaluate('DC_APP.renderer.humanReady')
        audit['nativeStorage'].append(page.evaluate(NATIVE))
        assert all(audit['nativeStorage'])
        print('Navegador listo y Web Storage nativo', file=sys.stderr, flush=True)
        yield page
        assert not audit['externalRequests'] and not errors, (audit, errors)


def steps(page, count):
    page.evaluate("""count => {
        const app = DC_APP;
        if (app.mode !== 'play' || app.frameRequest != null) throw Error('Unexpected clock');
        for (let i = 0; i < count; i++) {
            app.sim.step(1/60, app.input());
            app.processEvents();
        }
    }""", count)


def open_slot(page, slot):
    page.click('[data-slot="' + slot['id'] + '"] .slot-load')
    assert page.evaluate("DC_APP.mode === 'play'")
    state = page.evaluate('DC_APP.sim.serialize()')
    for name in ('identity', 'equipment', 'story', 'cash', 'heat', 'player'):
        assert state[name] == slot['data'][name], name


def run(pw, profile, origin):
    audit = dict(externalRequests=0, nativeStorage=[])
    source = json.loads(SLOT.read_bytes())
    with game(pw, profile, origin, audit) as page:
        assert page.evaluate('DC_APP.getStore().list()') == []
        page.click('#landingSaves')
        with page.expect_file_chooser() as picker:
            page.click('#libraryImport')
        picker.value.set_files(SLOT)
        page.wait_for_function("document.getElementById('saveFile').value === ''")
        imported = page.evaluate(ACTIVE)
        assert imported['name'] == source['name'] and imported['data'] == source['data']
        print('Partida importada intacta', file=sys.stderr, flush=True)
        open_slot(page, imported)
        page.keyboard.down('w')
        steps(page, 100)
        page.keyboard.up('w')
        assert page.evaluate("DC_APP.sim.getContext()?.action === 'story'")
        page.keyboard.press('e')
        steps(page, 180)
        assert page.evaluate('DC_APP.sim.uploading && Math.abs(DC_APP.sim.upload - 3) < 1e-6')
        page.keyboard.press('Escape')
        page.click('#pauseSaves')
        page.click('#librarySaveCurrent')
        page.click('.slot-duplicate')
        partial, = page.evaluate('DC_APP.getStore().list().filter(s => s.id !== DC_APP.activeSlot.id)')
        assert partial['data']['story'] == 4 and partial['data']['heat'] > 0
        assert partial['data']['cash'] == source['data']['cash']
        print('Copia de transmisión creada', file=sys.stderr, flush=True)
        open_slot(page, page.evaluate(ACTIVE))
        steps(page, 540)
        complete = page.evaluate(ACTIVE)
        assert complete['id'] == imported['id'] and complete['data']['story'] == 5
        assert complete['data']['cash'] == source['data']['cash'] + 900
        assert complete['data']['heat'] > 0
        assert page.evaluate("id => DC_APP.getStore().get(id)", partial['id']) == partial
        print('Autoguardado de Última salida', file=sys.stderr, flush=True)
        raw = page.evaluate(RAW)

    with game(pw, profile, origin, audit) as page:
        same_bytes = page.evaluate(RAW) == raw
        assert same_bytes
        print('Catálogo conservado al reiniciar', file=sys.stderr, flush=True)
        assert page.evaluate(ACTIVE) == complete
        page.click('#landingSaves')
        open_slot(page, complete)
        assert page.evaluate("DC_APP.sim.wanted > 0 && !DC_APP.sim.uploading")
        page.keyboard.press('Escape')
        page.click('#pauseSaves')
        open_slot(page, partial)
        print('Reapertura de la copia intermedia', file=sys.stderr, flush=True)
        assert page.evaluate("""DC_APP.sim.wanted > 0 && DC_APP.sim.upload === 0
            && !DC_APP.sim.uploading && DC_APP.sim.getContext()?.action === 'story'""")
        preserved = all(slot['data'][key] == source['data'][key]
                        for slot in (partial, complete) for key in ('identity', 'equipment'))
        assert preserved
        return dict(version=BUILD['version'], htmlSha256=BUILD['htmlSha256'],
                    slotSha256=hashlib.sha256(SLOT.read_bytes()).hexdigest(),
                    browser=page.evaluate('navigator.userAgent'), origin='HTTP loopback',
                    sameBytesAfterRestart=same_bytes, **audit,
                    renderMode='WebGL boot, stopped frame loop, simulation at 60 Hz',
                    identityAndEquipmentPreserved=preserved,
                    saves=[{k: slot['data'][k] for k in ('story', 'cash', 'heat')}
                           for slot in (partial, complete)])


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Run with Python assertions enabled')
    with game_origin(ROOT) as url, TemporaryDirectory(prefix='dc-slice-') as temp, sync_playwright() as pw:
        result = run(pw, temp, url)
    print(json.dumps(result, indent=2, ensure_ascii=False))
