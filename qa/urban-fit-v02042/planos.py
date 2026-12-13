"""Nómada en el estudio WebGL. Se conserva el capturador de v0.20.41."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'qa/garment-motion-v02041'))
import captura

BUILDS = (1, 0, -1)
SEQUENCE = captura.SEQUENCE
# Giro horizontal, altura del objetivo, avance, distancia y elevación del ojo.
CAMERAS = {
    'frente': (0, 1.145, .065, 1.19, .04),
    'axila': (1.86, 1.22, .105, .96, -.35),
    'dorso': captura.CAMERAS['dorso'],
    'lateral': (-1.58, .92, .045, .78, -.04),
    'silla': (-.22, 1.22, .09, .92, -.16),
}


def cases(presets):
    for build in BUILDS:
        look = dict(presets['nomada'], outfit=0, build=build)
        for pose in ['frente', 'axila', 'dorso', 'lateral', *SEQUENCE]:
            view = 'silla' if pose in SEQUENCE else pose
            yaw, height, focusZ, distance, lift = CAMERAS[view]
            blend = SEQUENCE.index(pose) / (len(SEQUENCE) - 1) if view == 'silla' else 1
            actor = dict(seated=blend > 0, seatBlend=blend)
            yield f'nomada_{build}_{pose}', dict(
                look=look, time=captura.MATRIX['time'], light='neutral',
                daylight=captura.MATRIX['lights']['neutral'], pose=pose,
                sample=dict(actor=actor, scene='studio'), yaw=yaw, height=height,
                focusZ=focusZ, lift=lift, distance=distance)


if __name__ == '__main__':
    captura.cases = cases
    # La octava componente se empezó a usar para la flexión en v0.20.42.
    captura.FRAME = """c=>{
      const frame=(%s)(c);
      if (document.querySelector('meta[name="application-version"]').content==='0.20.42') {
        frame.seat=DC_APP.renderer.appearancePixels[7];
        if (frame.seat!==Math.fround(c.sample.actor.seatBlend))
          throw Error('Flexión incorrecta para '+c.pose+': '+frame.seat);
      }
      return frame;
    }""" % captura.FRAME
    captura.main()
