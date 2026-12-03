# Cabello de Nómada, Aurora y el residente en Blender

Estos retratos comparan la coronilla de los tres modelos importados desde glTF. El primer fotograma de la órbita muestra el nacimiento del pelo, la sien y la dirección del remolino. En cada columna se conserva el peinado guardado, la pose de reposo, la exposición y la distancia de las tres luces blancas al pivote de la cabeza. [Comparar v0.20.34 y v0.20.35 a resolución nativa](coronillas.webp).

## Lo que se ve

En Nómada, los surcos que separaban las cintas anchas dejan paso a mechas continuas desde la coronilla. En Aurora desaparece la gran banda lisa junto a la frente y las fibras siguen el barrido lateral. En ambos quedan intervalos bastante regulares cerca del nacimiento y algunos reflejos puntuales. La vista de perfil muestra pelo corto en la transición sobre la oreja. [La sien de Nómada en ambas versiones](sien.webp).

| Modelo | Contraste de 1 a 4 px, v0.20.34 → v0.20.35 | Contraste de 4 a 12 px, v0.20.34 → v0.20.35 |
| --- | --- | --- |
| Nómada | 0,218 → 0,139 | 0,164 → 0,094 |
| Residente | 0,059 → 0,059 | 0,069 → 0,069 |
| Aurora | 0,104 → 0,118 | 0,102 → 0,082 |

Las agrupaciones más anchas pierden contraste en ambos jugadores, y en Aurora gana contraste el detalle de menor tamaño. Los 310.000 píxeles del retrato del residente son idénticos entre las dos versiones. Las seis celdas de la comparación conservan todos los valores RGB de sus PNG de origen.

## Registro de cámara y materiales

La cámara de 85 mm y sensor vertical de 32 mm está a 81 cm del punto de encuadre, elevada 35° y girada 33° frente al rostro. La escena de Blender abre en el fotograma 1. Las tres escenas de coronilla completan una vuelta de cinco segundos entre los fotogramas 1 y 120 a 24 fps. El usuario puede seleccionar cualquiera de ellas junto al plano del reparto y los tres retratos frontales. Créditos y procedimiento para producir las mallas de calle en [el civil de Higgsfield](../../assets/mercado-20261126/residente-de-calle.md) y [los perfiles del jugador](../../assets/mercado-20261126/jugador-portatil.md).

Los PNG de 500 × 620 píxeles se renderizan con Cycles en CPU, con 48 muestras por píxel y sin reducción de ruido. Para el contraste del cabello se linealiza sRGB y se calcula la luminancia Y en la región de X = 125–354 e Y = 185–284 de cada imagen, con origen arriba a la izquierda. El contraste de cada banda es la raíz de la media de las diferencias al cuadrado entre dos desenfoques gaussianos, dividida por la luminancia media de esa región. Se registran escalas de 1 a 4 y de 4 a 12 píxeles. La franja superior de 45 filas aporta un control de fondo en cada actor. [Registro de las cámaras, huellas y medidas](mediciones.json).

La escena de entrega se volvió a abrir en Blender 4.3.2 y se cotejó con tres importaciones independientes de los GLB definitivos. Coinciden las coordenadas locales, topología, normales de esquina, UV, pesos, articulaciones de los vértices y texturas empaquetadas de cada perfil. Las siete escenas se guardaron en el fotograma 1 con 35 imágenes incorporadas. Cada actor tiene 49 huesos. Nómada y Aurora conservan once acciones cada uno y el civil, seis. [Inspección del archivo reabierto](modelos.json).

La película del reparto reúne 60 ángulos distintos por actor, a 12 fps y durante cinco segundos. Los tres primeros fotogramas individuales coinciden con una nueva captura desde el archivo completo a 250 × 310 píxeles y 16 muestras de Cycles. El MP4 mide 782 × 364 e incluye los nombres encima de las tres vistas. [Datos de las vueltas y del vídeo](orbita.json).

## Reproducción

Ejecutar la misma orden con los GLB y una carpeta de salida nueva para cada versión.

```sh
blender -b --python-exit-code 1 -P tools/qa/assemble_cast_studio.py -- \
  perfiles/nomada-urbano.glb residente/residente-mercado-lod0.glb perfiles/aurora-entallado.glb \
  actual/reparto.blend --render actual/reparto.png --portraits actual/retratos --crowns actual/coronillas
blender -b actual/reparto.blend --python-exit-code 1 -P tools/qa/check_cast_studio.py -- \
  perfiles/nomada-urbano.glb residente/residente-mercado-lod0.glb perfiles/aurora-entallado.glb actual/registro.json
python3 tools/qa/compose_cast_portraits.py actual/coronillas v0.20.35 actual/cartas \
  --crowns --before anterior/coronillas --before-version v0.20.34
python3 qa/cast-crowns-v02035/medir.py anterior/coronillas actual/coronillas \
  anterior/registro.json actual/registro.json actual/mediciones.json
```

Para repetir el detalle de la sien, abrir cada estudio y renderizar el fotograma 20 desde la escena correspondiente.

```sh
blender -b actual/reparto.blend -S 'Coronilla · Nómada' -o "$PWD/actual/sien-###" -F PNG -f 20
```
