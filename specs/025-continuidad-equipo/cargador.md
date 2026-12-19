# La mano izquierda al interrumpir la recarga

[Unidad 025](README.md) · [Prueba de regresión](../../tests/pistol-magazine-return.test.cjs) · [Medición](cargador.cjs) · [Comparación numérica](cargador.json)

## Qué se veía

En v0.20.48, al cambiar de pistola a fusil con la recarga al 52 %, el cargador volvía a su alojamiento mientras la mano ya se separaba. En la primera imagen tras elegir el fusil, la mano y la pieza conservaban la pose. El problema aparecía en los fotogramas siguientes. En el paso 17, con el personaje de pie, apuntado 0,2 e inclinación nula, el cargador aún estaba desplazado 57,25 mm y la referencia de la palma quedaba a 93,53 mm de su punto de agarre.

El [montaje de equipo](../../src/weapon-handling.js) ahora conserva el agarre y el cierre de los dedos mientras la palma guía la pieza. La inserción ocupa el primer 36 % de los 0,90 s del cambio visual. La mano se abre gradualmente y busca el nuevo apoyo. El arco de cambio respeta el alcance de los dos brazos durante la inserción. Mientras tanto, la simulación ya canceló la recarga. No transfiere munición ni impone un nuevo tiempo de espera.

## Ensayo

Se comparan la pistola al cambiar a fusil, subfusil, escopeta o revólver y el posible regreso a la pistola. Se cruzan tres fases de partida (35, 52 y 72 %) y cuatro instantes de regreso (sin regreso o tras 9, 17 y 24 pasos de 1/60 s) con cuatro posturas.

| Postura | Peso de apuntado | Inclinación en radianes |
|---|---:|---:|
| De pie | 0,2 | 0 |
| En cuclillas | 0 | 0 |
| De pie | 1 | +0,75 |
| En cuclillas | 1 | −0,75 |

El reloj parte de 1,25 s. Tras seleccionar se dejan avanzar 56 pasos de simulación sin entradas. Si se vuelve a la pistola se añaden al principio los pasos previos al regreso. Se coteja el inventario en cada paso. Al cambiar de arma se compara también la pose de ambas palmas y el centro del cargador antes y después de la selección, sin avanzar el reloj.

| Medida | v0.20.48 | v0.20.49 |
|---|---:|---:|
| Recorridos | 192 | 192 |
| Pasos de simulación | 13.152 | 13.152 |
| Pasos con la pieza extraída | 7.296 | 4.720 |
| De ellos, pasos con separación de 12 mm o más | 6.368 | 0 |
| Mayor separación con la pieza extraída (mm) | 158,5803 | 0,0001 |
| Mayor paso de una palma (mm) | 17,5286 | 22,7263 |
| Mayor paso de la pieza (mm) | 19,6397 | 23,1888 |
| Mayor salto al seleccionar sin avanzar el reloj (mm) | 0 | 0 |
| Separación al salir hacia el fusil en el paso 17 del caso de referencia (mm) | 93,5259 | 0 |

El umbral de contacto es de 12 mm entre la palma y su ancla. Solo se cuentan como piezas extraídas las de la pistola visible con desplazamiento superior a 0,01 mm. La versión nueva termina de insertar antes, de ahí la diferencia en el número de muestras con pieza extraída. Para medir el paso de la pieza se usa su pivote y se excluye el instante en que se sustituye el modelo por otro. La [prueba automatizada](../../tests/pistol-magazine-return.test.cjs) comprueba además la postura de los 49 huesos al seleccionar y el cierre de los dedos mientras vuelve el cargador.

## Reproducción

Ejecutar desde la raíz de v0.20.49 con Node 24.22.3. Conservar la misma versión de Node para las dos revisiones.

```sh
set -eu
node --test tests/pistol-magazine-return.test.cjs tests/pistol-reload-clearance.test.cjs tests/sidearm-reload-handoff.test.cjs
salida="$(mktemp -d)"
mkdir "$salida/v48"
git archive 6f08a7992ddab95cea35c5e1b356e3d02c60b732 src tests/helpers tools/qa | tar -x -C "$salida/v48"
ensayo="$PWD/specs/025-continuidad-equipo/cargador.cjs"
(cd "$salida/v48" && node "$ensayo") > "$salida/antes.json"
node "$ensayo" > "$salida/despues.json"
python3 - "$salida" <<'PY'
import json, sys
from pathlib import Path
medidas = json.loads(Path('specs/025-continuidad-equipo/cargador.json').read_text())
for nombre in ('antes','despues'):
    assert medidas[nombre] == json.loads((Path(sys.argv[1]) / (nombre + '.json')).read_text())
PY
```

## Límites

Las distancias son de referencias del esqueleto y del objeto. Para evaluar la intersección de cada dedo con la pieza hacen falta comprobaciones de superficies. La prueba no cubre otras familias de partida, el disparo durante la transición, el rendimiento en hardware físico ni todos los instantes intermedios.
