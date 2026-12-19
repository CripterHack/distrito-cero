"""El hombro de Nómada de pie, sentado, al volante y en carrera."""
from math import pi
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'qa/steering-fit-v02043'))
import planos

MATRIX = planos.captura.MATRIX
BUILDS = (1, 0, -1)
STRIDE = [f'paso{i}' for i in range(5)]
# Giro horizontal, altura del objetivo, avance, distancia y elevación del ojo.
CAMERAS = {
    'tres': (.65, 1.395, .03, 1.1, .05),
    'frente': (0, 1.41, .03, 1.2, .06),
    'perfil': (pi/2, 1.42, .05, 1.2, .07),
    'dorso': (2.4, 1.4, -.05, 1.12, .06),
    'lateral': (-.65, 1.4, .0, 1.12, .02),
    'libre': (.64, 1.41, .075, 1.2, .05),
    'giro': (1.18, 1.085, .17, 1.28, .06),
    'paso': (2.0, 1.315, .155, 1.25, .08),
}


def cases(presets):
    for build in BUILDS:
        look = dict(presets['nomada'], outfit=0, build=build)
        for pose in [p for p in CAMERAS if p != 'paso'] + STRIDE:
            view = 'paso' if pose in STRIDE else pose
            yaw, height, focusZ, distance, lift = CAMERAS[view]
            scene = 'game' if view in ('tres', 'dorso', 'lateral', 'paso') else 'studio'
            light = 'side' if view == 'lateral' else 'neutral'
            actor = MATRIX['poses']['idle']['actor']
            if view == 'paso':
                actor = dict(MATRIX['poses']['run']['actor'], walk=1.1 + 2*pi*STRIDE.index(pose)/len(STRIDE))
            elif view == 'libre':
                actor = dict(seated=True, seatBlend=1)
            elif view == 'giro':
                actor = dict(seated=True, seatBlend=1, y=-.29, moveSpeed=0, crouch=0)
            yield f'nomada_{build}_{pose}', dict(
                look=look, time=MATRIX['time'], light=light, daylight=MATRIX['lights'][light],
                pose=pose, steerAngle=.5 if view == 'giro' else None,
                sample=dict(actor=actor, scene=scene), yaw=yaw, height=height,
                focusZ=focusZ, lift=lift, distance=distance)


if __name__ == '__main__':
    planos.cases = cases
    planos.main()
