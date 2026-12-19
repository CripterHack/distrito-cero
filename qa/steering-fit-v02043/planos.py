"""Giro del volante y pliegues del vestuario en el estudio WebGL del juego."""
import sys
from math import pi
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'qa/garment-motion-v02041'))
import captura

BUILDS = (1, 0, -1)
# El control del jugador apunta a ±0,42. En ±0,5 se satura el giro de las manos.
ANGLES = (-.5, -.42, -.21, 0, .21, .42, .5)
SEQUENCE = [f'giro{i}' for i in range(len(ANGLES))]
STRIDE = [f'paso{i}' for i in range(8)]
STEERING = dict(zip(SEQUENCE, ANGLES), izquierda=-.5, derecha=.5)
# Giro horizontal, altura del objetivo, avance, distancia y elevación del ojo.
CAMERAS = {
    'run': (2.43, .545, .212, 1.025, -.005),
    'crouch': (2.43, .48, .185, .93, -.09),
    'paso': (pi, .545, .192, 1.08, -.01),
    'giro': (.0, .973, .19, 1.35, -.24),
    'izquierda': (-1.15, 1.098, .185, 1.005, -.25),
    'derecha': (1.15, 1.098, .185, 1.005, -.25),
    'libre': (0, 1.145, .065, 1.19, .04),
    'axila': (1.86, 1.22, .105, .96, -.35),
    'cadera': (1.5, .92, .045, .65, -.035),
}


def cases(presets):
    for build in (*BUILDS, .3, .2):
        look = dict(presets['nomada'], outfit=0, build=build)
        for pose in ([*STEERING, 'libre', 'axila', 'cadera'] if build in BUILDS else ['cadera']):
            view = 'giro' if pose in SEQUENCE else pose
            yaw, height, focusZ, distance, lift = CAMERAS[view]
            actor = dict(seated=True, seatBlend=1)
            if pose in STEERING:
                actor.update(y=-.29, moveSpeed=0, crouch=0)
            yield f'nomada_{build}_{pose}', dict(
                look=look, time=captura.MATRIX['time'], light='neutral',
                daylight=captura.MATRIX['lights']['neutral'], pose=pose, steerAngle=STEERING.get(pose),
                sample=dict(actor=actor, scene='studio'), yaw=yaw, height=height,
                focusZ=focusZ, lift=lift, distance=distance)

    for build in (1, -1):
        look = dict(presets['aurora'], outfit=1, pants=3, build=build)
        for pose in ['run', 'crouch', *STRIDE]:
            view = 'paso' if pose in STRIDE else pose
            yaw, height, focusZ, distance, lift = CAMERAS[view]
            actor = captura.MATRIX['poses']['crouch' if pose == 'crouch' else 'run']['actor']
            if view == 'paso':
                actor = dict(actor, walk=(1 + 2 * STRIDE.index(pose)) * pi / 8)
            yield f'aurora_{build}_{pose}', dict(
                look=look, time=captura.MATRIX['time'], light='neutral',
                daylight=captura.MATRIX['lights']['neutral'], pose=pose, steerAngle=None,
                sample=dict(actor=actor, scene='studio'), yaw=yaw, height=height,
                focusZ=focusZ, lift=lift, distance=distance)


def main():
    captura.cases = cases
    # El estudio centra al jugador en el origen. Se sitúan los puntos del
    # habitáculo en ese marco, dejando libre la vista de las mangas.
    # El control de +30 se almacena en una textura RGBA32F.
    frame = captura.FRAME.replace('r.appearancePixels[0]!==c.look.build',
                                  'r.appearancePixels[0]!==Math.fround(c.look.build)')
    assert frame != captura.FRAME
    captura.FRAME = """c=>{
      const actor=c.sample.actor;
      if(c.steerAngle!==null){
        const car={x:.38,z:.20,yaw:0,steerAngle:c.steerAngle};
        const driver=DC.carPoint(car,-.38,-.20);
        if(driver.x!==0||driver.z!==0)throw Error('Asiento fuera de origen');
        actor.handTargets=DC.VehicleCabin.hands(car);
      }
      const frame=(%s)(c);
      if(actor.handTargets){
        const q={matrices:new Float32Array(frame.bones),rootY:frame.rootY,scale:1};
        frame.hands=actor.handTargets;
        frame.errorMm={};
        for(const k of ['L','R']){
          const p=DC.SkinRig.handPoint(q,actor,k),t=frame.hands[k];
          frame.errorMm[k]=1000*Math.hypot(p.x-t.x,p.y-t.y,p.z-t.z);
          if(!(frame.errorMm[k]<.005))throw Error(JSON.stringify([k,p,t]));
        }
      }
      return frame;
    }""" % frame
    captura.main()


if __name__ == '__main__':
    main()
