# Párpados del residente en Blender

La fila superior de cada nivel muestra el material del GLB en el estudio de retrato de 85 mm. La fila inferior usa la cámara ortográfica de 13,5 cm de ancho de v0.20.37. En ella se muestra el color de la textura sin iluminación para distinguir el pigmento de la sombra proyectada. En Blender cada GLB conserva una fase horneada en la textura y admite las seis animaciones del cuerpo. Las mallas mantienen su silueta. En la acera, el material del juego anima el cierre y la reapertura. [Autoría y controles](../../assets/mercado-20261126/residente-de-calle.md).

![Parpadeo en los retratos de estudio y en los acercamientos de ambos niveles de detalle](comparacion.webp)

Los 3.588 píxeles de cada ventana ocular coinciden entre las dos mallas en las tres fases. Con el ojo abierto, mirar de un extremo al otro cambia 2.771 píxeles en el ojo izquierdo del encuadre y 2.831 en el derecho. Tras el cierre, las dos direcciones producen exactamente el mismo color en cada píxel. La piel que cubre el iris alcanza 77,09 y 81,16 sobre 255 en las dos bandas centrales. La pérdida de luminancia máxima en la antigua costura del párpado derecho queda en 1,79 sobre 255.

En el retrato ampliado del nivel lejano se distinguen facetas en la sien, la oreja, la mejilla y la nariz, además de una arista vertical en la frente. Los 137.500 píxeles RGB de su recorte abierto de 85 mm coinciden con el retrato de v0.20.37. El nivel cercano también reproduce su referencia en ese encuadre. La galería sitúa las dos mallas a distancia de retrato para poder examinar cómo se simplificó el rostro. [Control del retrato heredado](retrato-abierto.json).

## Ensayos de autoría

En el primer cierre, la sombra que el donante ya tenía sobre la pestaña se estiraba con la piel. Desaparecía el iris, pero quedaba una abertura oscura en el ojo izquierdo del encuadre. Su franja oscura central medía 14 píxeles con el ojo abierto, 24 a medio cerrar y 36 al cerrarse. El tejido desplegado apenas alcanzaba una luminancia de 12,0 sobre 255 en ese ojo y de 23,6 en el otro. La comparación conserva el pigmento importado en Blender y las huellas de los seis GLB de ese ensayo. [Secuencia inicial](control-inicial.webp) · [Mediciones iniciales](control-inicial.json).

En el siguiente ensayo, la piel recuperó el color de la región que rodea el ojo. En Blender apareció una línea diagonal de un píxel sobre el párpado derecho cerrado. El color calculado directamente desde la lámina frontal se mantuvo continuo en ese punto. Las imágenes de esta comparación se ampliaron mediante vecino más próximo para poder distinguir los texeles afectados. [Comparar el GLB con la proyección](costura-inicial.webp) · [Huellas y coordenadas](costura-inicial.json).

## Cómo se leen las imágenes

Las tres columnas corresponden a un cierre de 0, 0,5 y 1 con la mirada centrada. El estudio importa cada GLB y comprueba las 49 articulaciones y las seis pistas de animación. El retrato usa los materiales PBR, las tres luces del estudio y el fotograma 6 de la acción de reposo. Las vistas de pigmento son de 540 × 160 píxeles, equivalentes a 4 píxeles por milímetro en el plano frontal del rostro. La escala, las ventanas oculares y la cámara proceden de la [comparación de v0.20.37](../portable-resident-gaze-v02037/README.md).

En cada ventana de 92 × 39 píxeles, el comparador contrasta las dos mallas y mide cuánto varían al pasar de mirada izquierda a derecha. Con el ojo cerrado, cambiar de lado comprueba si todavía se ve parte del iris. Las capturas del rostro abierto se comparan también con los GLB neutros archivados de v0.20.37.

Para distinguir la piel de las pestañas se toma la luminancia del pigmento sRGB en las 19 columnas centradas en x = 134 y x = 406. Primero se promedia cada fila y luego se toma la mediana de las filas indicadas, numeradas desde cero. En el rostro abierto, las filas 39–47 cubren piel por encima del borde y las filas 57–63 cubren la pestaña oscura. En el rostro cerrado, las filas 66–78 corresponden a la superficie desplegada por encima de la nueva línea de pestañas. Se comprueba que ese tejido se parezca más a la referencia de piel que a la de pestaña. Se mide además la longitud del tramo vertical continuo que queda por debajo de 20/255 entre las filas 45 y 101. La tolerancia para el espesor de la banda cerrada es un píxel por lado respecto de la imagen abierta. [Resultados por ojo y por malla](mediciones.json).

La prueba de la costura sigue el trazo del segundo ensayo en las 49 columnas de x = 405 a 453. En cada columna mide la caída de luminancia respecto a la mediana de sus vecinos en un cuadro de 5 × 5 píxeles. En ese ensayo, 23 columnas perdieron más de 10 niveles sobre 255 y una llegó a perder 45,23. La caída máxima en la proyección directa del mismo material y cámara fue de 0,77. Se compara la misma línea después de hornear los modelos finales.

## Reproducir

Usar Blender 4.3.2 y las [dependencias de autoría](../../assets/mercado-20261126/jugador-portatil.md). Colocar los modelos neutros de v0.20.37 en `artifacts/v037/lod0/` y `artifacts/v037/lod1/`. El primer bloque exporta las tres fases y los controles laterales y valida sus archivos.

```sh
for pose in abierto medio cerrado abierto-negativo abierto-positivo cerrado-negativo cerrado-positivo; do
  case "$pose" in medio) blink=0.5 ;; cerrado*) blink=1 ;; *) blink=0 ;; esac
  case "$pose" in *negativo) gaze=-1 ;; *positivo) gaze=1 ;; *) gaze=0 ;; esac
  dir="artifacts/parpado/modelos/$pose"
  python3 tools/export_market_resident.py --blink "$blink" --gaze "$gaze" --output "$dir"
  for lod in lod0 lod1; do
    node tools/qa/validate_glb.cjs "$dir/$lod" artifacts/gltf-tools/node_modules/gltf-validator
  done
done
blender -b --python-exit-code 1 -P qa/portable-resident-blink-v02038/renderizar.py -- \
  artifacts/parpado/modelos artifacts/v037 artifacts/parpado/renders
python3 qa/portable-resident-blink-v02038/comparar.py \
  artifacts/parpado/modelos artifacts/parpado/renders artifacts/v037 artifacts/parpado/laminas
```
