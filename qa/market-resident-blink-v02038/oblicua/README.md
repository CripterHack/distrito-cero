# El párpado de perfil bajo luz rasante

En la cámara de calle a −50°, la primera prueba ocultaba el iris pero dejaba la forma abierta del ojo en sombra. Al desplegar pigmento de la piel de esa misma órbita, el párpado se distingue desde medio cierre y la pestaña queda en su borde inferior. En ambas filas se conservaron la pose, el jugador, la luz a 12° y la cámara. La lámina recorta los fotogramas nativos a su escala original. [Comparación de los dos materiales](rasante.webp).

| Mediana de luminancia sobre 255 | Abierto | Medio cierre | Cerrado |
| --- | ---: | ---: | ---: |
| Primera prueba | 1,93 | 1,93 | 1,93 |
| Piel desplegada | 1,93 | 25,99 | 30,26 |

Las cifras corresponden a las columnas 653–666 y las filas 415–425 del fotograma de 852 × 744, en el párpado visible. En esas mismas columnas, el pigmento de referencia de la piel superior mide 34,91 y el borde oscuro abierto, 2,00. Se ponderaron los tres canales RGB con 0,2126, 0,7152 y 0,0722. La prueba compara el tejido cubierto con ambos valores bajo la misma luz. [Regiones, huellas de los HTML y de las imágenes](mediciones.json).

Con la piel desplegada cambian 5.173 píxeles entre abierto y cerrado. Con ambos párpados juntos, los tres fotogramas completos de mirada lateral izquierda, central y lateral derecha son idénticos. Se comprueba el LOD cercano en esta vista oblicua. La forma geométrica de la cuenca y la cresta junto al lagrimal provienen de la malla original. [Ambos LOD y secuencia frontal en WebGL](../README.md).

Para repetir el control de la versión de trabajo desde la raíz, con las dependencias de QA y Chromium, ejecutar el siguiente comando. La carpeta de salida debe ser nueva. El script usa la instancia de calle y el sombreador del juego. Sólo se fijan la apertura y la mirada para comparar la misma pose.

```sh
DC_QA_BROWSER=/usr/bin/chromium python3 qa/market-resident-blink-v02038/oblicua/perfil.py capturar index.html artifacts/perfil-rasante
```
