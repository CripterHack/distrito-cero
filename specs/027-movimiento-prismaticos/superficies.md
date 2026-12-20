# Prismáticos, manos y mangas durante la subida y la bajada

[Resultados por postura y ciclo](superficies.json) · [Medidor](superficies.py) · [Criterios de la unidad](README.md)

## Qué se revisó

Se comprueba que el cambio de trayectoria de las manos y el acercamiento de los oculares a las pupilas mantengan los prismáticos fuera de la cara, las manos y los puños de las mangas. Se comparan [v0.20.50](https://github.com/CripterHack/distrito-cero/commit/81dbc2343d072bb715d81a94c8851a30e48fff27) y v0.20.51 con el mismo medidor. Cada revisión incluye **212 posturas**, 106 para Nómada con cazadora urbana y complexión −0,25 y 106 para Aurora con chaqueta entallada y complexión −0,10.

Cada perfil combina la posición de pie y en cuclillas con tres inclinaciones (−0,75, 0 y +0,75 rad). Para las seis combinaciones se revisan dos grupos de muestras.

- Se repiten las seis [poses de referencia](../026-contacto-manos/brazos.md) con pesos de apuntado 1, 0,904, 0,75, 0,50, 0,25 y 0. El reloj queda en 1,25 s.
- Se añaden los pasos 1 a 5 al levantar los prismáticos y 76 a 81 al soltarlos. Cada muestra parte del equipo listo, peso cero e inclinación ya establecida. Se avanza el reloj desde 1,25 s con `equipmentStep` a 60 Hz, manteniendo el apuntado hasta el paso 75 inclusive. El seguimiento corporal se reinicia al leer la postura. El personaje permanece quieto.

En otras cuatro poses por perfil se comprueba la proximidad del ocular a la ceja al levantar la mirada en cuclillas. Combinan pesos de apuntado de 0,80 y 0,85 con inclinaciones de +0,50 y +0,75 rad a 1,25 s.

El [exportador](../026-contacto-manos/brazos.cjs) aplica los cuaterniones duales y los ajustes de la ropa en el nivel de máximo detalle. Coloca las piezas del objeto en las coordenadas del personaje. Se conservan las [regiones del ensayo anterior](../026-contacto-manos/brazos.py), incluidas las 8.596 caras de piel y uñas por mano y las 9.672 caras del rostro. Se añade una comprobación directa entre los triángulos de cada mano y los de los prismáticos. Los oculares nuevos llevan el recuento del instrumento de 588 a 1.100 triángulos.

## Cruces de superficies

En ambas versiones se registraron **cero posturas con cruces** entre las superficies medidas. El resultado se mantiene en las 72 poses anteriores, las 132 de movimiento y las ocho de control cerca de la ceja.

- Se comparó el objeto, incluidas las superficies de los oculares, con la mano izquierda, la derecha, los puños, el resto de las mangas, el rostro y el torso.
- Se compararon las manos entre sí y con el exterior del puño, las mangas, el rostro y el torso.
- Se compararon las mangas entre sí y con el rostro y el torso. También se comprobó si la tela del antebrazo cruzaba la del brazo por encima del codo.

El informe conserva las 15 comparaciones en `geometry.columns`. Cada fila de `geometry.samples[].pairs` corresponde al mismo índice de `geometry.poses` y cuenta parejas de triángulos que se cruzan en Blender mediante `BVHTree.overlap`. Las filas de tres elementos son las poses fijas (cuclillas, inclinación, peso). En las demás el peso inicial es cero y la cuarta columna indica el paso reproducido.

La prueba detecta intersecciones en las superficies seleccionadas. El recuento no mide distancia ni presión. Un objeto totalmente encerrado en otro puede quedar sin detectar. Se omiten el pelo y las piezas independientes del ojo del personaje, además de las zonas de unión de las prendas. El puño se incluye completo frente al objeto y por su cara exterior frente a la mano. La medición por triángulos se limita a los instantes y los dos perfiles indicados.

## Movimiento de los brazos

Por separado se repitieron los seis ciclos de 150 pasos con la apariencia inicial del simulador. Se miden ambos brazos en cada paso, 1.800 observaciones por versión. El paso 0 sólo sirve de referencia. Los desplazamientos se toman respecto a la raíz del personaje y se expresa el giro de la mano según el cambio de dirección desde la muñeca al centro de la mano. El giro tridimensional, que incluye la torsión sobre ese eje, se evalúa aparte en la [regresión del movimiento](../../tests/optics-travel.test.cjs).

| Máximo en seis ciclos | v0.20.50 | v0.20.51 | Cuclillas, inclinación, paso y lado en v0.20.51 |
|---|---:|---:|---|
| Giro de la mano por paso | 16,28° | 6,13° | sí · 0 · 77 · I |
| Ángulo de la muñeca | 77,78° | 76,28° | no · −0,75 · 75 · D |
| Desplazamiento del codo por paso | 44,83 mm | 43,72 mm | no · 0,75 · 79 · D |
| Desplazamiento de la muñeca por paso | 39,10 mm | 45,98 mm | no · 0,75 · 76 · D |
| Giro del brazo en el hombro por paso | 8,44° | 8,36° | no · 0,75 · 79 · D |
| Elevación del brazo | 122,66° | 139,67° | no · 0,75 · 75 · D |
| Flexión del codo | 126,86° | 133,21° | no · −0,75 · 75 · D |

En cuclillas a −0,75 rad, los primeros cinco desplazamientos del codo derecho en milímetros fueron 39,9 · 43,8 · 44,8 · 44,0 · 41,9 en la referencia y 40,9 · 38,6 · 34,1 · 29,2 · 24,6 en la entrega actual. El pico de desplazamiento se adelanta del tercer paso al primero en esa postura.

Al mirar hacia arriba de pie, el brazo queda más alto y la muñeca derecha recorre 45,98 mm en el primer paso al soltar. Conviene revisar este instante al retocar el gesto. La elevación del brazo se mide respecto a la vertical descendente. La flexión del codo se mide respecto a la extensión y el ángulo de muñeca entre el antebrazo y el eje de la mano. Estos indicadores geométricos por sí solos no acreditan una postura cómoda o una velocidad natural.

## Reproducción

Desde la raíz de la revisión v0.20.51, con Node 24.22.3, Blender 4.3.2 y Python 3 en Linux. El medidor y el exportador son los mismos para las dos versiones. Los módulos del juego y los datos de geometría se cargan desde cada revisión. El medidor identifica la fuente del equipo por su SHA-256 para comprobar el número de caras. La ejecución de la unidad 026 sin parámetros adicionales conserva sus 72 poses originales.

```sh
set -eu
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
tmp=$(mktemp -d)
mkdir "$tmp/base"
git archive 81dbc2343d072bb715d81a94c8851a30e48fff27 src tests/helpers tools/qa version.json | tar -xf - -C "$tmp/base"
d=specs/027-movimiento-prismaticos
blender -b -t 1 --python-exit-code 1 -P "$d/superficies.py" -- "$tmp/base" "$tmp/base.json"
blender -b -t 1 --python-exit-code 1 -P "$d/superficies.py" -- "$PWD" "$tmp/resultado.json" "$tmp/base.json"
python3 - "$tmp/resultado.json" "$d/superficies.json" <<'PY'
import json, sys
from pathlib import Path
actual, expected = (json.loads(Path(p).read_text()) for p in sys.argv[1:])
assert actual == expected
PY
```
