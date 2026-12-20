# Prismáticos · Contacto con los puños y el rostro, movimiento de los brazos

[Incidencia #6](https://github.com/CripterHack/distrito-cero/issues/6) · [Resultados por pose y ciclo](brazos.json) · [Muestreo en el juego](brazos.cjs) · [Intersecciones en Blender](brazos.py) · [Contacto de los dedos](prismaticos.json)

## Superficies de la prenda y del cuerpo

En [v0.20.49](https://github.com/CripterHack/distrito-cero/commit/c049a58be816dfc4bd6b38ede11de6aae2e10b7d), los prismáticos podían atravesar el puño de la manga al llevarlos y el rostro al mirar por ellos. Con Nómada de pie, inclinación neutra y apuntado completo, se cruzaban 62 pares de triángulos de prismáticos y puños y 141 de prismáticos y rostro. En cuclillas el segundo recuento subía a 367. En v0.20.50 los tres recuentos bajan a cero.

La tabla cuenta **muestras con algún cruce** en cada grupo. Una misma muestra puede figurar en varias filas. Hay 36 por perfil, 72 por versión.

| Superficies | Nómada anterior | Nómada actual | Aurora anterior | Aurora actual |
|---|---:|---:|---:|---:|
| Prismáticos y puños completos | 24 | 0 | 28 | 0 |
| Prismáticos y rostro | 9 | 0 | 9 | 0 |
| Prismáticos y resto de las mangas o torso | 0 | 0 | 0 | 0 |
| Manos y exterior de los puños, resto de las mangas, rostro o torso | 0 | 0 | 0 | 0 |
| Mano izquierda y derecha | 0 | 0 | 0 | 0 |
| Mangas y rostro o torso | 0 | 0 | 0 | 0 |
| Manga izquierda y derecha | 0 | 0 | 0 | 0 |
| Tela del antebrazo y del brazo por encima del codo | 0 | 0 | 0 | 0 |

Las muestras combinan Nómada con cazadora urbana y complexión −0,25 o Aurora con corte entallado y complexión −0,10, de pie o en cuclillas, inclinación de −0,75, 0 o +0,75 radianes y peso de apuntado de 1, 0,904, 0,75, 0,50, 0,25 o 0. Se fija el tiempo en 1,25 s con el jugador quieto y se reinicia el seguimiento de movimiento en cada toma. En el JSON, cada fila de `samples[].pairs` corresponde al mismo índice de `poses` (cuclillas, inclinación, peso). Cada columna cuenta pares de triángulos según `columns`. Los grupos con varias comparaciones se desglosan allí en 13 columnas.

El medidor coloca los 588 triángulos de los prismáticos en el espacio del personaje con el montaje de cada pieza. Deforma la malla más detallada con los cuaterniones duales del juego. Incluye los ajustes de la cazadora urbana y reproduce en CPU el relieve y la holgura de la manga entallada. La piel y las uñas suman 8.596 triángulos por mano. Los 9.672 del rostro excluyen pelo y piezas oculares. Blender compara las superficies con `BVHTree.overlap` sin margen añadido.

- Para separar manga y torso se suman los pesos de brazo, antebrazo y mano en cada vértice. Se exige más de 0,75 en los tres vértices para la manga o menos de 0,25 y altura superior a 0,85 m para el torso. Así se deja fuera la costura compartida de la sisa.
- La zona del puño incluye las caras de la manga con algún vértice por debajo de 0,96 m en reposo. Frente al equipo se incluye el interior. Frente a la mano se sigue el criterio de [superficie exterior del puño](../023-manos-anatomicas/punos.md). En el corte urbano se excluyen las caras con algún vértice asignado por completo a la mano. En el entallado se conservan las caras de la manga desde 0,884 m y las paredes del ribete con un intervalo vertical superior a 1 mm.
- Para detectar pliegues que atraviesen la otra mitad del brazo se comparan caras con algún vértice por debajo de 1,18 m con las de altura mínima de 1,27 m. La franja de la articulación queda fuera.

El ensayo localiza cruces de superficies en esas tomas. Quedan fuera la profundidad de penetración, el encierro completo de una superficie dentro de otra, los contactos entre capas de un mismo puño, otras personalizaciones y los instantes intermedios.

## Movimiento al subir y bajar los prismáticos

Se evalúan seis ciclos de 150 pasos a 60 Hz en las mismas dos posturas y tres inclinaciones, con la apariencia inicial de la simulación. El paso 0 sirve de referencia. Se mantiene el apuntado del 1 al 75 y se suelta del 76 al 150. Cada ciclo empieza a 1,25 s en (4, 0, 36), con orientación horizontal fija y el equipo listo. Se usa el montaje de cada paso sin interpolación de cámara. La [prueba de regresión](../../tests/optics-wrist-motion.test.cjs) deja correr el reloj entre ciclos, por lo que sus máximos pueden variar ligeramente. Son 900 pasos y 1.800 observaciones de brazo por versión, independientes de las 72 muestras de triángulos.

Cada celda muestra el máximo de v0.20.50, el paso y el lado (I izquierda, D derecha). Los desplazamientos son relativos a la raíz del personaje. El giro de mano sigue la dirección desde la muñeca hacia el centro de la mano y excluye la torsión alrededor de ese eje.

| Postura e inclinación | Desplazamiento del codo (mm/paso) | Desplazamiento de muñeca (mm/paso) | Ángulo de muñeca (°) | Giro de mano (°/paso) |
|---|---:|---:|---:|---:|
| De pie −0,75 | 39,18 · 79 D | 36,94 · 1 I | 65,19 · 60 D | 3,82 · 76 I |
| De pie 0 | 42,35 · 76 D | 39,10 · 76 I | 77,78 · 59 D | 16,28 · 76 I |
| De pie +0,75 | 38,30 · 79 D | 34,93 · 76 I | 74,67 · 60 D | 12,55 · 76 I |
| Cuclillas −0,75 | 44,83 · 3 D | 38,39 · 1 I | 60,87 · 10 D | 3,82 · 76 I |
| Cuclillas 0 | 43,10 · 3 D | 37,01 · 76 I | 72,54 · 54 D | 16,28 · 76 I |
| Cuclillas +0,75 | 41,24 · 3 D | 34,58 · 1 I | 69,81 · 54 D | 12,55 · 76 I |

El ángulo de muñeca se mide entre el antebrazo y la dirección de la mano usada en la [unidad 025](../025-continuidad-equipo/prismaticos.md). La flexión del codo usa las direcciones del brazo y del antebrazo, con cero en extensión. La elevación mide el brazo desde la vertical hacia abajo. El cambio de dirección del brazo por paso mide el movimiento en el hombro.

| Máximo de los seis ciclos | v0.20.49 | v0.20.50 | Postura, inclinación, paso y lado actuales |
|---|---:|---:|---|
| Elevación del brazo | 97,75° | 122,66° | De pie, 0, 75 D |
| Cambio en el hombro por paso | 6,95° | 8,44° | Cuclillas, −0,75, 3 D |
| Flexión del codo | 124,77° | 126,86° | Cuclillas, 0, 8 D |
| Desplazamiento del codo por paso | 36,54 mm | 44,83 mm | Cuclillas, −0,75, 3 D |
| Ángulo de muñeca | 79,10° | 77,78° | De pie, 0, 59 D |
| Desplazamiento de muñeca por paso | 37,14 mm | 39,10 mm | De pie, 0, 76 I |
| Giro de mano por paso | 7,40° | 16,28° | De pie, 0, 76 I |

El codo derecho en cuclillas a −0,75 rad avanza 39,9, 43,8, 44,8, 44,0 y 41,9 mm en los primeros cinco pasos. Al soltar empieza con 25,3 mm y llega a 37,3 mm en el sexto paso. De pie y en horizontal el máximo se concentra en el primer paso al soltar (42,35 mm).

**Queda por revisar la rapidez del gesto**, en particular el inicio en cuclillas y la primera imagen al soltar en inclinación neutra. Disminuye el máximo de flexión de la muñeca, pero aumenta la elevación de los brazos y el giro de la mano se concentra al soltar. En el JSON, `initialElbowStepsMm` y `releaseElbowStepsMm` conservan ambos lados, en orden izquierdo y derecho, para los pasos 1–5 y 76–81 de cada ciclo. Los ángulos son medidas geométricas y por sí solos no garantizan una postura anatómicamente cómoda.

## Reproducción

Desde la raíz de v0.20.50, con Node 24.22.3, Blender 4.3.2 y Python 3 en Linux. Se aplican los mismos dos medidores a ambas revisiones. La comparación incluye las huellas de la fuente de montaje y de las matrices de cada serie.

```sh
set -eu
root=$PWD
d="$root/specs/026-contacto-manos"
tmp=$(mktemp -d)
mkdir "$tmp/base"
git archive c049a58be816dfc4bd6b38ede11de6aae2e10b7d src tests/helpers tools/qa version.json | tar -xf - -C "$tmp/base"
for name in antes despues; do
  ref="$root"
  if [ "$name" = antes ]; then ref="$tmp/base"; fi
  blender -b -t 1 --python-exit-code 1 -P "$d/brazos.py" -- "$ref" "$tmp/$name.json"
  (cd "$ref" && node "$d/brazos.cjs" --motion > "$tmp/motion-$name.json")
done
python3 - "$tmp" <<'PY'
import json
from pathlib import Path
import sys
tmp = Path(sys.argv[1])
expected = json.loads(Path('specs/026-contacto-manos/brazos.json').read_text())
for name in ('antes', 'despues'):
    geometry = json.loads((tmp / (name + '.json')).read_text())
    motion = json.loads((tmp / ('motion-' + name + '.json')).read_text())
    assert expected[name] == dict(geometry=geometry, motion=motion), name
PY
```
