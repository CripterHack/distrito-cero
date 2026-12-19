"""Recarga de Nómada. Para Aurora usar --entallado antes de las dos rutas."""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'qa/garment-motion-v02041'))
import captura

MATRIX = captura.MATRIX
# Giro (rad), centro de la toma respecto al jugador (m), distancia y elevación (m).
CAMERAS = {
    'cuello': (-2.69, -.14, 1.455, .005, .48, .23),
    'dorso': (-2.6, -.11, 1.48, .005, .95, .35),
    'apoyo': (-.8, .02, 1.32, .51, .49, -.16),
    'frente': (-.57, .02, 1.34, .5, .65, .05),
}
PHASES = (2, 4.5, 7, 9.5, 12)


def cases(presets, fitted=False):
    original = presets['nomada']
    assert original['build'] == -.25 and original['outfit'] == 0
    profiles = ('aurora',) if fitted else ('nomada', 'extreme', 'light')
    for profile in profiles:
        look = dict(presets['aurora'], outfit=1) if fitted else {**original, **MATRIX['profiles'].get(profile, {})}
        for view, (yaw, x, height, z, distance, lift) in CAMERAS.items():
            if fitted and view == 'cuello':
                continue
            if view == 'dorso' and profile != 'nomada':
                continue
            phases = PHASES if profile == 'nomada' and view in ('cuello', 'apoyo') else (2,)
            for percent in phases:
                spec = dict(MATRIX['poses']['reload'], reload=percent / 100)
                yield f'{profile}_{view}_{percent:g}', dict(
                    look=look, time=MATRIX['time'], light='neutral', daylight=MATRIX['lights']['neutral'],
                    pose='reload', sample=spec, yaw=yaw, height=height, focusX=x, focusZ=z,
                    lift=lift, distance=distance)


if __name__ == '__main__':
    stage = captura.stage()
    marker = 'center=[actor.x,'
    assert stage.count(marker) == 1
    captura.stage = lambda: stage.replace(marker, 'center=[actor.x+c.focusX,')
    fitted = sys.argv[1:2] == ['--entallado']
    if fitted:
        sys.argv.pop(1)
    captura.cases = lambda presets: cases(presets, fitted)
    frame = captura.FRAME.replace('r.appearancePixels[0]!==c.look.build',
                                  'r.appearancePixels[0]!==Math.fround(c.look.build)')
    assert frame != captura.FRAME
    captura.FRAME = """c=>{
      const frame=(%s)(c), r=DC_APP.renderer;
      const {selected,phase,palms,magazine}=r.equipmentStats;
      if(selected!==c.sample.weapon||phase!=='Recargar')throw Error(JSON.stringify({selected,phase}));
      frame.equipment={selected,phase,palms,magazine};
      frame.appearance=Array.from(r.appearancePixels.subarray(0,8));
      return frame;
    }""" % frame
    captura.main()
