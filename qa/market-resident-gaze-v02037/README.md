# La mirada del residente del Mercado

El residente se detiene en la acera del Mercado mientras el jugador se sitúa a 2,60 m de él. En la cámara frontal, la posición del jugador varía entre el centro y 45° a cada lado. La semilla es 1337 y el actor es `ped:38`. En v0.20.36, las tres posiciones generaron el mismo retrato de 852 × 744 píxeles. El centro horizontal del iris quedó en 289,5 px para el ojo a la izquierda del encuadre y en 547 px para el derecho.

[Mirada hacia ambos lados y al centro](mirada.webp) · [Transición en movimiento](movimiento.webp) · [Comparación de las dos mallas](niveles.webp) · [Plano completo de la calle](calle.webp) · [Encuentro con Aurora en la partida guardada](../market-gaze-visit-v02037/README.md).

En cada una de las tres fijaciones, los 15.472 píxeles RGB de las dos ventanas oculares coinciden exactamente entre los niveles cercano y lejano al repetir la cámara y la pose.

La malla anterior simplificaba la piel y el mapa de pigmento en las cuencas. De cerca, la simplificación del modelo lejano dejaba una diagonal sobre un ojo. Ambos niveles recuperan los triángulos de las órbitas del donante. El cambio de malla neutra se compara por separado del movimiento del iris. Al desviar la mirada, el desplazamiento disminuye hacia los párpados y las comisuras. El contorno oscuro y la exposición local difieren entre los dos ojos de la textura original de Higgsfield.

## Qué se ve en la cámara frontal

| Posición del jugador en el encuadre | Iris a la izquierda de la imagen | Iris a la derecha de la imagen |
| --- | ---: | ---: |
| Izquierda | 289,50 px | 543,25 px |
| Centro | 293,00 px | 550,00 px |
| Derecha | 296,50 px | 556,00 px |

Las coordenadas corresponden al LOD cercano de v0.20.37. Se leen sobre las franjas inferiores en las que la esclerótica queda visible en la referencia. Allí el recorrido horizontal de un extremo al otro mide 7,00 px en un ojo y 12,75 px en el otro. El sombreado del párpado y la forma de cada abertura influyen en cuánto pigmento queda a la vista. Con las fijaciones laterales cambian 3.673 y 3.692 píxeles del retrato. En el fotograma completo de 852 × 744 píxeles, la diferencia máxima fuera de las dos ventanas de control orbital es cero. [Regiones, intervalos de pigmento y resultados](mediciones.json).

## Cómo se toman y miden las imágenes

El juego dibuja al residente con el sombreador de la calle en WebGL 2. La prueba recupera la paleta ósea usada por la instancia y registra la cámara y la luz. En las tomas estáticas se borra el historial de movimiento del renderer de ese actor para comparar las fijaciones ya asentadas, con una sola pose y tiempo de simulación. El control diurno conserva la posición del jugador y la geometría del fotograma. Sólo fija a neutral el valor de mirada de la instancia. Se compara el RGB de cada píxel del fotograma.

El centro de cada iris se mide en la imagen mediante el intervalo oscuro continuo entre las dos zonas más claras de esclerótica. Se toman nueve filas del ojo izquierdo del encuadre y diez del derecho, dentro de la abertura. Tras una mediana horizontal de tres píxeles se usan umbrales fijos de luminancia de 11 y 12 sobre 255, respectivamente. Las ventanas y los umbrales se registraron sobre las imágenes de v0.20.36. El valor informado es la mediana de los centros de los intervalos. Las marcas de la lámina se dibujan por debajo del recorte original.

La secuencia mantiene al residente en la parada y permite avanzar su animación de reposo. Se mueve el jugador a través de tres posiciones y se toman doce muestras a intervalos de 2/60 s de simulación. La lámina animada las muestra más despacio, a intervalos de 150 ms. Se vuelve a dibujar el último fotograma sin avanzar el tiempo de simulación. El detalle del segundo nivel de malla se fotografía con la misma ampliación que el primero mediante selección controlada del LOD. En la toma abierta a 24 m, el juego elige el LOD automáticamente.

A 24 m, en el plano abierto de 852 × 744, el desplazamiento del iris queda por debajo de la resolución visible. Ambas fijaciones laterales producen el mismo RGB que su control neutral con el jugador en la misma posición. La reparación de la malla sí cambia 171 píxeles en la cabeza respecto a v0.20.36, dentro del rectángulo de imagen entre (419, 319) y (432, 339), con la última coordenada excluida. Las capturas se hicieron en Chromium con WebGL 2 y SwiftShader. La medición de rendimiento en una GPU física sigue pendiente.

## Primera prueba del modelo lejano

En la primera candidata, la posición métrica del nuevo pigmento caía fuera del ojo pintado sobre la malla lejana. En la toma de control con el jugador a 45°, cambiaron 1.195 píxeles fuera de las dos regiones oculares que ocupaba ese modelo. La diferencia máxima allí fue de 111 por canal sobre 255. El encuadre óptico permite ver la diagonal que cruzaba uno de los ojos de esa malla en v0.20.36. [Comparación de la primera candidata](control-inicial.webp) · [Huellas y medición del defecto](control-inicial.json).

## Reproducción

Desde la raíz del repositorio, con Chromium, los requisitos de autoría de Python y una carpeta nueva por captura, ejecutar los siguientes comandos.

```sh
mkdir -p artifacts/mirada-repro
git show 1058b16:index.html > artifacts/mirada-repro/v36.html
export DC_QA_BROWSER=/usr/bin/chromium
python3 tools/qa/capture_resident_gaze.py --html artifacts/mirada-repro/v36.html --out artifacts/mirada-repro/antes
python3 tools/qa/capture_resident_gaze.py --html index.html --out artifacts/mirada-repro/despues
python3 tools/qa/compare_resident_gaze.py --before artifacts/mirada-repro/antes --after artifacts/mirada-repro/despues --out artifacts/mirada-repro/laminas
```
