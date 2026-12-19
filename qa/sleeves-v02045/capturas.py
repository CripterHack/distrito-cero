"""Tomas de la cazadora urbana de Nómada durante las poses de referencia."""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'qa/garment-motion-v02041'))
import captura

MATRIX = captura.MATRIX
PROFILES = ('extreme', 'neutral', 'light')
# Giro horizontal, altura del objetivo, avance, distancia y elevación del ojo.
CAMERAS = {
    'apuntar': (-.92, 1.325, .2, 1.42, -.09),
    'codo': (1.1, 1.34, .125, 1.26, -.14),
    'cambio': (-.57, 1.29, .1, 1.445, .08),
    'izquierda': (-.61, 1.37, .025, 1.32, -.03),
    'derecha': (.61, 1.37, .025, 1.32, -.03),
}
PHASES = {'fase0': .12, 'fase1': .32, 'cambio': .52, 'fase3': .72, 'fase4': .92}


def cases(presets):
    for profile in PROFILES:
        look = dict(presets['nomada'], outfit=0, **MATRIX['profiles'][profile])
        for view in ['apuntar', 'codo'] + (list(PHASES) if profile == 'extreme' else ['cambio']):
            pose = 'reload' if view in PHASES else 'aim'
            sample = MATRIX['poses'][pose].copy()
            if pose == 'reload':
                sample['reload'] = PHASES[view]
            yield shot(look, view, pose, sample)

    look = dict(presets['nomada'], outfit=0, **MATRIX['profiles']['neutral'])
    look['build'] = 1
    for view, side in [('izquierda', -1), ('derecha', 1)]:
        actor = dict(lookYaw=side*.8, lookPitch=.14, lookRoll=side*.03)
        yield shot(look, view, 'neck', dict(actor=actor, scene='studio'))


def shot(look, view, pose, sample):
    yaw, height, focus_z, distance, lift = CAMERAS['cambio' if view in PHASES else view]
    return f'nomada_{look["build"]}_{view}', dict(
        look=look, time=MATRIX['time'], light='neutral', daylight=MATRIX['lights']['neutral'],
        pose=pose, sample=sample, yaw=yaw, height=height, focusZ=focus_z, lift=lift, distance=distance)


if __name__ == '__main__':
    captura.cases = cases
    frame = captura.FRAME.replace('r.appearancePixels[0]!==c.look.build',
                                  'r.appearancePixels[0]!==Math.fround(c.look.build)')
    assert frame != captura.FRAME
    captura.FRAME = """c=>{
      const frame=(%s)(c);
      if(c.sample.weapon){
        const {selected,phase,palms,magazine}=DC_APP.renderer.equipmentStats;
        if(selected!==c.sample.weapon||phase!==(c.pose==='aim'?'Apuntar':'Recargar'))
          throw Error(JSON.stringify({selected,phase}));
        frame.equipment={selected,phase,palms,magazine};
      }
      return frame;
    }""" % frame
    captura.main()
