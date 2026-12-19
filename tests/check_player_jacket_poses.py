"""Check the urban jacket in 210 base samples and optional sets (40 reload phases with --nomada).

Run python3 tests/check_player_jacket_poses.py --extra --builds --mixed --nomada --out artifacts/poses.json
with the current build, Playwright, Chromium and Blender. Uses the game's CPU DQ
reference, not a collision check against other garments, equipment or skin.
"""
import argparse
import base64
import hashlib
import json
from pathlib import Path
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[1]

CAPTURE = r"""async ({matrix,extra,builds,mixed,nomada}) => {
 const {DC:D, DC_APP:app, DCCharacterBenchmark:stage}=window;
 const r=app.renderer, g=r.gl, fit=D.JacketFit;
 app.stopFrame();qaStopFrames();window.requestAnimationFrame=()=>0;
 await r.humanReady;
 if(!await r.playerOutfitReady)throw Error('Missing urban outfit');
 r.quality='high';
 const env=stage.init();
 function source(mesh){
  const values=new Float32Array(mesh.count*16);
  g.bindBuffer(g.ARRAY_BUFFER,mesh.vbo);g.getBufferSubData(g.ARRAY_BUFFER,0,values);
  return values;
 }
 const data=source(r.meshes.playerOutfit_jacket), shirt=source(r.meshes.playerOutfit_shirt);
 const stitches=new Set();
 for(let i=0;i<shirt.length;i+=16)stitches.add(shirt.subarray(i,i+3).join(','));
 // Weld UV splits only when all influences agree. Keep the mixed armhole faces.
 const ids=new Map(), vertices=[], faces=[];
 for(let i=0;i<data.length;i+=48){
  const face=[i,i+16,i+32].map(j=>{
   const point=data.subarray(j,j+3), key=point.join(',');
   const joints=data.subarray(j+8,j+12), weights=data.subarray(j+12,j+16);
   if(!ids.has(key)){
    ids.set(key,vertices.length);vertices.push({point,joints,weights,shared:stitches.has(key)});
   }else{
    const v=vertices[ids.get(key)];
    if(joints.some((k,l)=>k!==v.joints[l])||weights.some((w,l)=>w!==v.weights[l]))throw Error('Split seam');
   }
   return ids.get(key);
  });
  if(new Set(face).size===3)faces.push(face);
 }
 const frames={}, shifts={}, palettes={};
 const cuffCount=vertices.filter(v=>v.point[1]<=.91).length;
 const sharedCount=vertices.filter(v=>v.shared).length;
 // The v0.20.44 reference predates the post-skin corrective.
 const useMotion=typeof fit.motion==='function';
 function sample(name,matrices,build,neck,drop,seat=0){
  if(matrices.length!==49*16)throw Error('Unexpected skeleton');
  const palette=D.DualQuaternion.pack(matrices);
  palettes[name]=btoa(String.fromCharCode(...new Uint8Array(matrices.buffer,matrices.byteOffset,matrices.byteLength)));
  const controls=useMotion?fit.pose(matrices,build):null;
  let maxShiftMm=0,maxCuffMm=0,maxStitchMm=0;
  const coords=new Float32Array(3*vertices.length);
  vertices.forEach(({point,joints,weights,shared},i)=>{
   const shape=D.Appearance.shapePoint(point,54,build,0,neck);
   const rest=D.CharacterFit.point(fit.flex(shape,joints,weights,build,seat),drop);
   const posed=D.DualQuaternion.transform(palette,rest,joints,weights);
   const final=useMotion?fit.motion(controls,posed.slice(),point,joints,weights):posed;
   const shift=1000*Math.hypot(final[0]-posed[0],final[1]-posed[1],final[2]-posed[2]);
   if(!Number.isFinite(shift))throw Error('Nonfinite correction '+name);
   maxShiftMm=Math.max(maxShiftMm,shift);
   if(point[1]<=.91)maxCuffMm=Math.max(maxCuffMm,shift);
   if(shared)maxStitchMm=Math.max(maxStitchMm,shift);
   coords.set(final,3*i);
  });
  shifts[name]={maxShiftMm,maxCuffMm,maxStitchMm};
  frames[name]=btoa(String.fromCharCode(...new Uint8Array(coords.buffer)));
 }
 const preset=D.Appearance.presets.find(p=>p.id==='nomada').look;
 function staged(key,settings,pose,spec=matrix.poses[pose]){
  const view=stage.applyCase({look:{...preset,...settings},time:matrix.time,pose,sample:spec,
                              light:'neutral',daylight:matrix.lights.neutral,yaw:.65});
  if(!view.storageUntouched||!view.liveSimulationUntouched||r.dynamic.playerOutfit_jacket[15]!==200)
   throw Error('Unexpected scene for '+key);
  if(pose==='reload'&&view.equipment.phase!=='Recargar')throw Error('Missing reload');
  const [build,,,neck,,,,seat]=r.appearancePixels;
  if(build!==Math.fround(settings.build)||neck!==Math.fround(settings.neck))throw Error('Wrong profile');
  sample(key,r.heroPalette,build,neck,r.motionDebug.neckDrop,seat);
 }
 for(const [profile,settings] of Object.entries(matrix.profiles)){
  for(const pose of Object.keys(matrix.poses))staged(profile+'_'+pose,settings,pose);
 }
 if(extra){
  const {neutral,extreme}=matrix.profiles;
  for(const [profile,look] of Object.entries({extreme,neutral})){
   for(const phase of [12,25,32,52,72,75,92])
    staged('extra_'+profile+'_reload'+phase,look,'reload',{...matrix.poses.reload,reload:phase/100});
  }
  for(const [label,build] of [['minus100',-1],['plus35',.35]])
   staged('extra_'+label+'_aim',{...neutral,build},'aim');
  for(const [label,side] of [['n',-1],['p',1]]){
   const actor={lookYaw:side*.85,lookPitch:.14,lookRoll:side*.03};
   for(const [profile,look] of Object.entries({neutral,extreme}))
    staged('extra_'+profile+'_turn_'+label+'085',{...look,build:1},'neck',{...matrix.poses.neck,actor});
  }
 }
 if(builds){
  for(let step=-100;step<=100;step+=10)for(const pose of ['aim','reload']){
   staged('build'+step+'_'+pose,{...matrix.profiles.neutral,build:step/100},pose);
  }
 }
 if(mixed){
  for(const length of [-100,-50,0,50,100]){
   const look={...matrix.profiles.neutral,build:1,neckLength:length/100};
   staged('mixed_neck'+length+'_reload',look,'reload');
  }
  for(const step of [99,100])for(const pose of ['aim','reload']){
   staged('mixed_build'+step+'_'+pose,{...matrix.profiles.light,build:step/100},pose);
  }
 }
 if(nomada){
  // Match the factory preset and chronological palette order of specs/021.
  for(let i=0;i<40;i++){
   const phase=2+2.5*i;
   const key='nomada_reload'+phase.toFixed(1).padStart(4,'0');
   staged(key,preset,'reload',{...matrix.poses.reload,reload:phase/100});
  }
 }
 for(const side of [-1,1])for(const length of [-1,0,1])for(const build of [-1,0,1]){
  const neckDrop=D.CharacterFit.drop(length);
  for(const neck of [-1,0,1])for(const yaw of [.4,.62,.8]){
   const actor={lookYaw:side*yaw,lookPitch:.14,lookRoll:side*.03,neckDrop};
   const key='t_'+[side,length,build,neck,yaw].join('_');
   sample(key,D.SkinRig.pose(actor,matrix.time).matrices,build,neck,neckDrop);
  }
 }
 return {env,count:vertices.length,faces,frames,cuffCount,sharedCount,shifts,palettes};
}"""


def capture(html, extra, builds, mixed, nomada):
    from playwright.sync_api import sync_playwright
    from character_benchmark import FIX
    from tools.qa.character_matrix import load_matrix
    from qa_support import launch_options

    matrix = load_matrix(ROOT/'tests/benchmarks/characters.json')
    with sync_playwright() as pw, pw.chromium.launch(**launch_options()) as browser:
        page = browser.new_page(viewport={'width': 230, 'height': 220}, device_scale_factor=1)
        errors = []
        page.on('pageerror', lambda e: errors.append(str(e)))
        page.set_content(html.decode().replace('<script>', '<script>'+FIX, 1), timeout=180000)
        page.wait_for_function('!!window.DC_APP', polling=50, timeout=180000)
        page.add_script_tag(path=ROOT/'tools/qa/character_stage.js')
        data = page.evaluate(CAPTURE, dict(matrix=matrix, extra=extra, builds=builds, mixed=mixed, nomada=nomada))
        data['env']['browser'] = browser.version
        assert not errors, errors
    return data


def check_geometry():
    from mathutils.bvhtree import BVHTree
    import numpy as np

    data = json.load(sys.stdin)
    faces = data['faces']
    assert (data['count'], len(faces)) == (2797, 5164)
    corners = [set(face) for face in faces]
    counts = {}
    for name, raw in data['frames'].items():
        xyz = np.frombuffer(base64.b64decode(raw), dtype='<f4').reshape(data['count'], 3)
        assert np.isfinite(xyz).all(), name
        tree = BVHTree.FromPolygons(xyz.tolist(), faces, all_triangles=True)
        counts[name] = sum(1 for a, b in tree.overlap(tree) if a < b and corners[a].isdisjoint(faces[b]))
    print('PAIRS '+json.dumps(counts), flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--html', type=Path, default=ROOT/'index.html')
    parser.add_argument('--out', type=Path)
    parser.add_argument('--extra', action='store_true',
                        help='Also check 20 staged reload, aim and wide-turn samples.')
    parser.add_argument('--builds', action='store_true',
                        help='Also stage aim and reload for 21 evenly spaced builds.')
    parser.add_argument('--mixed', action='store_true',
                        help='Check high builds with the light profile and five neck lengths.')
    parser.add_argument('--nomada', action='store_true',
                        help='Check 40 rifle reload phases with the original Nómada preset.')
    args = parser.parse_args()
    html = args.html.read_bytes()
    data = capture(html, args.extra, args.builds, args.mixed, args.nomada)
    report = dict(htmlSha256=hashlib.sha256(html).hexdigest(), environment=data.pop('env'),
                  vertices=data['count'], triangles=len(data['faces']),
                  cuffVertices=data.pop('cuffCount'), sharedVertices=data.pop('sharedCount'))
    shifts = data.pop('shifts')
    palettes = data.pop('palettes')
    command = ['blender', '-b', '-t', '1', '--python-exit-code', '1', '-P', str(Path(__file__).resolve()), '--', '--geometry']
    res = subprocess.run(command, text=True, input=json.dumps(data), stdout=subprocess.PIPE)
    if res.returncode:
        raise RuntimeError(res.stdout)
    counts = json.loads(next(line[6:] for line in res.stdout.splitlines() if line.startswith('PAIRS ')))
    expected_counts = {'benchmark': 48, 'turns': 162}
    if args.extra:
        expected_counts['extra'] = 20
    if args.builds:
        expected_counts['builds'] = 42
    if args.mixed:
        expected_counts['mixed'] = 9
    if args.nomada:
        expected_counts['nomada'] = 40
    groups = {label: {} for label in expected_counts}
    prefixes = {'t_': 'turns', 'extra_': 'extra', 'build': 'builds', 'mixed_': 'mixed', 'nomada_': 'nomada'}
    for name, n in counts.items():
        label = next((v for k, v in prefixes.items() if name.startswith(k)), 'benchmark')
        groups[label][name] = n
    for label, expected in expected_counts.items():
        samples = groups[label]
        assert len(samples) == expected
        pose_bytes = b''.join(base64.b64decode(palettes[k]) for k in sorted(samples))
        report[label] = dict(pairs=sum(samples.values()), affected=sum(n > 0 for n in samples.values()),
                             palettesSha256=hashlib.sha256(pose_bytes).hexdigest(),
                             samples={k: dict(pairs=n, **shifts[k]) for k, n in samples.items()})
        print(label, len(samples), 'samples,', sum(samples.values()), 'intersecting pairs')
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(json.dumps(report, indent=2)+'\n')
    assert report['cuffVertices'] == 141 and report['sharedVertices'] == 322
    assert max(row['maxStitchMm'] for row in shifts.values()) < 1e-5
    assert max(row['maxCuffMm'] for row in shifts.values()) < 1e-5
    assert not any(counts.values()), {k: n for k, n in counts.items() if n}


if __name__ == '__main__':
    if '--geometry' in sys.argv:
        check_geometry()
    else:
        main()
