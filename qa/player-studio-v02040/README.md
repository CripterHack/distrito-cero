# El jugador y el residente bajo las mismas luces · v0.20.40

En cada lámina, el residente del Mercado ocupa el centro y los jugadores de v0.20.40 aparecen a su lado. Los extremos muestran los mismos perfiles de v0.20.39. Arriba se ven los materiales de los GLB. La fila de arcilla permite examinar el volumen de la cara sin el color de piel, cejas o barba.

![De frente, Nómada antes y después, el residente, Aurora después y antes](frente.webp)

![Los cinco retratos desde la misma cámara girada 45 grados](oblicua.webp)

## Dónde se distinguen los perfiles

En ambos jugadores se distingue mejor dónde termina la mandíbula y empieza el cuello. En la vista oblicua se aprecia la proyección de la nariz. La distancia entre los perfiles aumenta en el mentón y los pómulos, mientras que el punto medido en el párpado coincide ahora en ambos.

Nómada y Aurora conservan rasgos comunes, entre ellos el dibujo de la piel y un lunar junto a la sien. En la fila de arcilla se aprecia que el relieve de los párpados y la boca es más suave en el residente. Buena parte del contraste de esos rasgos procede de sus mapas de material.

Para medir la separación entre los perfiles se toma el vértice original más próximo a cada [sonda facial](../../tests/player-face-fit.test.cjs). Se mide en milímetros la distancia entre las dos posiciones de ese vértice en Nómada y Aurora. Las muestras se eligen en la malla original antes de aplicar la personalización.

| Zona | v0.20.39 | v0.20.40 |
| --- | ---: | ---: |
| Mandíbula | 1,63 | 3,15 |
| Pómulo | 0,96 | 1,76 |
| Mentón | < 0,001 | 2,17 |
| Punta de la nariz | 0,61 | 1,92 |
| Ala de la nariz | 0,44 | 0,96 |
| Párpado | 0,11 | 0,00 |
| Oreja | 0,79 | 0,00 |
| Nacimiento del pelo | 0,01 | 0,00 |

El recuento de la cabeza incluye las copias de vértices en las costuras UV. La región frontal conserva los mismos índices en ambas versiones, definidos sobre Nómada de v0.20.39 con altura entre 1,50 y 1,70 m y profundidad Z mayor que 6 cm. En ambos recuentos la mediana baja a cero porque más de la mitad de los vértices coinciden. La diferencia se concentra en rasgos concretos. Estas distancias comparan la geometría de los dos jugadores. El realismo se valora aparte al revisar las imágenes. El residente tiene otra topología y sirve de referencia visual.

| Región | Versión | A menos de 1 mm | Mediana (mm) | Percentil 95 (mm) | Máximo (mm) |
| --- | --- | ---: | ---: | ---: | ---: |
| Cabeza | v0.20.39 | 7.435 de 8.021 | 0,37 | 1,12 | 1,90 |
| Cabeza | v0.20.40 | 6.691 de 8.021 | 0,00 | 2,38 | 3,15 |
| Frente y cara | v0.20.39 | 4.571 de 4.660 | 0,20 | 0,81 | 1,63 |
| Frente y cara | v0.20.40 | 3.376 de 4.660 | 0,00 | 2,55 | 3,01 |

[Alcance de la revisión](../../specs/016-coherencia-jugador/README.md) · [Prueba en el juego y barrido de controles](../player-range-v02040/README.md)

## Qué se comprueba

Cada captura utiliza el fotograma 1 de la acción de reposo del personaje, con la [misma cámara de 85 mm y las tres luces](../../tools/qa/assemble_cast_studio.py). La altura se ajusta al hueso de la cabeza de cada esqueleto. Para la segunda vista, la cámara gira 45° alrededor del punto de enfoque sin mover las luces. En la segunda fila se sustituye el material por arcilla difusa. Permanecen las normales importadas, y se ven las superficies que suelen quedar ocultas por las máscaras de pelo y cejas. El retrato central se hizo con el residente cercano de ojos abiertos de [v0.20.39](../portable-face-lod-v02039/README.md). Se comprobó contra el GLB de v0.20.40. Solo cambian las etiquetas de versión y generador. El bloque binario que contiene malla, mapas y animaciones es idéntico byte a byte.

En los GLB de Nómada y Aurora se comprueban el aspecto guardado, las 49 articulaciones, las once acciones y los atributos de los ojos. La malla `face` mantiene la correspondencia de índices, coordenadas UV, huesos y pesos. El control coteja en Blender la posición y la normal de las 29.016 esquinas de cada malla facial en reposo. También compara las posiciones que el exportador obtuvo del sombreador WebGL con las que calcula en CPU el código de personalización. La mayor diferencia en los dos perfiles de v0.20.40 fue de 0,0001201 mm. [Mediciones y huellas de los modelos y recortes](mediciones.json).

## Contactos en la mandíbula, la nuca y la boca

El control de Blender busca intersecciones entre triángulos de la cabeza que no comparten una posición de vértice. La malla original, antes de ajustar las proporciones, presenta cuatro pares. Cada GLB de v0.20.39 tiene cinco en reposo y los dos de v0.20.40 quedan sin cruces. La corrección desplaza cinco puntos entre 0,1 y 0,6 mm bajo la mandíbula, en la nuca y en una comisura de la boca. El cambio se aplica en todas las copias de cada punto en las islas de textura.

El ensayo de la superficie en reposo usa los valores −1, −0,5, 0, 0,5 y 1 en cuatro controles. Se combina la forma de la cara con la complexión, el grosor del cuello y su longitud. Para cada combinación se comprueba que cada triángulo conserva área positiva y que su normal geométrica sigue en el mismo hemisferio que la de partida.

En las 625 combinaciones de v0.20.40, los 9.672 triángulos conservan entre el 26,1 % y el 221,4 % de su área original. El coseno mínimo entre las normales de partida y las ajustadas es 0,657. No se detectaron cruces ni inversiones.

Para medir el efecto de los huesos se repiten las [cinco poses de cuello](../../tests/crowd-seam-continuity.test.cjs) con la cabeza de máxima resolución. Se combinan el reposo, los giros y las inclinaciones con Nómada, Aurora, el perfil neutro y las 16 configuraciones extremas de esos cuatro controles. Se evalúa la pose del juego en CPU con cuaterniones duales en el instante de un segundo. Se comprueban además los dos límites de entrada de cada eje por separado, con giro, flexión o inclinación lateral.

| Prueba | Muestras con cruces en v0.20.39 | Muestras con cruces en v0.20.40 |
| --- | ---: | ---: |
| Cinco poses de cuello | 83 de 95 | 0 de 95 |
| Dos límites en cada uno de los tres ejes | 95 de 114 | 0 de 114 |
| Total | 178 de 209 | 0 de 209 |

Los resultados se limitan a la superficie de la cabeza en las muestras indicadas. La ropa, el cabello, el parpadeo y los contactos con objetos requieren controles independientes. [Resultados de la malla y las poses](extremos.json).

## Reproducción

Usar Blender 4.3.2 con NumPy y Pillow para WebP, las fuentes DejaVu Sans y las [dependencias del exportador](../../assets/mercado-20261126/jugador-portatil.md). Se renderiza en Cycles sobre CPU, a 500 × 620 píxeles y 48 muestras por píxel. Las huellas de cada recorte se calculan sobre los valores RGB de ocho bits. La versión de Cycles y el procesador pueden afectar a los píxeles resultantes. Las mediciones geométricas se hacen a escala real antes del recorte.

Desde la raíz de la revisión de v0.20.40, usar directorios de salida nuevos.

```sh
out=artifacts/estudio-jugador
qa=qa/player-studio-v02040
mkdir -p "$out/base"
git archive efb3b62 | tar -x -C "$out/base"
export DC_QA_BROWSER=/usr/bin/chromium
python3 "$out/base/tools/export_player_profiles.py" --output "$out/v39"
python3 "$out/base/tools/export_market_resident.py" --output "$out/mercado"
python3 tools/export_player_profiles.py --output "$out/v40"
python3 tools/export_market_resident.py --output "$out/mercado-v40"
residente="$out/mercado/lod0/residente-mercado-lod0.glb"
blender -b -t 2 --python-exit-code 1 -P "$qa/extremos.py" -- \
  "$out/base" "$out/extremos.json"
blender -b -t 2 --python-exit-code 1 -P "$qa/retratos.py" -- \
  "$out/v39" "$out/antes" --residente "$residente"
blender -b -t 2 --python-exit-code 1 -P "$qa/retratos.py" -- \
  "$out/v40" "$out/despues"
blender -b -t 2 --python-exit-code 1 -P "$qa/comparar.py" -- \
  "$out/v39" "$out/v40" "$out/resultados" --retratos "$out" \
  --residente-previo "$residente" --residente "$out/mercado-v40/lod0/residente-mercado-lod0.glb"
```
