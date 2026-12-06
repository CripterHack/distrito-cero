# Las prendas entalladas en los GLB del jugador

La comparación muestra la chaqueta y el pantalón de la visita de Aurora al Mercado. Son los modelos editables importados en Blender 4.3.2. En cada fila se conserva la cámara ortográfica, la pose de reposo en el fotograma 6, la escala métrica y las tres luces de área. El GLB usa deformación lineal de glTF. [Comparación en el juego](../tailored-folds-v02036/README.md).

![La manga y la rodilla de Aurora en v0.20.35 y v0.20.36](comparacion.webp)

## Mallas y mapas

La comparación expande los índices del GLB en orden de dibujo. Una esquina corresponde a un vértice de un triángulo. Las esquinas adyacentes pueden compartir posición. Los pliegues modifican la posición de 10.795 esquinas de la chaqueta y 11.330 del pantalón en más de un milímetro respecto a v0.20.35. La mayor diferencia en la muestra de hombro es de 7,78 mm, en la muestra de codo es de 9,74 mm y en la de rodilla es de 9,94 mm. Entre las 33.965 caras de ambas prendas hay 97 que ya tenían área cero en la pose de reposo anterior. Las demás conservan su orientación y su área sigue siendo positiva. [Mediciones de las prendas](mediciones.json).

Las 48.078 esquinas de la chaqueta y las 53.817 del pantalón coinciden exactamente en posición y normal con una lectura del sombreador de producción sobre el VAO de calle, en reposo. Al omitir el atributo del relieve en el control independiente aparecen diferencias de hasta 8,75 y 9,52 mm, respectivamente. Los dos mapas de normales de 1024 × 1024 recogen los cambios de la superficie. Se comprobó el píxel de cada mapa de pigmento, rugosidad y normales con la misma entrada de relieve que usa el juego.

El cambio de color de chaqueta de 6 a 0 afecta únicamente a su atlas. El cambio del pantalón de 2 a 0 afecta únicamente al del pantalón. Los dos GLB conservan las coordenadas UV de la ropa, las asignaciones a articulaciones, los pesos, las matrices de reposo y las once acciones anteriores. Nómada conserva la geometría y los mapas de v0.20.35. La procedencia de los pliegues de Aurora queda incorporada en el campo `extras.fittedRelief` de su GLB junto a las huellas del donante de Higgsfield y del vestuario urbano del que se extrajo la forma.

El estudio de entrega se volvió a abrir, se renderizó y se comparó con importaciones independientes del GLB de cada actor. Las imágenes de la lámina preservan los píxeles de los PNG. [Inspección de los tres personajes](modelos.json) · [Control de imágenes](estudio.json).

## Reproducción

Obtener los dos pares de glTF editables siguiendo la [receta de exportación](../../assets/mercado-20261126/jugador-portatil.md) para cada versión. El script compara v0.20.35 con la revisión indicada por el HTML y comprueba el resultado contra las lecturas de WebGL 2. El navegador de las pruebas debe admitir WebGL 2 y las dependencias están en requirements-dev.txt.

```sh
DC_QA_BROWSER=/usr/bin/chromium python3 qa/portable-tailoring-v02036/comprobar.py \
  artifacts/antes/perfiles artifacts/despues/perfiles index.html artifacts/control-portable.json
```

En una carpeta nueva por versión, crear el estudio con los tres GLB y añadir las vistas de hombro y rodilla. El último comando compara los dos estudios.

```sh
blender -b --python-exit-code 1 -P tools/qa/assemble_cast_studio.py -- \
  perfiles/nomada-urbano.glb residente/lod0/residente-mercado-lod0.glb perfiles/aurora-entallado.glb base.blend
blender -b base.blend --python-exit-code 1 -P qa/portable-tailoring-v02036/estudio.py -- estudio \
  --verify perfiles/nomada-urbano.glb residente/lod0/residente-mercado-lod0.glb perfiles/aurora-entallado.glb
python3 qa/portable-tailoring-v02036/componer.py \
  artifacts/antes/estudio artifacts/despues/estudio artifacts/comparacion.webp
```
