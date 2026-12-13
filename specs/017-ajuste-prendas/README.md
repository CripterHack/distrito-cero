# 017 · Ajuste de las prendas al flexionar la cadera

[DC-005](https://github.com/CripterHack/distrito-cero/issues/5) · [Comparación en WebGL](../../qa/garment-motion-v02041/README.md) · [Perfiles editables](../../assets/mercado-20261126/jugador-portatil.md)

## Problema y criterios

En v0.20.40, al agacharse Aurora, la cinturilla tapa solo los laterales de la chaqueta y asoma un pico delante de la cremallera. En carrera se forma un pliegue muy estrecho en el muslo que avanza. En Nómada la manga interior se hunde en el costado. Los casos de referencia son los dos extremos de **Complexión**, con la misma cámara y la misma pose en las dos versiones.

- Conservar la selección de corte, tintes, cuerpo y partidas. Mantener las suelas, los puños, las uniones entre prendas urbanas, el cuello y los vértices rígidos de la cinturilla.
- Evitar que se atraviesen caras no adyacentes de la costura central en las poses de marcha, carrera, flexión y asiento. Comprobar que no se invierte la costura al recorrer el control en reposo.
- Dejar un borde continuo a ambos lados de la cremallera. Comprobar la cara delantera y la espalda.
- Separar manga y costado en la cazadora de pie y en movimiento. Reducir también los cruces en la postura sentada. Vigilar las manos y la unión de la axila.

## Qué se modifica

El jugador conserva la topología de origen de cada corte. Al preparar sus búferes de máxima resolución, [GarmentFit](../../src/garment-fit.js) reparte el giro entre los muslos y la pelvis a lo largo de un arco centrado en la articulación de la cadera, a 0,94 m. El entallado cede a la pelvis parte del movimiento del muslo en la cara anterior. En el urbano el radio varía con la profundidad de la prenda. La transición entre las piernas se ensancha hacia la bragueta. Los pesos de la espinilla y de la columna se mantienen. El ajuste ocurre una vez al construir la malla, antes de que se apliquen la complexión y la pose.

El bajo del entallado sube hasta 46 mm en reposo y gana holgura sobre la cinturilla. El ajuste se desvanece antes de los bolsillos. La cinta de la cremallera comparte material con el pantalón y los dientes tienen una malla metálica propia. Las tres piezas reciben la misma transformación. La banda de punto sigue el borde nuevo.

En la entrepierna del vaquero urbano aparecía una cuña gris al subir la rodilla. En ese ángulo, el cálculo del reflejo del cielo trataba la tela como una superficie lisa. Los materiales 32 y 56 ahora limitan ese brillo según la rugosidad de los tejidos. El metal conserva el reflejo anterior. El cambio se aplica a la iluminación en el juego. El tinte y los mapas de color originales se mantienen.

En [JacketFit](../../src/jacket-fit.js), el peso de los huesos del brazo distingue la manga del costado. Se desplaza hacia fuera la cara interna de la manga y hacia dentro el lateral del torso. El desplazamiento se desvanece antes de la muñeca y del hombro. Los dos cortes corrigen las normales de las superficies desplazadas. Las UV, los índices de las caras, los originales, las texturas, las 49 articulaciones y los datos de las partidas se conservan.

La ropa urbana procede de la adaptación del [residente de Higgsfield/Tripo](../../assets/higgsfield-20261125/manifest.json). Los ajustes están en las mallas del jugador y en las piezas entalladas que comparte en primer plano con otros peatones. El residente del Mercado mantiene su propio modelo y animaciones. Los GLB del jugador reciben las posiciones y los pesos al exportar desde el juego. La deformación lineal del visor glTF puede diferir del giro por cuaterniones duales de WebGL.

## Pruebas y alcance

La prueba de Blender de v0.20.40 falló al exigir cero cruces al sentarse en el entallado con complexión mínima. Detectó 8 pares. En la prueba de cintura anterior, el borde delantero de la chaqueta quedaba 4,5 mm por detrás del pantalón en X = 110 mm e Y = 1021 mm. En la cazadora urbana, la pose de enlace con complexión central dio 235 pares entre manga y costado.

En los vaqueros se cuentan pares de triángulos que se atraviesan sin compartir vértices. Entran las caras con sus tres esquinas a menos de 12 cm del centro y entre 0,67 y 0,94 m de altura en la malla base. Hay 2.572 triángulos en el entallado y 232 en el urbano. Se mantienen los límites de la [prueba anterior](../016-coherencia-jugador/README.md).

| Muestra con complexión máxima | v0.20.40 | v0.20.41 |
| --- | ---: | ---: |
| Costura entallada, carrera | 0 | 0 |
| Costura entallada, asiento | 6 | 0 |
| Costura urbana, carrera | 10 | 0 |
| Costura urbana, asiento | 26 | 0 |
| Manga y costado urbanos, carrera | 114 | 0 |
| Manga y costado urbanos, asiento | 189 | 103 |

La costura pasa 32 muestras por corte y complexión. A las seis poses de referencia se suman 16 fases de carrera y diez pasos hacia el asiento. En las seis complexiones de la prueba (−100, −65, 0, 30, 70 y 100) el total es de 384 casos sin cruces en esa franja. Con `--sweep` pasan los 201 niveles en las 32 muestras de cada corte, 12.864 casos en total. Para cada vértice de esta zona, la complexión actúa de forma lineal entre los extremos y la transformación de la pose es fija. Antes de evaluar los pasos intermedios se coteja la interpolación con las seis muestras directas. En reposo, Node comprueba también la orientación de los triángulos en los 201 niveles. La prueba de mangas examina los dos extremos y el punto medio con otro criterio, la penetración de una arista en el interior de una cara del panel opuesto.

Quedan contactos fuera de la costura central, especialmente en la costura lateral izquierda del urbano, y entre la manga y el costado en el asiento. El reparto de pesos permite estiramiento en las zancadas amplias. Las pruebas cubren las poses indicadas. La ropa sigue el esqueleto y no simula la colisión física de todas las capas. Las capturas de estudio no miden FPS.

## Reproducción

Desde la raíz del repositorio, con las dependencias de desarrollo, Chromium y Blender instalado, ejecutar

```sh
python3 build.py --check
node --test tests/player-jeans-fit.test.cjs tests/player-garment-fit.test.cjs tests/jacket-fit.test.cjs tests/player-outfit.test.cjs
blender -b -t 1 --python-exit-code 1 -P tests/check_player_jeans.py -- --sweep
python3 tests/player_shape_range.py --out artifacts/ajuste/shape.json
python3 tests/player_cloth_export.test.py
```

[Capturas y movimiento](../../qa/garment-motion-v02041/README.md) describe el cotejo de cámara, posiciones y paletas de huesos. La prueba WebGL lee los cinco búferes del renderer y compara la forma de la cadera en carrera y asiento con la referencia de CPU.

## Reversión

Revertir el cambio completo de la versión, incluidos los módulos, las llamadas de los dos renderers, el material de punto, el orden de empaquetado y la etiqueta. Regenerar con `python3 build.py` y repetir los controles de publicación. Las partidas mantienen su esquema.
