# Prismáticos · Dedos, lentes y superficie de las manos

[Trayectoria de las muñecas](prismaticos.md) · [Medidas](prismaticos-adicional.json) · [Muestreo](prismaticos-adicional.cjs) · [Capturas](../../qa/optics-v02049/README.md)

## Contacto con el instrumento

La flexión de cada dedo mantiene despejado el frente de ambos objetivos en las 22 posturas de referencia. Al soltar la vista de observación, la mano izquierda de Nómada de pie pasa de 1.957 puntos dentro del volumen de referencia a 40. La máxima profundidad en esa postura baja de 28,94 a 1,80 mm.

| Mano izquierda, Nómada | Puntos dentro del tubo v0.20.48 → v0.20.49 | Profundidad máxima en mm | Puntos delante del disco |
|---|---:|---:|---:|
| De pie, peso 0,904 | 1.957 → 40 | 28,94 → 1,80 | 0 → 0 |
| De pie, peso 0,5 | 1.957 → 59 | 28,94 → 2,62 | 0 → 0 |
| En cuclillas, peso 0,75 e inclinación −0,75 rad | 1.957 → 89 | 28,94 → 8,05 | 0 → 0 |

Se mantiene el escenario de las [posturas de referencia](prismaticos.json) y se coteja la huella de los 49 huesos antes de medir. En cada lado se deforman 4.426 puntos de piel y uñas mediante cuaterniones duales. Se agrupan las esquinas que comparten posición, huesos y pesos dentro de cada material. Las medidas del cilindro y del disco usan el sistema local del objeto y la [geometría del juego](../../src/equipment-geometry.js).

- **Interior del tubo.** El cilindro cerrado de referencia tiene radio 50 mm y eje paralelo a Z, con centro lateral en X = ±64 mm. En Z va de −25 a +125 mm. Para cada punto interior se mide la distancia más corta hasta las tapas o la pared lateral. Se informa el máximo de esas distancias. Esta aproximación omite el bisel, la montura y el resto del objeto. No mide intersecciones exactas de triángulos.
- **Proyección frontal.** Se cuentan los puntos más adelantados que el plano Z = +130 mm y a menos de 43 mm del eje de su tubo. Es una proyección paralela. La cuenta depende de la densidad de la malla. No expresa un porcentaje de superficie tapada ni prueba un cruce con el vidrio o una obstrucción de la cámara de juego. El valor nulo de `nearestAxisMm` indica ausencia de puntos por delante del plano.
- **Cercanía al ojo.** En la vista agachada hacia abajo, el centro posterior del ocular izquierdo de Nómada pasa de 3,1 mm por debajo y 109,6 mm por detrás del centro estimado del ojo a 21,9 mm por encima y 26,2 mm por delante. La distancia al ojo pasa de 113,8 a 46,0 mm. El vector `ocularOffsetMm` se expresa en los ejes del mundo con giro horizontal cero. Se proyecta sobre la ceja en la vista lateral. Estas referencias puntuales no determinan si el objeto atraviesa la piel.

En v0.20.48 ninguna muestra rebasaba el plano frontal. En v0.20.49 la muestra más cercana al eje entre las que superan ese plano queda a 45,96 mm, con un margen de 2,96 mm respecto al radio del disco en esta serie. La [prueba de piel y uñas](../../tests/optics-wrist-motion.test.cjs) verifica además los dos objetivos en 36 posiciones que combinan seis pesos, tres inclinaciones y dos posturas. Queda por revisar la penetración lateral al apuntar hacia abajo y el aspecto de los dedos en vistas oblicuas.

## Superficie de cada mano

En la revisión anterior, las 84 posturas de Nómada mostraban cruces entre triángulos no vecinos y caras con normales invertidas en ambas manos. El máximo por mano y postura fue de 153 pares y 159 caras, respectivamente. Blender 4.3.2 contó cero de ambos indicadores en las mismas 168 comprobaciones de v0.20.49. El crecimiento máximo de una arista entre los dedos se mantuvo en 1,029 mm.

El barrido combina 14 pesos de apuntado, tres inclinaciones (−0,75, 0 y +0,75 rad) y dos posturas (de pie y en cuclillas). En el JSON, cada clave de la sección `hands` con el formato `cuclillas:inclinación` agrupa las filas por lado en el orden de `aimPercent`. Una normal invertida indica un posible pliegue. Los cruces se calculan por separado en cada mano. Queda fuera de esta comprobación el contacto con la otra mano, la manga o el instrumento.

## Reproducción

Desde la raíz de v0.20.49, con Node 24.22.3, Python 3 y Blender 4.3.2. La prueba del cilindro usa las 22 posturas de cada revisión. La segunda serie reutiliza el [verificador de manos](../023-manos-anatomicas/verificar.py) con un escenario temporal de prismáticos. Se conserva su lectura de la malla y su cálculo de cruces y normales.

```sh
set -eu
destino="$(mktemp -d)"
mkdir "$destino/v48"
git archive 6f08a7992ddab95cea35c5e1b356e3d02c60b732 src version.json tests/helpers tools/qa |
  tar -x -C "$destino/v48"
prueba="$PWD/specs/025-continuidad-equipo/prismaticos-adicional.cjs"
(cd "$destino/v48" && node "$prueba") > "$destino/prev.json"
node "$prueba" > "$destino/current.json"
python3 - "$destino" <<'PY'
from pathlib import Path
import sys
out = Path(sys.argv[1])
qa = Path('specs/023-manos-anatomicas')
source = (qa / 'poses.cjs').read_text()
start = source.index('  sim.equipWeapon(item);')
end = source.index('  const tracker')
setup = """  sim.equipWeapon('binoculars');
  const e = sim.equipment;
  e.aimWeight = percent/100;
  const [crouch,pitch]=item.split(':').map(Number);
  Object.assign(sim.player,{x:4,z:36,yaw:0,y:0,vy:0,vx:0,vz:0,car:null,moveSpeed:0,walk:0,crouch,sprintBlend:0,seatBlend:0,seated:false,health:100});
  e.pitch=pitch;
  e.handling.ready = 1;
"""
source = (source[:start] + setup + source[end:]).replace('scene(item)', "scene('binoculars')")
(out / 'poses.cjs').write_text(source)
tool = (qa / 'verificar.py').read_text().split('def main():')[0]
(out / 'check.py').write_text(tool + """
out = Path(__file__).parent
items = [f'{c}:{p}' for c in [0,1] for p in [-.75,0,.75]]
phases = [0,10,20,25,30,40,50,60,70,75,80,90.4,95,100]
report = dict(blender=bpy.app.version_string, preset='nomada', item='binoculars',
              aimPercent=phases, columns=['intersectionPairs','normalFlips','maxWebGrowthMm'],
              baseline=run(out / 'v48', items, phases), current=run(Path.cwd(), items, phases))
(out / 'hands.json').write_text(json.dumps(report, allow_nan=False))
""")
PY
blender -b -t 1 --python-exit-code 1 -P "$destino/check.py"
python3 - "$destino" <<'PY'
import json, sys
from pathlib import Path
out = Path(sys.argv[1])
report = json.loads(Path('specs/025-continuidad-equipo/prismaticos-adicional.json').read_text())
for key in ('prev','current','hands'):
    assert report[key] == json.loads((out / (key + '.json')).read_text())
PY
```
