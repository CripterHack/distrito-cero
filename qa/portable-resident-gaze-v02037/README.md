# La mirada del residente en Blender

La comparación registra ambos modelos de calle en una cámara ortográfica de 13,5 cm de ancho. Cada vista de 540 × 160 píxeles conserva la escala de 4.000 píxeles por metro. En Blender 4.3.2 se importa cada GLB por separado, se pone la armadura en reposo y se conecta su textura de color a una emisión para comparar el pigmento con iluminación constante. La columna de referencia proyecta los triángulos y las UV originales del residente de Higgsfield, con el mismo pigmento orbital neutro que en v0.20.36. [Origen y autoría de los dos modelos](../../assets/mercado-20261126/residente-de-calle.md).

![Referencia del donante y las miradas de ambos modelos en la misma cámara](comparacion.webp)

La primera fila muestra el modelo cercano y la segunda el lejano. La malla lejana de v0.20.36 tenía una diagonal que cortaba el ojo incluso en reposo. La vista frontal de ambas versiones permite observar el cambio de geometría independientemente del desplazamiento del iris. La mirada lateral está horneada al exportar las dos poses. Cada GLB conserva las seis acciones del residente.

En las dos aberturas del modelo cercano, el error medio por canal RGB respecto al donante pasa de 9,22 y 13,68 a 0,65 y 0,78 sobre 255. En el modelo lejano partía de 32,48 y 76,28 y alcanza los mismos valores. Los 3.588 píxeles de cada apertura coinciden entre los niveles de detalle en las tres poses.

En el extremo negativo los interiores de los dos iris se desplazan 7 y 8 píxeles. En el positivo se desplazan 9 y 7 píxeles. Las muestras fuera de los rectángulos de los ojos conservan el mismo RGB que en la mirada neutral de su LOD. Las seis importaciones pasaron el validador de Khronos con cero errores y cero avisos.

## Cómo se midió

Cada abertura se contrasta con la referencia del donante en un rectángulo de 92 × 39 píxeles. El desplazamiento horizontal se estima mediante la traslación que maximiza la correlación de un recorte de 44 × 10 píxeles del iris neutro con el fotograma lateral, restando la media de cada canal. La búsqueda recorre ±20 píxeles. El JSON registra las posiciones, correlaciones, diferencias de color y huellas de cada GLB. La comparación abarca todas las vistas binarias fuera de la imagen de pigmento, incluidas las del rig y las seis acciones. [Mediciones](mediciones.json) · [Prueba independiente en la calle](../market-resident-gaze-v02037/README.md).

## Reproducir

Desde la raíz de v0.20.37, con los dos GLB publicados de v0.20.36 en `artifacts/v036/lod0/` y `artifacts/v036/lod1/`, ejecutar los siguientes comandos. Las dependencias de desarrollo y el validador oficial se indican en la [receta del jugador](../../assets/mercado-20261126/jugador-portatil.md).

```sh
python3 tools/export_market_resident.py --gaze -1 --output artifacts/mirada/modelos/negativo
python3 tools/export_market_resident.py --gaze 0 --output artifacts/mirada/modelos/neutro
python3 tools/export_market_resident.py --gaze 1 --output artifacts/mirada/modelos/positivo
for pose in negativo neutro positivo; do
  node tests/market_resident_export.cjs "artifacts/mirada/modelos/$pose"
  for lod in lod0 lod1; do
    node tools/qa/validate_glb.cjs "artifacts/mirada/modelos/$pose/$lod" artifacts/gltf-tools/node_modules/gltf-validator
  done
done
python3 tests/market_resident_pigment.py artifacts/mirada/modelos/neutro \
  --negative artifacts/mirada/modelos/negativo --positive artifacts/mirada/modelos/positivo
blender -b --python-exit-code 1 -P qa/portable-resident-gaze-v02037/estudio.py -- \
  artifacts/mirada/modelos artifacts/v036 artifacts/mirada/renders
python3 qa/portable-resident-gaze-v02037/comparar.py \
  artifacts/mirada/modelos artifacts/mirada/renders artifacts/v036 artifacts/mirada/lamina
```
