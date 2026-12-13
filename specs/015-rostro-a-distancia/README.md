# El rostro del residente a distancia

En v0.20.38, al pasar a la malla lejana, el contorno del pelo sobre la sien se vuelve diagonal. En la mejilla aparece una cuña oscura que llega hasta la nariz. Se aprecia en los dos visores al igualar la escala de las caras. En la calle, el cambio ocurre con una proyección mucho más pequeña. [Retrato de partida](../../qa/portable-resident-blink-v02038/comparacion.webp) · [Seguimiento del reparto](https://github.com/CripterHack/distrito-cero/issues/5).

## Criterios

- Conservar en los dos niveles de detalle los triángulos de la cabeza cercana desde la mandíbula hasta la coronilla. Comparar la posición, la normal, las UV y la influencia de los huesos de cada esquina en reposo. Verificar también el paso de una pose a otra.
- Repetir el retrato a 85 mm en Blender. Comparar las sienes, la nariz y las mejillas con el retrato cercano de v0.20.38 y examinar la silueta. Comprobar en WebGL la vista frontal, tres cuartos y el cambio de malla al mover la cámara de calle.
- Conservar la pose y los materiales del modelo cercano, la mirada y el cierre de los ojos. Cada triángulo debe respetar la orientación de su isla UV. Las dos mallas deben mantener la conectividad de las costuras y los pesos del modelo de autoría.
- Mantener la malla lejana por debajo del 62 % de la cercana. Medir los búferes y el HTML por separado. El coste por fotograma requiere una GPU física.

## Plan y reversión

La prueba inicial cuenta 896 triángulos de la malla cercana y 749 de la lejana con al menos una esquina por encima de 1,60 m. La referencia es la geometría del residente de Higgsfield ya instalada en el juego. El conversor construye una malla intermedia con anclajes solapados a la altura del cuello. Sustituye regiones limitadas por aristas comunes y conserva las dos caras de las costuras UV. Por último recupera los triángulos del pliegue de la nuca en ambas mallas. La malla intermedia solo interviene durante la conversión.

Para volver a v0.20.38, recuperar el conversor, los datos de la malla, la prueba de continuidad y los archivos de versión de la revisión de partida. Reconstruir el HTML y los GLB a partir de esa misma revisión. [Base de comparación](https://github.com/CripterHack/distrito-cero/commit/86990273c83f5dc4a929e7b60bc730085e9624a5).

## Resultado y coste

| Medida | v0.20.38 | v0.20.39 |
| --- | ---: | ---: |
| Triángulos cercanos | 9.953 | 10.059 |
| Triángulos lejanos | 5.683 | 6.085 |
| Triángulos de cabeza cercanos y lejanos | 896 y 749 | 1.002 y 1.002 |
| Vértices distintos en la tabla común | 8.276 | 8.145 |
| Bytes de la tabla común a 34 bytes por entrada | 281.384 | 276.930 |
| Bytes del búfer cercano decodificado | 1.910.976 | 1.931.328 |
| Bytes del búfer lejano decodificado | 1.091.136 | 1.168.320 |
| Bytes del HTML | 13.594.527 | 13.592.652 |

Una comprobación de intersecciones con Blender encontró diez pares de triángulos no adyacentes que se atravesaban en la nuca de la malla cercana original. El parche sustituye 66 triángulos por 172. Se conservan 9.887 de los triángulos cercanos anteriores. La cabeza completa se coteja con sus UV, normales, articulaciones y pesos. El tamaño de cada búfer decodificado se obtiene a partir de tres esquinas por triángulo, 16 componentes por esquina y cuatro bytes por componente. La selección de distancia conserva un dibujo por instancia en el pase de color.

- [WebGL y movimiento de cámara](../../qa/market-face-lod-v02039/README.md). Para aislar la malla en los retratos se igualan pose y cámara. El barrido de calle usa el selector de distancia del juego.
- [Modelos editables en Blender](../../qa/portable-face-lod-v02039/README.md). La silueta del retrato lejano se compara con el cercano de v0.20.38. También se registra el efecto del nuevo empaquetado en los texeles de color.
- [Conversor](../../tools/prepare_market_ped.cjs) · [Origen del personaje](../../assets/higgsfield-20261125/manifest.json) · [Exportación de los GLB](../../assets/mercado-20261126/residente-de-calle.md).

## Reproducción

Desde la raíz, con las dependencias de desarrollo y Blender 4.3.2, ejecutar el conversor con `meshoptimizer` 0.23.0. El control de intersecciones incluye triángulos cuyo centro en reposo queda a más de 1,32 m del suelo y a menos de 24 cm del eje del cuerpo en horizontal. Se excluyen pares que comparten un vértice geométrico.

```sh
npm install --prefix artifacts/gltf-tools --ignore-scripts --no-package-lock --save-exact meshoptimizer@0.23.0
node tools/prepare_market_ped.cjs artifacts/gltf-tools/node_modules/meshoptimizer artifacts/residente.js
cmp src/market-ped-data.js artifacts/residente.js
node --test tests/market-ped-asset.test.cjs tests/market-ped-material.test.cjs
blender -b --python-exit-code 1 --python tests/check_market_ped_knees.py
python3 build.py --check
```
