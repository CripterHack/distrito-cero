# La mano izquierda al extraer y devolver el cargador

[Contacto de los dedos](../../specs/026-contacto-manos/cargador.md) · [Mediciones WebGL](mediciones.json) · [Control de la palma en v0.20.49](../return-v02049/README.md)

## Cierre de los dedos

![Puntas de los dedos sobre la pieza al 52 % de la recarga](contacto.webp)

La columna izquierda muestra v0.20.49 y la derecha v0.20.50. La cámara baja mira hacia la cara delantera del cargador. Conviene seguir la uña del meñique y la esquina inferior de la pieza. Al 52 % de la recarga, el punto más próximo de la última falange del meñique pasa de 10,10 a 0,79 mm del cargador. En la nueva postura, las cinco puntas quedan entre 0,60 y 0,79 mm de la pieza.

![Detalle en siete fases de la extracción y la inserción](recarga.webp)

La secuencia muestra siete instantes de la recarga (24, 34, 46, 52, 68, 76 y 82 %). La cámara acompaña el descenso con los encuadres fijados en la primera versión. Al 24 %, la izquierda se acerca a la pieza y la cámara recorta parte de la mano derecha. Al 46 y al 52 % se repite la misma postura en el punto más bajo de la extracción. Al 82 %, la pieza ya se ha asentado y los dedos se abren.

## Cambio a fusil

![Seis instantes desde la solicitud de cambio hasta que se suelta el cargador](retorno.webp)

Se interrumpe la recarga al 52 %. En cada toma, el reloj y el controlador de equipo avanzan 0, 7, 12, 17, 20 o 24 pasos de 1/60 s desde la interrupción. La selección pasa al fusil y todavía se ve la pistola durante el retorno. En el paso 17 faltan 3,47 mm de recorrido y se mantiene el agarre. En los pasos 20 y 24 la pieza ya está en su sitio. A partir de ese momento, la cifra al pie de cada imagen corresponde al pulgar al soltar la pieza. En el paso 24, el pulgar antes penetraba 0,67 mm y ahora queda a 15,97 mm del cargador de la pistola. Esta vista muestra el dorso y oculta parte de las puntas.

## Recuperación del apoyo

![Recuperación de la mano de apoyo al terminar la recarga y al pasar al fusil](apoyo.webp)

En la toma al 97 % de la recarga, el índice izquierdo se flexiona alrededor de la mano derecha. La diferencia entre versiones es pequeña desde este ángulo. Los controles geométricos del [índice izquierdo contra el medio derecho](../../specs/026-contacto-manos/cargador.md) permiten evaluar el espacio que oculta la perspectiva.

Las dos filas inferiores muestran el fusil desde abajo, en los pasos consecutivos 34 y 35 del cambio de arma. En v0.20.49 la palma atraviesa el cargador del fusil. Se aprecia una arista recta donde la caja corta la mano. En v0.20.50 la mano se aparta por el lateral de la pieza. En este primer plano se ven los dedos a la derecha del cargador y parte de la palma queda fuera de cuadro. En el paso 35 la palma pasa de penetrar 28,92 mm a quedar a 57,78 mm de la caja. El punto más cercano de toda la mano queda a 14,04 mm.

El [control del fusil](fusil.cjs) obtiene la caja de la geometría del objeto. Repite la transición en Node.js con los datos del personaje e identifica el mismo paso de animación. Comprueba que ningún componente de las matrices difiera de la captura en 0,000001 o más. Con las matrices de WebGL se calcula la separación de cada punto de la piel y las uñas izquierdas. En la lámina figura el mínimo de la palma (hueso dominante `handL`). El informe también contiene el mínimo de la mano completa en `rifleMagazine.closestMm`.

## Procedimiento y límites

Se usa la [escena de referencia](../../tools/qa/character_stage.js) con Nómada de pie en la calle, atuendo urbano, peso de apuntado 0,2 al inicio e inclinación neutra. El [capturador](capturar.py) prepara la escena sin modificar la partida del navegador. Del fotograma toma las matrices de los 49 huesos, la altura de la raíz y el marco del cargador visible. Se deforman la piel y las uñas mediante cuaterniones duales. La falange distal comprende los puntos cuyo hueso de mayor peso es el último del dedo. Se mide la distancia mínima con signo a la [caja del cargador](../../src/equipment-geometry.js) en su sistema de coordenadas después de aplicar el movimiento de la pieza. La misma altura de calle afecta a mano y cargador, por lo que se omite en ambos. Una cifra negativa indica penetración y una positiva, separación. Las cifras de las láminas se redondean a dos decimales.

El [comparador](comparar.py) coteja las cámaras, el estado de la escena, la pieza y la munición entre versiones. En las trece muestras principales comprueba que todas las distancias en v0.20.50 son positivas y, cuando el cargador está fuera de su asiento, inferiores a 1 mm. Se registran las huellas de las imágenes originales, de las matrices y de los WebP. Los tiempos de las secuencias se alargan para inspección. Las poses discretas y las distancias a los puntos de piel no garantizan ausencia de cruces entre triángulos, entre pasos o en otras posturas. La prueba utiliza WebGL 2 con SwiftShader y no mide el rendimiento de una GPU física.

## Reproducción

Desde la raíz de v0.20.50 con Node.js, Python 3.11 o posterior, Playwright, Chromium, Pillow y DejaVu Sans. El navegador y los controladores pueden alterar los píxeles.

```sh
set -eu
export DC_QA_BROWSER=/usr/bin/chromium
destino="$(mktemp -d)"
qa="$PWD/qa/reload-v02050"
base=c049a58be816dfc4bd6b38ede11de6aae2e10b7d
mkdir "$destino/base"
git archive "$base" index.html src tests tools version.json | tar -xf - -C "$destino/base"
python3 -B "$qa/capturar.py" "$destino/base/index.html" "$destino/antes"
python3 -B "$qa/capturar.py" index.html "$destino/despues"
(cd "$destino/base" && node "$qa/fusil.cjs" "$destino/antes/apoyo/report.json") > "$destino/antes/apoyo/fusil.json"
node "$qa/fusil.cjs" "$destino/despues/apoyo/report.json" > "$destino/despues/apoyo/fusil.json"
python3 -B "$qa/comparar.py" "$destino/antes" "$destino/despues" "$destino/galeria"
```
