# El parpadeo del residente del Mercado

En el retrato del Mercado, la cabeza de `ped:38` ocupa el mismo encuadre que en la [revisión de la mirada](../market-resident-gaze-v02037/README.md). La cámara está a 0,84 m, con un campo vertical de 0,265 radianes. Las imágenes conservan los píxeles del juego a 852 × 744 antes del recorte. Los dos niveles de detalle se fotografían con esa misma ampliación. El juego selecciona normalmente el nivel lejano a mayor distancia.

[Apertura, medio cierre y cierre en las dos mallas](parpado.webp) · [Ciclo natural en movimiento](movimiento.webp) · [Comparación oblicua con luz rasante](oblicua/README.md) · [Mediciones y huellas de las capturas](mediciones.json).

| Cierre | Píxeles que cambian al mirar a ambos lados, ojo izquierdo de la imagen | Ojo derecho |
| --- | ---: | ---: |
| Abierto | 1.949 | 2.271 |
| Medio | 1.098 | 1.395 |
| Completo | 0 | 0 |

A medio cierre, el centro de esa señal baja 3,06 píxeles en el ojo izquierdo de la imagen y 2,21 en el derecho. Con la mirada al frente, el párpado cerrado cambia 10.427 píxeles del retrato. El cambio máximo fuera de las dos regiones oculares es cero. La diferencia que produce la animación coincide píxel por píxel entre ambas mallas en las nueve combinaciones de fase y mirada. Con los ojos abiertos se recupera la misma imagen que en v0.20.37.

El primer ensayo estiraba la sombra de las pestañas y dejaba un hueco negro al cerrar. En v0.20.38, la piel visible sobre el iris alcanza medianas de luminancia de 17,26 y 12,67 sobre 255. El borde de las pestañas conserva 5,86 y 6,00. En el ojo derecho del encuadre todavía se aprecia una franja vertical algo más clara al ampliar la captura. [Control del primer ensayo en Blender](../portable-resident-blink-v02038/README.md).

## Controles de imagen

Se toma una fotografía para cada combinación de malla, fijación del jugador y cierre. En las fases controladas se cambia únicamente el cierre en la instancia dibujada por el material del residente. La malla, la pose, la luz y el resto de la escena se comprueban en cada toma. El jugador se sitúa a 2,60 m de la cara, frente a ella o a 45° de su eje. En v0.20.37 las tres fases dan la misma imagen en las seis combinaciones de malla y fijación.

La diferencia entre mirar a la izquierda y mirar a la derecha permite localizar el pigmento del iris que aún se ve. Se mide por separado en cada abertura ocular, en las mismas ventanas registradas para v0.20.37. El centro vertical de esa diferencia se calcula ponderando cada fila por la suma de su cambio de color. La comparación de dos fijaciones detecta el pigmento móvil incluso si el borde de las pestañas también se ve oscuro.

Se registran 36 fotogramas por versión en Chromium con WebGL 2 y SwiftShader. En cada fotograma se comprueba el dibujo de una sola instancia del residente en el pase de color y la ausencia de errores de WebGL. En la secuencia temporal se avanza la simulación a 60 Hz hasta una parada de la ruta que coincide con el ciclo facial de este residente. La prueba registra 16 fotogramas consecutivos. En el séptimo intervalo se repite el dibujo con el mismo tiempo de simulación y se toma un control con los ojos abiertos. En la muestra del pico, el fotograma coincide píxel por píxel al repetirlo con el tiempo detenido. Al dibujar ese mismo instante con los párpados abiertos se recupera el fotograma de v0.20.37. El archivo animado muestra cada muestra durante 100 ms para poder inspeccionarla.

El control corto de integración utiliza cuatro fotografías. Compara las fijaciones laterales en el LOD cercano con el ojo abierto y cerrado. En la cámara registrada, la mediana de la piel que cubre la pupila también debe superar en cuatro niveles de luminancia sobre 255 tanto la de la pupila abierta como la de la pestaña cerrada. La piel bajo el ojo sirve de referencia de exposición en cada lado. Las franjas de muestra y el procedimiento están en el [comparador](medir.py).

## Reproducción

Con Chromium y las dependencias de QA instaladas, ejecutar desde la raíz del repositorio.

```sh
mkdir -p artifacts/prueba-parpado
git show 35cbbf6:index.html > artifacts/prueba-parpado/v37.html
export DC_QA_BROWSER=/usr/bin/chromium
python3 qa/market-resident-blink-v02038/captura.py --html artifacts/prueba-parpado/v37.html --out artifacts/prueba-parpado/antes
python3 qa/market-resident-blink-v02038/captura.py --html index.html --out artifacts/prueba-parpado/despues
python3 qa/market-resident-blink-v02038/medir.py --before artifacts/prueba-parpado/antes --after artifacts/prueba-parpado/despues --out artifacts/prueba-parpado/laminas
python3 qa/market-resident-blink-v02038/captura.py --html index.html --out artifacts/prueba-parpado/integracion --smoke
```
