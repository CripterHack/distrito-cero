# Prismáticos · La muñeca al salir de la vista de observación

[Unidad 025](README.md) · [Manos y lentes](prismaticos-adicional.md) · [Muestras de ambos brazos](prismaticos.json) · [Medición](prismaticos.cjs) · [Galería en WebGL](../../qa/optics-v02049/README.md)

## Qué se corrigió

En v0.20.48, al soltar la vista de observación, la manga tapaba parte de la mano. Con Nómada de pie y peso de apuntado 0,904, el codo izquierdo quedaba 191,8 mm por delante de la muñeca. Los dedos seguían apuntando hacia delante. La distancia se reduce a 56,5 mm al empezar la bajada y a 1,5 mm al llegar a un peso de 0,75.

- Cada palma se apoya en el cuadrante superior exterior de su tubo. Los dedos giran en el plano tangente al levantar y bajar el objeto. Al llegar a la postura de observación horizontal se conserva la dirección hacia delante exigida por [la prueba de manejo](../../tests/handling.test.cjs).
- La flexión de cada dedo acompaña la orientación de la palma. El anular y el meñique se mantienen más abiertos para dejar libre el disco frontal de cada objetivo. El [informe de manos y lentes](prismaticos-adicional.md) compara el contacto con el tubo y los cruces de la superficie de cada mano.
- El instrumento describe un arco por delante del pecho y acompaña el avance del tronco en cuclillas. La referencia del codo sigue la normal descendente al segmento hombro–muñeca en el plano lateral, con una componente hacia fuera.
- El antebrazo sigue el giro de la palma proyectada sobre el plano perpendicular al hueso. Al levantar el brazo, dos ángulos próximos pueden expresarse a cada lado de ±π. Limitar cada uno por separado causaba un salto de orientación con las nuevas posiciones. En los prismáticos se utiliza directamente la rotación equivalente. La continuidad se comprueba sobre los ejes de la matriz resultante.

La modificación se limita al montaje óptico, al giro de los antebrazos y a la flexión de los dedos al usar prismáticos. Reutiliza la evaluación del tronco y los 49 huesos. El coste adicional por pose consiste en operaciones vectoriales y trigonométricas para las dos manos. Se mantienen las mallas, las llamadas de dibujo, la cadencia de observación, los niveles de zoom, el inventario y los guardados.

## Resultados

Se mide el ángulo entre codo–muñeca y muñeca–centro de la mano, en grados. La referencia de la mano es la de [la recarga de pistola](../024-recarga-pistola/evidence.md), reflejada en X para el lado derecho. Es una medida de la dirección del gesto. No estima el giro axial ni equivale a un diagnóstico anatómico.

| Postura preparada | Izquierda v0.20.48 | Izquierda v0.20.49 | Derecha v0.20.48 | Derecha v0.20.49 |
|---|---:|---:|---:|---:|
| De pie, peso 0,904 | 128,6° | 65,3° | 130,0° | 66,4° |
| En cuclillas, peso 0,904 | 148,4° | 64,8° | 149,4° | 65,7° |
| En cuclillas, peso 0,75 y vista a −0,75 rad | 159,6° | 35,9° | 159,7° | 36,8° |
| De pie, peso 1 | 129,6° | 78,2° | 130,8° | 79,4° |

Las posturas se preparan a 1,25 s de escena, con el equipo listo, cámara horizontal salvo indicación y vista de observación desactivada para hacer visible al actor. Los dos perfiles comparten las medidas del esqueleto en esta serie. El peso 0,904 aproxima el primer paso al soltar la vista a 60 Hz. El [ensayo de movimiento](../../tests/optics-wrist-motion.test.cjs) reproduce la transición con el reloj y los controles de equipo activos.

En seis ciclos de 150 pasos a 60 Hz, de pie y en cuclillas a −0,75, 0 y +0,75 radianes, el ángulo máximo de las muñecas pasó de 162,53° a 79,23°. El mayor cambio de dirección entre pasos de los ejes X e Y del antebrazo pasó de 11,18° a 8,06°. El primer ajuste todavía llegó a 92° al mirar hacia arriba. La compensación de inclinación del agarre corrige ese extremo manteniendo los límites de la prueba.

El [ensayo de hombro](../../tests/shoulder-motion.test.cjs) conserva sus ocho comprobaciones. En sus ciclos horizontales a 60 Hz, el mayor paso del codo en cuclillas fue 31,90 mm y el mayor desplazamiento de los 284 puntos de la zona superior de la prenda fue 21,53 mm. El seno mínimo entre la referencia de flexión y el segmento hombro–muñeca fue 0,991 en su cuadrícula.

## Límites

Con peso 1 y vista horizontal, el extremo trasero del ocular izquierdo pasa de 42,6 mm por detrás del centro estimado del ojo a 15,4 mm por delante, de pie. En cuclillas pasa de 125,2 a 12,2 mm por detrás. Se usa el centro de la caja de la esclerótica y el centro de la cara posterior de cada ocular. La separación lateral absoluta sigue siendo de 30,5 a 35,9 mm. Los propios tubos están más separados que los ojos del personaje. Quedan pendientes el ajuste lateral, la revisión del contacto de cada dedo con el instrumento y la valoración artística del gesto elevado. Las muestras no evalúan el rendimiento en una GPU física.

## Reproducción

Ejecutar desde la raíz de v0.20.49 con Node 24.22.3 en ambas carpetas. Las huellas se calculan sobre los 784 valores de las matrices del esqueleto. Para repetir la regresión contra la versión anterior, copiar la prueba nueva a su carpeta de pruebas y ejecutarla allí.

```sh
set -eu
node --test tests/optics-wrist-motion.test.cjs tests/shoulder-motion.test.cjs tests/handling.test.cjs
destino="$(mktemp -d)"
mkdir "$destino/v48"
git archive 6f08a7992ddab95cea35c5e1b356e3d02c60b732 src tests/helpers tools/qa |
  tar -x -C "$destino/v48"
prueba="$PWD/specs/025-continuidad-equipo/prismaticos.cjs"
(cd "$destino/v48" && node "$prueba") > "$destino/prev.json"
node "$prueba" > "$destino/current.json"
python3 - "$destino" <<'PY'
from pathlib import Path
import json, sys
out = Path(sys.argv[1])
saved = json.loads(Path('specs/025-continuidad-equipo/prismaticos.json').read_text())
for name in ['prev', 'current']:
    assert saved[name] == json.loads((out / (name + '.json')).read_text())
PY
```
