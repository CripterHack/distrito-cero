"""Compare the cancelled reload at fixed simulation ticks in SPEC-002."""
import argparse
import base64
import hashlib
import json
from pathlib import Path
import sys

from PIL import Image, ImageDraw, ImageFont
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'qa/reload-v02048'))
import tomas

TICKS = [0, 7, 12, 17, 20, 24]
SCENE = """s.equipment.ammo.pistol.loaded-=3;
 if(!s.equipWeapon('rifle'))throw Error('Cambio rechazado');
 for(let i=0;i<c.tick;i++){
  s.time+=1/60;
  s.equipmentStep(1/60,{});
 }
 const draw=r.drawEquipment;
 let gap,offset;
 r.drawEquipment=function(sim,m,e){
  const p=m.palmContacts.L,anchor=m.partPoint('magazine',m.magazine.surface);
  gap=1000*Math.hypot(p.x-anchor[0],p.y-anchor[1],p.z-anchor[2]);
  offset=1000*Math.hypot(...m.magazine.offset);
  return draw.call(this,sim,m,e);
 };
 r.render(s);r.gl.finish();
 r.drawEquipment=draw;"""
FRAME = """c=>{
 const r=DC_APP.renderer,m=DCCharacterBenchmark.applyCase(c),e=r.equipmentStats;
 if(!m.storageUntouched||!m.liveSimulationUntouched||m.actors!==1||m.characterLOD[0]!==1||
   m.selected!=='rifle'||e.selected!=='pistol'||!e.handoff||m.reloadId!==null||m.loaded!==9||
   !Number.isFinite(m.gap)||!Number.isFinite(m.offset))throw Error('Transición incorrecta');
 return {png:r.canvas.toDataURL('image/png').split(',')[1],camera:m.camera,
   gapMm:m.gap,offsetMm:m.offset,loaded:m.loaded,visible:e.selected,selected:m.selected};
}"""


def capture(html, out):
    out.mkdir(parents=True, exist_ok=False)
    raw = html.read_bytes()
    script = tomas.setup()
    assert script.count('r.render(s);r.gl.finish();') == 1
    script = script.replace('r.render(s);r.gl.finish();', SCENE)
    script = script.replace('return {glError,', 'return {gap,offset,loaded:s.equipment.ammo.pistol.loaded,glError,')
    report = dict(html=hashlib.sha256(raw).hexdigest(), frames=[])
    errors = []
    with sync_playwright() as pw, pw.chromium.launch(**tomas.captura.launch_options()) as browser:
        page = browser.new_page(viewport={'width': 600, 'height': 520}, offline=True)
        page.on('pageerror', lambda e: errors.append(str(e)))
        page.set_content(raw.decode().replace('<script>', '<script>' + tomas.captura.FIX, 1), timeout=360000)
        page.wait_for_function('!!window.DC_APP', timeout=360000, polling=50)
        page.evaluate("""async()=>{
          DC_APP.stopFrame();qaStopFrames();window.requestAnimationFrame=()=>0;
          const r=DC_APP.renderer;await r.humanReady;
          if(!(await r.playerOutfitReady))throw Error('Falta la prenda');
          r.quality='high';
        }""")
        page.add_script_tag(content=script)
        report['environment'] = dict(browser=browser.version, **page.evaluate('DCCharacterBenchmark.init()'))
        profiles = page.evaluate('Object.fromEntries(DC.Appearance.presets.map(p=>[p.id,p.look]))')
        case = dict(tomas.cases(profiles))['nomada_perfil']
        case.update(height=1.135, focusX=-.035, focusZ=.34, lift=.015, yaw=-1.17, distance=.853)
        report['case'] = case
        for tick in TICKS:
            row = page.evaluate(FRAME, dict(case, tick=tick))
            assert not errors, errors
            png = base64.b64decode(row.pop('png'))
            (out / f'{tick}.png').write_bytes(png)
            report['frames'].append(dict(tick=tick, sha256=hashlib.sha256(png).hexdigest(), **row))
            print(tick, row['gapMm'], row['offsetMm'], flush=True)
    (out / 'report.json').write_text(json.dumps(report, indent=2) + '\n')


def gallery(before, after, out):
    out.mkdir(parents=True, exist_ok=True)
    a, b = [json.loads((folder/'report.json').read_text()) for folder in (before, after)]
    assert a['case'] == b['case'] and a['environment'] == b['environment']
    assert a['frames'][0]['sha256'] == b['frames'][0]['sha256']
    assert a['frames'][3]['gapMm'] > 90
    frames = []
    font = ImageFont.truetype('DejaVuSans-Bold.ttf', 22)
    small = ImageFont.truetype('DejaVuSans.ttf', 18)
    for tick, left, right in zip(TICKS, a['frames'], b['frames'], strict=True):
        assert tick == left['tick'] == right['tick']
        assert left['camera'] == right['camera']
        if right['offsetMm'] > .01:
            assert right['gapMm'] < 12
        canvas = Image.new('RGB', (1456, 742), '#10191c')
        draw = ImageDraw.Draw(canvas)
        for x, name, folder, row in [(6, 'Antes    v0.20.48', before, left), (730, 'Ahora    v0.20.49', after, right)]:
            path = folder / f'{tick}.png'
            assert hashlib.sha256(path.read_bytes()).hexdigest() == row['sha256']
            shot = Image.open(path)
            assert shot.size == (720, 624)
            canvas.paste(shot, (x, 60))
            draw.text((x+12, 15), name, font=font, fill='#ffc179' if x == 6 else '#94ddc9')
            caption = "Cargador asentado"
            if row['offsetMm'] > .01:
                caption = (f"Recorrido restante   {row['offsetMm']:.1f} mm"
                           f"     ·     Separación de la palma   {row['gapMm']:.1f} mm")
            assert draw.textlength(caption, font=small) < shot.width - 24
            draw.text((x+12, 702), caption.replace('.', ','), font=small, fill='#f5f6f2')
        draw.text((1435, 21), f'Pistola a fusil     /     Fotograma {tick}     ·     60 Hz',
                  font=small, fill='white', anchor='ra')
        if tick == 17:
            canvas.save(out/'contacto.webp', quality=93)
        frames.append(canvas.resize((1092, 557), Image.Resampling.LANCZOS))
    frames[0].save(out/'retorno.webp', save_all=True, append_images=frames[1:],
                   duration=[600, 420, 420, 1150, 420, 650], loop=0, quality=87)
    (out/'mediciones.json').write_text(json.dumps(dict(before=a, after=b), indent=2) + '\n')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('destination', type=Path)
    parser.add_argument('--gallery', type=Path)
    args = parser.parse_args()
    if args.gallery:
        gallery(args.source, args.destination, args.gallery)
    else:
        capture(args.source, args.destination)
