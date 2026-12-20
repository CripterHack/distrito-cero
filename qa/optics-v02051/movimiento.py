"""Capturas de dos gestos de prismáticos y el encuentro con los ojos."""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT/'qa/optics-v02050'))
import capturar as base

TICKS = (0, 1, 2, 3, 4, 5, 9, 18)
# Centro de la toma, ángulo horizontal, distancia al centro y desnivel.
LOWER = ((-.021, 1.456, .166), -.88, 1.127, .186)
RAISE = ((-.04, 1.116, .183), -.994, 1.31, .194)
SIDE = ((-.047, 1.621, .119), -1.40, .638, .149)
ABOVE = ((-.012, 1.609, .141), -.41, .575, .481)


def cases(presets):
    def pose(name, view, aim, tick=0, up=False, crouch=0, pitch=0):
        (x, y, z), yaw, distance, lift = view
        sample = dict(actor={'crouch': crouch}, weapon='binoculars', scene='game',
                      aim=aim, pitch=pitch, tick=tick, up=up)
        return dict(look=dict(presets[name], outfit=base.tomas.PROFILES[name]),
                    time=base.tomas.MATRIX['time'], light='neutral', daylight=base.tomas.MATRIX['lights']['neutral'],
                    pose='optics', sample=sample, yaw=yaw, height=y, focusX=x, focusZ=z,
                    lift=lift, distance=distance)

    for name in base.tomas.PROFILES:
        yield name+'_perfil', pose(name, SIDE, 1)
        yield name+'_alto', pose(name, ABOVE, 1)
    for tick in TICKS:
        yield f'bajar{tick}', pose('nomada', LOWER, 1, tick)
    for tick in TICKS:
        yield f'subir{tick}', pose('aurora', RAISE, 0, tick, True, 1, -.75)


def stage():
    script = original_stage()
    assert script.count('s.equipmentStep(1/60,{aim:false});') == 1
    return script.replace('s.equipmentStep(1/60,{aim:false});', 's.equipmentStep(1/60,{aim:spec.up});')


def frame():
    script = original_frame()
    expected = 'c.sample.aim*Math.exp(-.1*c.sample.tick)'
    assert script.count(expected) == script.count('m.aiming ||') == 1
    return script.replace(expected, '(c.sample.up?1-Math.exp(-.1*c.sample.tick):'+expected+')').replace(
        'm.aiming ||', 'm.aiming!==(c.sample.up&&c.sample.tick>0) ||')


original_stage, original_frame = base.stage, base.frame
if __name__ == '__main__':
    base.cases, base.stage, base.frame = cases, stage, frame
    base.main()
