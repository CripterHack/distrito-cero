"""Capture the seeded resident’s eyelids with the registered v0.20.37 street camera."""
import argparse
import base64
from hashlib import sha256
import json
from pathlib import Path
import struct
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools/qa'))
from capture_resident_gaze import PHOTO, PREPARE, SCRIPT, SETUP, launch_options, load_page, sync_playwright


# Keep the live draw, mesh, pose, target, lighting and camera. Vary only the
# green component of this resident's material-52 instance for the phase controls.
# With closure=null the actual CPU and GPU paths run without overriding the signal.
SHOT = """opts => {
 const r=marketQA.r,add=r.add,photo=(%s);
 let writes=0,nativeGreen;
 r.add=function(list,mesh,...a) {
   if(list===r.dynamic && (mesh==='marketPed0'||mesh==='marketPed1')){
     nativeGreen=a[6][1];writes++;
     if(opts.closure!==null)a[6]=[a[6][0],1-opts.closure,a[6][2]];
   }
   return add.call(this,list,mesh,...a);
 };
 try{
   const frame=photo(opts);
   if(writes!==1)throw Error('Expected exactly one resident instance');
   return {...frame,nativeGreen};
 }finally{r.add=add}
}""" % PHOTO

# Locate a real pause on the pedestrian's route that includes the published
# ped:38 face-clock window. Both game versions step through the same world.
SEEK = """() => {
 const {ped,sim,settle}=marketQA;
 const onset=2.687241565,period=3.824455722,dt=1/60;
 for(let tick=0;tick<7200;tick++){
   const until=onset+period*Math.ceil((sim.time-onset)/period)-sim.time;
   if(until>=dt && until<2*dt && ped.sidewalkRoute.wait>.45 && !ped.sidewalkRoute.turn &&
      !ped.sidewalkRoute.brake && !ped.moveSpeed && Math.cos(ped.yaw)>.99)
     return {ticks:tick,time:sim.time,until,id:ped.personId};
   settle(dt);
 }
 throw Error('No stationary forward-facing blink found within 120 seconds');
}"""


def capture(html, out, smoke):
    raw = html.read_bytes()
    out.mkdir(parents=True, exist_ok=False)
    errors = []
    report = {'htmlSha256': sha256(raw).hexdigest(), 'frames': {}, 'errors': errors}
    with sync_playwright() as pw, pw.chromium.launch(**launch_options()) as browser:
        page = load_page(browser, raw.decode(), errors)
        environment = page.evaluate(SETUP)
        environment.pop('clips')
        environment.update(page.evaluate(PREPARE))
        report.update(environment=environment, stage=page.evaluate(SCRIPT.read_text()), browser=browser.version,
                      version=page.locator('meta[name="application-version"]').get_attribute('content'))

        def photo(name, view, angle, closure=None, reset=True):
            frame = page.evaluate(SHOT, dict(view=view, angle=angle, neutral=False, reset=reset, closure=closure))
            png = base64.b64decode(frame.pop('png'))
            pose = frame.pop('pose')
            frame['poseSha256'] = sha256(struct.pack(f'<{len(pose)}f', *pose)).hexdigest()
            (out / f'{name}.png').write_bytes(png)
            report['frames'][name] = dict(**frame, pngSha256=sha256(png).hexdigest(), angle=angle,
                                          view=view, closureOverride=closure)
            print(name, flush=True)

        views = ('detail0',) if smoke else ('detail0', 'detail1')
        for view in views:
            for phase, closure in [('closed', 1), ('half', .5), ('open', 0)]:
                for direction, angle in [('center', 0), ('left', -45), ('right', 45)]:
                    if not smoke or (phase != 'half' and direction != 'center'):
                        photo(f'{view}-{phase}-{direction}', view, angle, closure)
        if not smoke:
            report['sequenceStart'] = page.evaluate(SEEK)
            for tick in range(16):
                if tick:
                    page.evaluate('marketQA.settle(1/60)')
                photo(f'seq-{tick:02}', 'detail0', 0, reset=(tick == 0))
                if tick == 7:
                    photo('pause', 'detail0', 0, reset=False)
                    photo('seq-07-open', 'detail0', 0, closure=0, reset=False)
        if errors:
            raise RuntimeError(errors)
    (out / 'capturas.json').write_text(json.dumps(report, indent=2, ensure_ascii=False) + '\n')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--html', type=Path, required=True)
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--smoke', action='store_true', help='Capture and check the four LOD0 open/closed fixation controls')
    args = parser.parse_args()
    capture(args.html, args.out, args.smoke)
    if args.smoke:
        from medir import read, verify_front
        report, images = read(args.out)
        result = verify_front(report, images)
        (args.out / 'smoke.json').write_text(json.dumps(result, indent=2) + '\n')
        print('Blink WebGL smoke passed for both eyelids and both lateral fixations')
