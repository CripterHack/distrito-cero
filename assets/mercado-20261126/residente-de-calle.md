# Residente editable del Mercado

Los dos GLB contienen las mallas que se dibujan en la acera. El modelo cercano contiene 10.059 triángulos y el lejano, 6.085. Comparten los 1.002 triángulos de la cabeza por encima de 1,60 m, incluidos los que cruzan esa altura en reposo. Las órbitas de ambos conservan los triángulos del donante alrededor de los párpados. Ambos incluyen las 1.062 caras de las paredes entre los dedos, los pesos de las 49 articulaciones y las seis acciones del civil de Higgsfield. El [original de autoría](../higgsfield-20261125/character-walk.glb) conserva sus imágenes 4K y las dos claves adicionales para inspeccionar los índices.

El exportador recupera las UV del cuerpo y guarda en PNG los mapas de color, normales y rugosidad-metal de 1024 × 1024 que comparte con el jugador urbano. La superficie entre los dedos conserva su muestra de color en un segundo material. Las tangentes siguen MikkTSpace. En glTF, las luces del visor determinan el aspecto de esos materiales.

En v0.20.39 la base del cuello une la cabeza con los hombros de cada malla por aristas comunes. El pliegue de la nuca recupera los triángulos del original. El atlas de color del GLB se ajusta a la cobertura de las dos mallas. Al llevar los ojos de la cabeza cercana a ambos modelos, ese atlas pasó de 1.472 × 1.088 a 1.392 × 1.056. Al editar el material, usa la segunda capa de UV de la misma exportación para el color. [Prueba de pigmento y retratos](../../qa/portable-face-lod-v02039/README.md).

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

## Editar la mirada del residente

Los dos GLB abren con la mirada al frente. El exportador escribe `pigmento-orbital.png` y `mirada.json` junto a ellos. La excursión máxima del pigmento es de 2,5 mm en el interior de cada abertura. La lámina RGBA contiene las tres islas del donante 4K y los dos parches frontales de los ojos en el cuarto cuadrante. El JSON identifica el origen y tamaño de cada recorte en texeles desde la esquina superior izquierda, la densidad en texeles por metro, el centro de cada ojo en la pose de enlace y las huellas de procedencia. Dentro de cada parche el alfa guarda el campo que fija las comisuras y el borde de los párpados.

Para examinar una mirada lateral en un visor glTF, exporta el pigmento en esa pose. El valor de `--gaze` recorre de −1 a +1 en el eje X del modelo. El valor 0 es la pose frontal. En el juego, el renderizador mueve ambas pupilas al variar la posición del jugador. En Blender, cada GLB conserva la pose de mirada elegida durante las seis acciones de cuerpo.

```sh
python3 tools/export_market_resident.py --gaze -1 --output artifacts/residente-negativo
python3 tools/export_market_resident.py --gaze 1 --output artifacts/residente-positivo
python3 tests/market_resident_pigment.py artifacts/residente-calle \
  --negative artifacts/residente-negativo --positive artifacts/residente-positivo
```

El horneado toma las coordenadas de reposo de cada triángulo de calle, con las UV de color propias de su nivel de detalle. El desplazamiento se atenúa junto a las comisuras antes de muestrear la diferencia de pigmento del parche frontal en sRGB. El PNG de color y el visor filtran texeles de manera distinta al atlas WebGL con mipmaps. El verificador comprueba que todas las posiciones, normales, tangentes, articulaciones, atributos UV, animaciones y mapas ajenos al pigmento sean idénticos entre poses del mismo LOD. También compara cada texel externo a las islas orbitales. [Comparación de los GLB en Blender](../../qa/portable-resident-gaze-v02037/README.md).

## Editar el parpadeo

En el juego, el cierre avanza con el tiempo de simulación de cada residente. Para examinar uno de esos instantes en Blender, `--blink` admite cualquier valor entre 0 y 1. En 0 los ojos están abiertos, en 0.5 están a medio cerrar y en 1 los párpados se tocan. Se puede combinar con `--gaze` para observar cómo el párpado cubre el iris al mirar de lado. Cada llamada escribe ambos niveles de detalle. Las seis acciones del cuerpo pueden reproducirse con la pose ocular elegida.

```sh
python3 tools/export_market_resident.py --blink 0.5 --output artifacts/residente-entrecerrado
python3 tools/export_market_resident.py --blink 1 --output artifacts/residente-cerrado
```

La imagen `pigmento-orbital.png` conserva la piel y las pestañas del donante y codifica los bordes superior e inferior por separado para cada ojo. El archivo `mirada.json` describe el contorno en `blink`, indica la fila de la piel expuesta en `blink.upperSkinRow` y registra la pose de la exportación en `blinkPose`. El cierre modifica el pigmento del material. La forma de la órbita en el perfil viene de la malla original. Al hornear una pose de cierre, el exportador prolonga tres texeles el color del párpado sobre el espacio libre junto al contorno UV. Así el filtro del visor sigue muestreando piel al atravesar una costura. Para revisar una edición, reconstruye el modelo y contrasta apertura, medio cierre y contacto desde la misma cámara. [Criterios del parpadeo](../../specs/014-parpadeo-del-residente/README.md).
