"""Captura del menú 3D y verificación independiente de su distribución."""
import argparse
import json
from pathlib import Path

from playwright.sync_api import sync_playwright
from vistas import ROOT, launch_options, start

SIZES = [(1366,768), (1920,1080), (1152,640), (768,1024), (844,390), (568,320),
         (390,844), (320,568), (360,640), (820,635), (960,540), (667,375)]


def check_layout(browser, html):
    # Only the markup and shipped styles are needed to check the hit targets.
    page = browser.new_page()
    page.set_content(html.read_text().split('<script>', 1)[0], timeout=120000)
    page.evaluate("""() => {
        document.getElementById('loading').hidden=true;
        document.getElementById('landing').hidden=false;
    }""")
    for w,h in SIZES:
        page.set_viewport_size(dict(width=w, height=h))
        for resume in (False, True):
            clipped = page.evaluate("""resume => {
                document.getElementById('continue').hidden=!resume;
                document.getElementById('continue').textContent='Continuar · '+ 'Mercado'.repeat(6);
                document.getElementById('start').firstChild.nodeValue='Crear personaje ';
                return [...document.querySelectorAll('#landing button:not([hidden]),#buildLabel')].filter(el=>{
                    const {x,y,right,bottom,width,height}=el.getBoundingClientRect();
                    return x<0||y<0||right>innerWidth||bottom>innerHeight||
                        (el.id==='start'&&el.scrollWidth>el.clientWidth)||
                        (el.tagName==='BUTTON' && (height<34||width<34))||
                        !el.contains(document.elementFromPoint(x+width/2,y+height/2));
                }).map(el=>el.id);
            }""", resume)
            assert not clipped, (w,h,resume,clipped)
    page.close()
    return len(SIZES)*2


FRAME = """() => {
 const a=DC_APP,r=a.renderer,g=r.gl;
 if(a.mode!=='menu'||document.querySelector('#landing').hidden)throw Error('Menú no visible');
 const before=JSON.stringify(a.sim.serialize());
 if(!document.querySelector('#start svg')||document.getElementById('start').textContent.trim()!=='Crear personaje')throw Error('Botón de inicio');
 const qualities=[];
 for(const quality of ['balanced','eco','high']){
  r.quality=quality;r.resize();
  g.bindFramebuffer(g.FRAMEBUFFER,r.scene.fb);
  const bits=g.getFramebufferAttachmentParameter(g.FRAMEBUFFER,g.DEPTH_ATTACHMENT,g.FRAMEBUFFER_ATTACHMENT_DEPTH_SIZE);
  g.bindFramebuffer(g.FRAMEBUFFER,null);
  if(bits!==24||!!r.scene.depthTex!==(quality!=='eco')||r.lightVP)throw Error('Profundidad o sombra de '+quality);
  qualities.push([quality,bits]);
 }
 Object.assign(r,{daylight:.62,rain:1,lightTime:-1,lightVP:null});
 r.resize();r.updateCamera(a.sim,0,{menu:true});
 r.render(a.sim);
 const depth=t=>{
  g.bindFramebuffer(g.FRAMEBUFFER,t.fb);
  return g.getFramebufferAttachmentParameter(g.FRAMEBUFFER,g.DEPTH_ATTACHMENT,g.FRAMEBUFFER_ATTACHMENT_DEPTH_SIZE);
 };
 const bits=[depth(r.scene),depth(r.reflection)];
 g.bindFramebuffer(g.FRAMEBUFFER,null);g.finish();
 if(before!==JSON.stringify(a.sim.serialize()))throw Error('Menú modificó la partida');
 return {qualities,width:r.canvas.width,height:r.canvas.height,viewport:[innerWidth,innerHeight],
         eye:r.camera.eye,target:r.camera.target,depth:bits,glError:g.getError(),
         label:document.querySelector('#buildLabel').textContent};
}"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    dest = parser.parse_args().output
    dest.mkdir(exist_ok=True, parents=True)
    html = ROOT/'index.html'
    with sync_playwright() as pw, pw.chromium.launch(**launch_options()) as browser:
        layouts = check_layout(browser, html)
        page, report, errors = start(browser, html)
        page.set_default_timeout(600000)
        page.set_viewport_size(dict(width=1280, height=720))
        frame = page.evaluate(FRAME)
        assert frame['depth']==[24,24] and frame['glError']==0 and report['version'] in frame['label'], frame
        page.screenshot(path=dest/'portada.png')
        from vistas import take, VIEWS
        page.set_viewport_size(dict(width=800, height=450))
        page.evaluate('()=>DC_APP.renderer.resize()')
        from contextlib import redirect_stdout
        import sys
        with redirect_stdout(sys.stderr):
            report['control'] = take(page,dest,'barrio',VIEWS['barrio'])['sha256']
        assert not errors, errors
        report.update(**frame, layouts=layouts)
        print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
