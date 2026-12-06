"""Read the packed resident texture before and after a native WebGL context recovery."""
import argparse
import hashlib
import json
import sys
from pathlib import Path
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread
from urllib.parse import quote

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tests'))
from qa_support import launch_options

READ = """async () => {
    const r = DC_APP.renderer, gl = r.gl;
    if (!await r.marketPedReady) throw Error('Resident atlas did not load');
    const previous = gl.getParameter(gl.READ_FRAMEBUFFER_BINDING);
    const fb = gl.createFramebuffer();
    const levels = [];
    gl.bindFramebuffer(gl.READ_FRAMEBUFFER, fb);
    try {
        for (let level = 0; level <= 6; level++) {
            gl.framebufferTexture2D(gl.READ_FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, r.marketPedTexture, level);
            if (gl.checkFramebufferStatus(gl.READ_FRAMEBUFFER) !== gl.FRAMEBUFFER_COMPLETE) throw Error('Incomplete mip level ' + level);
            const tile = 256 >> level, rects = {
                body: [0, 0, 2*tile, 6*tile],
                orbitalLeft: [0, 6*tile, tile, 2*tile],
                orbitalUpperRight: [tile, 7*tile, tile, tile],
                gaze: [tile, 6*tile, tile, tile],
            };
            const hashes = {};
            for (const [name, [x,y,w,h]] of Object.entries(rects)) {
                const pixels = new Uint8Array(4*w*h);
                gl.readPixels(x,y,w,h,gl.RGBA,gl.UNSIGNED_BYTE,pixels);
                const hash = new Uint8Array(await crypto.subtle.digest('SHA-256',pixels));
                hashes[name] = Array.from(hash, v => v.toString(16).padStart(2,'0')).join('');
            }
            levels.push(hashes);
        }
        if (gl.getError() !== gl.NO_ERROR) throw Error('WebGL readback failed');
    } finally {
        gl.bindFramebuffer(gl.READ_FRAMEBUFFER, previous);
        gl.deleteFramebuffer(fb);
    }
    return levels;
}"""


def read_atlas(browser, html, restore=False):
    errors = []
    source_hash = hashlib.sha256(html.read_bytes()).hexdigest()
    handler = partial(SimpleHTTPRequestHandler, directory=str(html.resolve().parent))
    with ThreadingHTTPServer(('127.0.0.1', 0), handler) as server, browser.new_page(viewport={'width': 420, 'height': 300}) as page:
        Thread(target=server.serve_forever, daemon=True).start()
        page.set_default_timeout(120000)
        page.on('pageerror', lambda exc: errors.append(str(exc)))
        page.add_init_script("""
            localStorage.setItem('distrito-cero:settings:v1', JSON.stringify({quality:'eco', sound:false, rain:false, bloom:false}));
        """)
        page.goto(f'http://127.0.0.1:{server.server_port}/{quote(html.name)}', wait_until='domcontentloaded', timeout=120000)
        page.wait_for_function('!!window.DC_APP?.graphics', timeout=120000)
        page.evaluate('DC_APP.stopFrame()')
        levels = page.evaluate(READ)
        print(f'{html.name}: read seven mip levels', flush=True)
        if restore:
            page.evaluate("""() => {
                window.previousRenderer = DC_APP.renderer;
                previousRenderer.gl.getExtension('WEBGL_lose_context').loseContext();
            }""")
            page.wait_for_function('DC_APP.graphics.state === "lost"')
            page.locator('#recoveryRetry').focus()
            page.keyboard.press('Enter')
            page.wait_for_function('DC_APP.graphics.state === "recovered"', timeout=120000)
            assert page.evaluate('previousRenderer !== DC_APP.renderer && previousRenderer.resources.stats().total === 0')
            print('Renderer rebuilt', flush=True)
            assert page.evaluate(READ) == levels, 'Mip content changed after context recovery'
            page.locator('#recoveryResume').focus()
            page.keyboard.press('Enter')
            page.wait_for_function('DC_APP.graphics.state === "ready"')
        server.shutdown()
        assert not errors, errors
        assert hashlib.sha256(html.read_bytes()).hexdigest() == source_hash, 'Build changed during capture'
        return {'htmlSha256': source_hash, 'levels': levels}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ['reference', 'candidate', 'output']:
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    with sync_playwright() as pw, pw.chromium.launch(**launch_options()) as browser:
        baseline = read_atlas(browser, args.reference)
        current = read_atlas(browser, args.candidate, restore=True)
        for old, new in zip(baseline['levels'], current['levels'], strict=True):
            assert all(old[key] == new[key] for key in ('body', 'orbitalLeft', 'orbitalUpperRight')), 'Neighboring chart changed'
            assert old['gaze'] != new['gaze'], 'Expected the added gaze chart in every level'
        result = {'browser': browser.version, 'reference': baseline, 'candidate': current, 'recoveredMipLevels': 7}
    args.output.write_text(json.dumps(result, indent=2) + '\n')


if __name__ == '__main__':
    main()
