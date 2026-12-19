"""Manos y puños. Dos personajes, tres acciones y trece vistas de cada perfil."""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'qa/garment-motion-v02041'))
import captura

MATRIX = captura.MATRIX
PROFILES = {'nomada': 0, 'aurora': 1}
# Pose, centro de cámara respecto al actor (X, Y, Z), giro, distancia y elevación del ojo.
VIEWS = {
    'conjunto': ('idle', (0, 1.192, .015), -.10, 1.966, .012),
    'reposoL': ('idle', (-.275, .824, .042), -1.44, .362, .045),
    'reposoR': ('idle', (.275, .824, .042), 1.28, .362, .045),
    'apuntarL': ('aim', (.109, 1.428, .553), -.55, .190, -.293),
    'apuntarR': ('aim', (.151, 1.383, .306), 1.69, .325, -.035),
    'apoyoL': (2, (.062, 1.281, .548), -.82, .377, -.122),
    'agarreR': (52, (.088, 1.25, .286), 1.58, .317, -.041),
    'palmaL': (52, (-.054, .963, .324), -.21, .285, -.182),
}
# El centro sigue la mano izquierda. La orientación y la distancia se mantienen.
TRACK = {32: (-.04, 1.11, .391), 42: (-.066, .981, .334), 52: (-.073, .961, .32),
         67: (-.062, .994, .34), 72: (-.047, 1.073, .366)}
for percent, center in TRACK.items():
    VIEWS[f'cargaL{percent}'] = (percent, center, -1.46, .318, .101)


def cases(presets):
    for profile, outfit in PROFILES.items():
        look = dict(presets[profile], outfit=outfit)
        for view, (pose, (x, y, z), yaw, distance, lift) in VIEWS.items():
            if isinstance(pose, int):
                sample = dict(MATRIX['poses']['reload'], reload=pose/100)
                pose = 'reload'
            else:
                sample = MATRIX['poses'][pose]
            light = 'side' if view in ('apuntarR', 'agarreR') else 'neutral'
            yield f'{profile}_{view}', dict(
                look=look, time=MATRIX['time'], light=light, daylight=MATRIX['lights'][light],
                pose=pose, sample=sample, yaw=yaw, height=y, focusX=x, focusZ=z,
                lift=lift, distance=distance)


def main():
    # Reutilizar la escena, la comprobación de carga y la lectura del lienzo de SPEC-002.
    captura.__doc__ = __doc__
    stage = captura.stage()
    marker = 'center=[actor.x,'
    assert stage.count(marker) == 1
    captura.stage = lambda: stage.replace(marker, 'center=[actor.x+c.focusX,')
    captura.cases = cases
    frame = captura.FRAME.replace('r.appearancePixels[0]!==c.look.build',
                                  'r.appearancePixels[0]!==Math.fround(c.look.build)')
    assert frame != captura.FRAME and frame.count('camera:m.camera,') == 1
    captura.FRAME = frame.replace('camera:m.camera,', """
        camera:m.camera, equipment:m.equipment, selected:m.selected,
        pigment:DC.HandDetail && {sha256:DC.HandDetail.sha256, loaded:r.gl.isTexture(r.handDetailTexture)},
        boneNames:DC.SkinRig.bones.map(b=>b[0]), matrices:Array.from(r.heroPalette),
        skin:r.dynamic.hero_skin.slice(), appearance:Array.from(r.appearancePixels.subarray(0,8)),
        lod:m.characterLOD, drawBatches:m.drawBatches, triangles:m.triangles, glError:m.glError,
    """)
    captura.main()


if __name__ == '__main__':
    main()
