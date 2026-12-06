# Nómada, residente del Mercado y Aurora en Blender

Las cámaras retratan los tres modelos editables del juego. El retrato del residente usa su malla cercana. En Blender se pueden elegir los tres primeros planos desde el selector de escenas y volver al plano de cuerpo entero. Cada escena de retrato comparte la armadura, la acción de reposo y los materiales de su personaje con la escena principal.

La cámara tiene un objetivo de 85 mm, sensor vertical de 32 mm y está a 1,05 m del centro de encuadre. El registro utiliza la posición de los ojos en la pose de referencia de v0.20.33. La altura relativa al pivote de cabeza es 39 mm para los jugadores y 88 mm para el residente. Las tres luces blancas y la cámara se sitúan a las mismas distancias relativas para los tres actores. Cycles usa 48 muestras por píxel en CPU, a 500 × 620. La composición conserva todos los píxeles del render. La luz y la respuesta de materiales del juego se pueden revisar por separado en sus retratos de calle.

## Lectura de los retratos

En el residente se ve la abertura del ojo bajo la ceja en el lado menos iluminado y se distinguen el iris y el lagrimal. En Nómada y Aurora se leen pelos individuales en las cejas y se suaviza el límite entre la frente y el nacimiento del peinado. El pelo aún tiene mechones anchos y el residente conserva más contraste facial que ambos jugadores. [Retratos comparados en las dos versiones](estudio-comparativa.webp).

La carta usa Blender 4.3.2 y la misma pose de reposo, cámara, exposición y luces por columna. Cada retrato contiene 310.000 píxeles. Superan una diferencia de ocho niveles de 8 bits en algún canal 9.549 en Nómada, 7.753 en el residente, 10.501 en Aurora. Las huellas de imagen corresponden a las muestras RGB de arriba abajo, lo que permite cotejar los píxeles sin incluir la fecha que Blender escribe en el PNG. El GLB de cada jugador procede del HTML `a7bb0a34aaac6556e9c5264a758a9d1fe0da1265e1da723972a5839abf34be35`. [Huellas de modelos y medidas por retrato](mediciones.json).

Los retratos se renderizaron antes del último ajuste de filtrado de la textura de los ojos en el juego. Se reexportaron los cuatro GLB desde las fuentes definitivas y se validaron con Khronos. El contenido binario completo y todos los datos de mallas, materiales, texturas, esqueletos y animaciones permanecieron idénticos. En los GLB del jugador sólo cambió el campo de procedencia `extras.htmlSha256`. Ambos GLB del residente coincidieron byte por byte. La escena y los píxeles de los retratos siguen correspondiendo a los modelos de entrega. [Comparación de los cuatro archivos](reexportacion.json).

## Reproducción

Primero se exportan los [jugadores](../../assets/mercado-20261126/jugador-portatil.md) y el [residente](../../assets/mercado-20261126/residente-de-calle.md) desde cada revisión que se desea comparar. Repetir la primera orden con los GLB de la otra revisión en directorios de salida nuevos.

```sh
blender -b --python-exit-code 1 -P tools/qa/assemble_cast_studio.py -- \
  artifacts/perfiles/nomada-urbano.glb artifacts/residente/lod0/residente-mercado-lod0.glb \
  artifacts/perfiles/aurora-entallado.glb artifacts/estudio.blend --portraits artifacts/actual
python3 tools/qa/compose_cast_portraits.py artifacts/actual v0.20.34 artifacts/cartas \
  --before artifacts/anterior --before-version v0.20.33
```
