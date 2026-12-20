# El índice derecho al recargar y pulsar

[Contacto del índice · SPEC-029](../../specs/029-indice-derecho/README.md) · [Medidas de la pose dibujada](mediciones.json) · [Recarga de la mano izquierda](../reload-v02052/README.md)

A la izquierda se ve [v0.20.52](https://github.com/CripterHack/distrito-cero/commit/903de5d31487c96e47e087b979884c3216193769) y a la derecha, v0.20.53. Cada pareja de fotogramas comparte cámara, apariencia, posición del personaje, iluminación, instante y estado de munición. El signo negativo en los pies de foto representa un vértice de la mano que se encuentra dentro de la pieza. Se mide el índice derecho en 19 parejas y la mano izquierda en la última vista del revólver.

## El borde del cargador

![Nómada en dos fases de la recarga y Aurora en plano de conjunto](recarga.webp)

En la primera fila, al 13 % de la recarga, el cargador sigue asentado. La vista lateral permite comparar la punta del dedo con el borde oscuro. En la segunda, al 52 %, la otra mano ya ha retirado la pieza. La cámara baja muestra el hueco entre el índice y el resto de la mano. La toma de Aurora permite revisar los dos brazos. Al 13 % con Nómada, el mínimo del índice sobre el cargador pasa de −4,956 a +1,275 mm.

## La posición de reposo

![Perfiles del índice derecho al 52 % de la recarga](equipos.webp)

El fusil Horizonte y el subfusil Kestrel comparten la zona de agarre visible en este encuadre. Se capturan ambos por separado y se comprueba que coinciden la cámara, la postura y las distancias antes de mostrar una sola fila para los dos. La galería recorta las filas 125 a 534 de los PNG de perfil, con los 720 píxeles de ancho originales.

En los cinco perfiles, la distancia al guardamonte pasa de −6,029 a +0,795 mm. En el fusil también se distingue el cambio de postura del pulgar. Desaparece la muesca de la piel en la unión con el cuerpo del equipo, aunque el pulgar sigue extendido por el mismo lado que el índice. Queda pendiente revisar la oposición del pulgar y el agarre completo. El [ensayo del pulgar](../../specs/029-indice-derecho/pulgar.md) aísla el cambio de apoyo y mide la deformación de la piel.

## El recorrido al pulsar y soltar

![Nueve muestras del índice derecho de Nómada al disparar con el fusil Horizonte](pulsacion.webp)

El primer fotograma parte del apuntado. Se mantiene la pulsación durante cinco pasos y se suelta en el sexto. La simulación registra un disparo y gasta una unidad. Se muestran los pasos 0, 1, 2, 3, 5, 6, 7, 10 y 18 a 60 Hz. Cada intervalo se multiplica por 9,6 en la reproducción y la imagen final se mantiene 900 ms. La barra inferior sitúa las muestras dentro de los 300 ms de la secuencia.

En el paso 5, el vértice que queda más cerca del gatillo pasa de la falange media a la distal. La yema queda a menos de un milímetro del gatillo. Al soltar, la mayor penetración previa en la barra del guardamonte se ve en el paso 6. En esa muestra ahora queda un margen de 3,244 mm. La tabla compara las distancias antes y después en milímetros.

| Paso | Barra del guardamonte | Gatillo | Cargador |
|---:|---:|---:|---:|
| 0 | −6,029 → +0,795 | +12,032 → +18,066 | −4,956 → +1,275 |
| 1 | −9,479 → +5,117 | −2,673 → +14,943 | +2,111 → +1,289 |
| 2 | −9,463 → +2,488 | −2,897 → +6,596 | +10,880 → +3,981 |
| 3 | −9,444 → +1,118 | −2,521 → +2,585 | +15,906 → +4,890 |
| 5 | −9,470 → +0,797 | −2,368 → +0,869 | +19,522 → +5,232 |
| 6 | −9,494 → +3,244 | −2,999 → +8,999 | +8,303 → +3,245 |
| 7 | −9,446 → +5,196 | −2,574 → +15,660 | +1,388 → +1,557 |
| 10 | −9,321 → +1,904 | +6,173 → +19,131 | −6,253 → +1,871 |
| 18 | −6,379 → +0,799 | +11,748 → +18,070 | −5,345 → +1,277 |

## El apoyo en el revólver

![Nómada al apuntar, pulsar y recargar con el revólver Nexo](revolver.webp)

El tambor sube 25 mm en el espacio local del revólver. Las dos primeras filas siguen el índice derecho. En el paso 5, la distancia al gatillo pasa de −2,368 a +0,869 mm y al tambor, de +4,155 a +6,736 mm.

La última fila muestra la mano izquierda de apoyo al 52 % de la recarga. En esta vista cambia también la postura del brazo izquierdo. La separación de la mano frente al tambor pasa de −1,480 a +0,741 mm y frente a la barra inferior del guardamonte, de −3,226 a +0,782 mm. El ensayo de [superficies del revólver](../../specs/029-indice-derecho/superficies-revolver.md) incluye el guardamonte completo y documenta los cruces que persisten al iniciar y terminar la maniobra.

## Cómo se midió

- El [capturador](indice.py) reutiliza la [escena de referencia](../../tools/qa/character_stage.js) con la cámara situada en el marco del equipo. En cada muestra se prepara al jugador de pie en la calle, con la mira activada y la inclinación neutra. Para la recarga se descuenta una unidad, se llama a `reloadWeapon` y se fija el avance indicado. Para disparar se avanza el reloj y `equipmentStep` desde el apuntado hasta el paso solicitado.
- La geometría corresponde a la piel y las uñas. Para el índice derecho se seleccionan los vértices cuyo hueso de mayor peso pertenece a cualquiera de sus tres falanges. En la vista izquierda del revólver se considera toda la mano de apoyo. Se deforman con las matrices del motor WebGL 2 mediante cuaterniones duales. Se guarda el vértice que da el mínimo para cada pieza, junto a su hueso y posición antes de descontar los 42 mm del desnivel de la calle. La piel y las piezas reciben el mismo desplazamiento.
- El gatillo, la barra inferior del guardamonte y el cargador usan las cajas de la [geometría del equipo](../../src/equipment-geometry.js). El capturador comprueba sus ocho esquinas y sigue los ejes del cargador móvil por separado. En el revólver se mide el tambor en lugar del cargador. Se leen los dos aros de su malla y se calcula la distancia al prisma de dieciséis caras laterales.
- El [comparador](comparar.py) valida el estado de la escena, las huellas de las capturas, las posiciones del equipo y las matrices de los 49 huesos. En las 19 tomas derechas sólo cambian las seis matrices del índice y el pulgar. En la toma restante cambia también el brazo de apoyo. Los PNG originales de 720 × 624 se convierten a WebP para su consulta. Las cifras proceden de la geometría en 3D. Un vértice medido puede quedar oculto en la imagen.
- Estas tomas preparadas cubren dos apariencias y un conjunto de fases. Se mantienen los modelos en apuntado completo. El adelanto del revólver al recargar en guardia baja queda fuera de esta galería. El muestreo de vértices puede pasar por alto cruces de triángulos. No certifica otras posturas, el contacto de toda la mano ni el rendimiento en GPU física. Revisar además los [cruces entre mallas](../../specs/029-indice-derecho/superficies.md).

## Reproducción

Desde la raíz de v0.20.53, con Python 3.11 o posterior, Git, Pillow, DejaVu Sans, Playwright y Chromium. Se usó Chromium 156.0.8078.79 sin conexión, calidad alta y SwiftShader. La referencia se capturó en tres sesiones. En la versión actual, `--todos` reutiliza el navegador y vuelve a inicializar la escena y la simulación en cada lote. Las versiones del navegador, el controlador y los códecs pueden cambiar los píxeles o la compresión.

```sh
set -eu
python3 build.py --check
destino="$(mktemp -d)"
qa=qa/index-v02053
export DC_QA_BROWSER=/usr/bin/chromium
git show 903de5d31487c96e47e087b979884c3216193769:index.html > "$destino/v52.html"
python3 -B "$qa/indice.py" "$destino/v52.html" "$destino/antes"
python3 -B "$qa/indice.py" "$destino/v52.html" "$destino/antes-revolver" --revolver
python3 -B "$qa/indice.py" "$destino/v52.html" "$destino/antes-apoyo" --apoyo
python3 -B "$qa/indice.py" index.html "$destino/despues" --todos
python3 -B "$qa/comparar.py" "$destino/antes" "$destino/despues" "$destino/galeria"
```
