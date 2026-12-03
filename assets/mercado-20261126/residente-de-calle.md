# Residente editable del Mercado

Los dos GLB contienen las mallas que se dibujan en la acera. El cercano conserva 9.773 triángulos y el lejano, 5.331. Ambos incluyen las 1.062 caras de las paredes entre los dedos, los pesos de las 49 articulaciones y las seis acciones del civil de Higgsfield. El [original de autoría](../higgsfield-20261125/character-walk.glb) conserva sus imágenes 4K y las dos claves adicionales para inspeccionar los índices.

El exportador recupera las UV del cuerpo y guarda en PNG los mapas de color, normales y rugosidad-metal de 1024 × 1024 que comparte con el jugador urbano. La superficie entre los dedos conserva su muestra de color en un segundo material. Las tangentes siguen MikkTSpace. En glTF, las luces del visor determinan el aspecto de esos materiales.

## Reconstrucción

Instala las dependencias de desarrollo del proyecto y las herramientas de glTF indicadas en la [receta del jugador](jugador-portatil.md). Desde la raíz, ejecuta:

```sh
python3 tools/export_market_resident.py --output artifacts/residente-calle
node tests/market_resident_export.cjs artifacts/residente-calle
node tools/qa/validate_glb.cjs artifacts/residente-calle/lod0 artifacts/gltf-tools/node_modules/gltf-validator
node tools/qa/validate_glb.cjs artifacts/residente-calle/lod1 artifacts/gltf-tools/node_modules/gltf-validator
```

La comparación comprueba todas las esquinas contra los búferes nativos del juego, incluyendo los índices y pesos de las articulaciones. Contrasta las matrices de reposo y los fotogramas clave de las seis acciones con el GLB de autoría. Cada modelo tiene un manifiesto de procedencia y su propio informe de validación.

## Comparar los tres personajes en Blender

Tras exportar los [dos perfiles del jugador](jugador-portatil.md), la receta siguiente reúne a Nómada, el residente y Aurora en una escena editable. Cada personaje conserva su tamaño original en metros. La cámara y las tres luces se comparten. El archivo de Blender incorpora sus texturas y al reabrirlo se comprueban las tres armaduras.

```sh
blender -b --python-exit-code 1 -P tools/qa/assemble_cast_studio.py -- \
  artifacts/perfiles-jugador/nomada-urbano.glb \
  artifacts/residente-calle/lod0/residente-mercado-lod0.glb \
  artifacts/perfiles-jugador/aurora-entallado.glb \
  artifacts/reparto.blend --render artifacts/reparto.png --portraits artifacts/retratos
```

La escena principal conserva el plano general. Las tres escenas de retrato usan cámaras de 85 mm, con la misma escala respecto a los ojos y luz suave oblicua. Las mallas y los esqueletos están enlazados con la escena principal. Añade `--crowns artifacts/coronillas` al comando anterior para crear tres cámaras elevadas de 85 mm. En cada escena de coronilla, la línea de tiempo mueve la cámara alrededor de la cabeza con las luces fijas. [Vistas del reparto en Blender](../../qa/cast-crowns-v02035/README.md).

La piel del residente en el juego tiene una respuesta adicional a la luz lateral y filtra los brillos al alejar la cámara. El GLB entrega el pigmento y los mapas de material en su espacio de color de autoría. La dispersión de la piel y la sombra dinámica del párpado del jugador dependen del renderizador que ilumina la escena.
