"""Render prepared states through the game's own Web Audio graph in Chromium."""
import argparse
import base64
import hashlib
import json
import os
from pathlib import Path
import wave

import numpy as np
from playwright.sync_api import sync_playwright

SCENE = r"""async () => {
 const D=DC,s=new D.Simulation(new D.World(1337)),p=s.player,e=s.equipment;
 const hz=48000,seconds=27,fps=30,c=new OfflineAudioContext(2,seconds*hz,hz);
 // The old noise generator uses Math.random. Keep its seed reproducible too.
 Math.random=D.rng(7059);
 window.AudioContext=function(){return c;};
 const audio=new D.Audio();audio.volume=.8;
 await audio.start();
 if(audio.ctx!==c)throw Error('Offline graph did not initialize');
 const app={sim:s,audio,renderer:{camera:{yaw:0}}};
 s.world.cell(0,0);s.cars.length=2;s.events=[];
 const [vehicle,traffic]=s.cars;
 const sounds={},steps=[];
 let maxVoices=0;
 if(audio.footstep){
  const sample=audio.footstep.bind(audio);
  audio.footstep=(sim,k,land,rain)=>{steps.push([sim.time,k,land]);sample(sim,k,land,rain);};
 }
 const emit=name=>{s.emit('sound',name);sounds[name]=(sounds[name]||0)+1;};
 function frame(i){
  const t=s.time=i/fps,at=sec=>i===Math.round(sec*fps);
  const walk=t<5,drive=t>=5.2&&t<10,air=t>=3.5&&t<4.1;
  p.car=drive?0:null;p.grounded=!air;p.landing=at(4.1)?1:0;
  p.moving=walk;p.moveSpeed=walk?(t<2.5?3.3:5.7):0;p.sprintBlend=+(t>=2.5&&walk);
  p.walk+=D.NaturalMotion.frequency(p.moveSpeed,p.sprintBlend)/fps;
  p.yaw=0;p.x=t<2.5?5:11;p.z=t<2.5?4+t*3.3:Math.min(26,12.25+(t-2.5)*5.7);
  Object.assign(vehicle,{x:p.x,z:p.z,parked:!drive,police:false,
   speed:drive?Math.max(0,Math.min((t-5.2)*8,26,(9.93-t)*32)):0,brake:t>=9.12,steerAngle:0});
  const patrol=t>=7&&t<9.35;
  Object.assign(traffic,{x:p.x+(patrol?8.1-t:1.35-t)*19,z:p.z+5,yaw:-Math.PI/2,
   speed:19,parked:false,police:patrol,stolen:false});
  s.wanted=patrol?2:0;
  if(at(5.2)||at(10))emit('door');
  if(at(6.47))emit('horn');
  if(at(10.4)||at(12.5)||at(15.1)){
   e.selected=t<12?'pistol':t<15?'revolver':'rifle';emit('equip');
  }
  if(at(10.7)||at(12.8)||at(15.4)||at(15.53)||at(15.66)||at(15.8))emit('shot');
  if(at(11)||at(13)){
   e.reloadId=e.selected;e.reloading=D.Equipment.get(e.selected).reload;emit('reload');
  }else if(e.reloading>0){
   e.reloading=Math.max(0,e.reloading-1/fps);
   if(!e.reloading){e.reloadId=null;emit('reloadDone');}
  }
  e.charge=t>=16&&t<16.8?(t-16)/.8:0;
  if(at(16.8)){e.selected='gauss';emit('gauss');}
  if(at(17.8)){s.weaponEffects=[{kind:'blast',point:[p.x-7,1,p.z+5]}];emit('explosion');}
  if(at(18.8)){e.selected='emp';emit('emp');}
  audio.music=t>=20&&t<24;
  if(at(25))audio.mute(true);
  if(at(26))audio.mute(false);
  if(at(25.4)||at(26.28))emit('horn');
  D.App.prototype.processEvents.call(app);
  audio.update(s,t>=24&&t<25,+(t>=2.5&&t<7||t>=24),0);
  maxVoices=Math.max(maxVoices,audio.voices?.size||0);
 }
 // Pause the actual offline render at each control tick. The audio clock
 // remains native, rounded by Chromium to its 128-frame render quantum.
 frame(0);
 let stop=c.suspend(1/fps);
 const rendered=c.startRendering();
 for(let i=1;i<fps*seconds;i++){
  await stop;frame(i);
  if(i+1<fps*seconds)stop=c.suspend((i+1)/fps);
  await c.resume();
 }
 const buffer=await rendered,left=buffer.getChannelData(0),right=buffer.getChannelData(1);
 const pcm=new Int16Array(buffer.length*2);
 let peak=0,encoded='';
 for(let i=0;i<buffer.length;i++){
  peak=Math.max(peak,Math.abs(left[i]),Math.abs(right[i]));
  pcm[i*2]=Math.round(32767*D.clamp(left[i],-1,1));
  pcm[i*2+1]=Math.round(32767*D.clamp(right[i],-1,1));
 }
 if(!Number.isFinite(peak))throw Error('Nonfinite sample');
 const bytes=new Uint8Array(pcm.buffer);
 for(let i=0;i<bytes.length;i+=32768)encoded+=String.fromCharCode(...bytes.subarray(i,i+32768));
 return {version:D.BuildInfo.version,hz,seconds,frames:buffer.length,sounds,steps,maxVoices,peak,pcm:btoa(encoded)};
}"""

WINDOWS = {
    'steps': (0, 2.5), 'rain': (2.5, 5), 'drive': (5.2, 7),
    'left': (7.23, 7.85), 'right': (8.38, 8.95), 'brake': (9.15, 9.8),
    'sidearms': (10.4, 15), 'rifle': (15.2, 16), 'pulse': (16, 20),
    'radio': (20, 23.9), 'pause': (24.3, 24.98), 'mute': (25.3, 25.98), 'resume': (26.2, 26.9)
}


def render(browser, html, folder):
    page = browser.new_page()
    # The app normally boots from requestAnimationFrame. Only the audio,
    # simulation and sound-event dispatcher are required here.
    page.add_init_script('window.requestAnimationFrame=()=>0')
    page.route('**/*', lambda route: route.fulfill(body=html, content_type='text/html; charset=utf-8')
               if route.request.url == 'http://localhost/audio' else route.abort())
    page.goto('http://localhost/audio', timeout=180000)
    print('HTML ready', flush=True)
    data = page.evaluate(SCENE)
    print('Audio rendered', data['version'], data['peak'], flush=True)
    page.close()
    data['chromium'] = browser.version
    data['htmlSha256'] = hashlib.sha256(html).hexdigest()
    raw = base64.b64decode(data.pop('pcm'))
    data['pcmSha256'] = hashlib.sha256(raw).hexdigest()
    pcm = np.frombuffer(raw, dtype='<i2').reshape((-1, 2)).astype(float) / 32767
    assert len(pcm) == data['frames'] == 27 * 48000
    data['rms'] = {}
    for name, (start, end) in WINDOWS.items():
        chunk = pcm[round(start*48000):round(end*48000)]
        data['rms'][name] = np.sqrt((chunk**2).mean(axis=0)).round(7).tolist()
    with wave.open(str(folder / 'audio.wav'), 'wb') as output:
        output.setparams((2, 2, data['hz'], 0, 'NONE', ''))
        output.writeframes(raw)
    return data


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('html', type=Path)
    ap.add_argument('output', type=Path)
    ap.add_argument('--reference', action='store_true', help='measure without applying new acceptance criteria')
    args = ap.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=os.environ.get('DC_QA_BROWSER', '/usr/bin/chromium'),timeout=120000)
        data = render(browser, args.html.read_bytes(), args.output)
        browser.close()
    (args.output / 'audio.json').write_text(json.dumps(data, indent=2) + '\n')
    if not args.reference:
        rms = data['rms']
        assert 0 < data['peak'] < 1 and 0 < data['maxVoices'] <= 48
        assert min(min(v) for k, v in rms.items() if k not in ('pause', 'mute')) > .0001
        assert max(rms['pause']+rms['mute']) == 0
        assert rms['left'][0] > rms['left'][1] and rms['right'][0] < rms['right'][1]
        assert len(data['steps']) >= 12 and not any(3.5 <= s[0] < 4.1 for s in data['steps'])
        assert sum(landing for _, _, landing in data['steps']) == 1


if __name__ == '__main__':
    main()
