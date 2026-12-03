"""Register a real player's walking hair and the crowd's two distance transitions."""
import argparse
import base64
import hashlib
import json
from pathlib import Path

from capture_market_pedestrian import ROOT, SETUP, launch_options, load_page, sync_playwright


STAGE = Path(__file__).with_name('groom_motion_stage.js')
READ_BINDINGS = """() => {
  const {r} = marketQA, gl = r.gl, counts = {};
  const original = gl.getParameter(gl.ARRAY_BUFFER_BINDING);
  try {
    for (let lod = 0; lod < 3; lod++) for (const name of ['root', 'locks']) {
      const key = 'groom_0_' + lod + '_' + name, mesh = r.meshes[key];
      const vertices = new Float32Array(mesh.count * 16);
      gl.bindBuffer(gl.ARRAY_BUFFER, mesh.vbo);
      gl.getBufferSubData(gl.ARRAY_BUFFER, 0, vertices);
      for (let j = 0; j < vertices.length; j += 16) {
        if (vertices[j + 8] !== 4 || vertices[j + 12] !== 1 ||
            vertices[j + 13] !== 0 || vertices[j + 14] !== 0 || vertices[j + 15] !== 0) {
          throw Error('Hair vertex does not follow the head ' + [key, j / 16]);
        }
      }
      counts[key] = mesh.count;
    }
    if (gl.getError()) throw Error('Cannot read the uploaded groom');
    return counts;
  } finally {
    gl.bindBuffer(gl.ARRAY_BUFFER, original);
  }
}"""
SAVE = ROOT / 'specs/008-jugador-personalizable/partidas/nomada-urbano.json'


def capture(html, output):
    data = html.read_bytes()
    save = SAVE.read_bytes()
    output.mkdir(parents=True, exist_ok=False)
    errors = []
    record = {'html': hashlib.sha256(data).hexdigest(), 'save': hashlib.sha256(save).hexdigest(), 'frames': {}}
    with sync_playwright() as pw, pw.chromium.launch(**launch_options()) as browser:
        page = load_page(browser, data.decode(), errors)
        info = page.evaluate(SETUP)
        record['renderer'] = info['renderer']
        record['chromium'] = browser.version
        record['stage'] = page.evaluate(STAGE.read_text(), json.loads(save)['data'])
        for scene, count in [('walk', 8), ('orbit', 7), ('lod', 4)]:
            for i in range(count):
                name = f'{scene}-{i:02}'
                pair = page.evaluate('args => groomMotion(args)', [scene, i])
                for key in ('visible', 'control'):
                    png = base64.b64decode(pair.pop(key))
                    (output / f'{name}-{key}.png').write_bytes(png)
                    pair[key+'Sha256'] = hashlib.sha256(png).hexdigest()
                print(name, pair['groom'], flush=True)
                record['frames'][name] = pair
        record['boundVertices'] = page.evaluate(READ_BINDINGS)
        if errors:
            raise RuntimeError(errors)
    (output / 'capture.json').write_text(json.dumps(record, separators=(',', ':'))+'\n')


if __name__ == '__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--html', required=True, type=Path)
    parser.add_argument('--output', required=True, type=Path)
    args=parser.parse_args()
    capture(args.html, args.output)
