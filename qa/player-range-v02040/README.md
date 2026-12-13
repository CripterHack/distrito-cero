# El jugador junto al residente del Mercado

La primera fila de los retratos corresponde a v0.20.39 y la segunda a v0.20.40. Nómada lleva el corte urbano y Aurora el entallado. El residente conserva la malla cercana del Mercado. El plano general muestra la diferencia de estatura entre los actores. En los retratos la cámara mantiene la misma distancia y sube 11,4 cm para fotografiar al residente.

![Nómada, residente y Aurora de frente en ambas versiones](frente.webp)

[Tres cuartos](oblicua.webp) · [Perfil a 75°](perfil.webp) · [Encuentro en la acera](calle.webp)

Para comparar la respuesta a la luz, se reutilizaron las [ventanas oculares del Mercado](../cast-faces-v02034/README.md). Se dividió la luminancia media de la franja de párpado e iris por la de la mejilla contigua, tras pasar de sRGB a luz lineal. Los valores se leen de izquierda a derecha en la imagen. Un valor pequeño indica mayor oscuridad del ojo frente a la mejilla.

| Retrato frontal | Ojo / mejilla en v0.20.39 | Ojo / mejilla en v0.20.40 |
| --- | ---: | ---: |
| Nómada | 0,291 y 0,431 | 0,233 y 0,334 |
| Residente | 0,121 y 0,115 | 0,168 y 0,150 |
| Aurora | 0,352 y 0,440 | 0,266 y 0,325 |

En los dos jugadores hay más sombra alrededor de los ojos. En el residente se distingue mejor el iris y se reduce el brillo del puente de la nariz. Los cocientes se acercan en ambos lados, aunque las cuencas del residente siguen siendo más oscuras. De tres cuartos se aprecia que la línea clara bajo el mentón del residente se atenúa. De perfil sigue habiendo diferencias en las sienes, donde los mechones del jugador se ven más dentados. Los cocientes describen el contraste local en esta luz, con el color de ojos y piel de cada actor.

## El control de cara

En el rostro de Nómada solo cambia el valor de cara. La secuencia recorre nueve posiciones de −100 a +100 y vuelve por las mismas muestras. Cada fotografía corresponde a una posición del control renderizada por el juego. La simulación y la pose permanecen fijas. Se cotejaron los 49 huesos del jugador en cada toma.

![Barrido del control de cara en Nómada](contorno.webp)

Para cada píxel se resta el mínimo al máximo de cada canal RGB en las nueve muestras del barrido. Se cuenta el píxel una vez si el intervalo de algún canal supera 8 niveles sobre 255. Es el criterio de diferencia de color usado en los retratos de la calle. Este control detecta variaciones de textura, geometría o iluminación en cada ventana.

| Ventana | Píxeles con intervalo mayor de 8 en v0.20.39 | En v0.20.40 |
| --- | ---: | ---: |
| Ojo izquierdo de la imagen | 188 | 0 |
| Ojo derecho de la imagen | 133 | 0 |
| Nacimiento del pelo | 0 | 0 |
| Nariz | 1.087 | 2.164 |
| Boca y mandíbula | 12.711 | 20.547 |

En v0.20.40 los recortes de ambos ojos y del nacimiento del pelo coinciden píxel a píxel en las nueve posiciones. El cambio de cara sigue siendo visible en los ocho pasos sucesivos. En el recorte de 320 × 288 varían entre 682 y 4.054 píxeles por paso por encima del umbral. La variación es menor cerca de los topes del control.

Al comparar solo los extremos de la secuencia, el recuento conjunto de los ojos baja de 273 a 0. Esta comparación figura en `details` del registro. La tabla usa `spread` para detectar también los cambios que se deshacen antes de llegar al otro extremo.

## Valores extremos combinados

El corte de pelo es el asimétrico. Cada pareja muestra las pieles Ébano y Marfil sin alterar los demás valores. A y B combinan los extremos de los cinco controles continuos del creador.

| Combinación | Cara | Complexión | Grosor del cuello | Longitud del cuello | Volumen de pelo | Ropa |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| A | −100 | +100 | −100 | +100 | −100 | Urbano |
| B | +100 | −100 | +100 | −100 | +100 | Entallado |

[Extremos en v0.20.39](extremos-v0.20.39.webp) · [Extremos en v0.20.40](extremos-v0.20.40.webp)

La primera fila muestra la cara de día y la segunda el perfil con esa misma luz. La tercera gira a tres cuartos bajo una luz rasante de 12°. La cuarta vuelve al frente y baja la luz diurna de 0,83 a 0,055. Estas cuatro apariencias permiten observar el paso de la mandíbula al cuello y la unión del cuello con la prenda. Solo cubren una parte de las combinaciones del creador.

En A se ve más cuello por debajo de la mandíbula. En B se ensancha el mentón y se reduce la distancia hasta la prenda. En Ébano se atenúa la línea luminosa bajo la barbilla, aunque el blanco de los ojos aún destaca y se pierde detalle en el perfil en sombra. En Marfil con el sol a 12° se recupera parte del relieve de la mejilla. La punta del mechón lateral se ve dentada en ese ángulo.

### Nacimiento del pelo

![Corte asimétrico en Marfil con los extremos de volumen y longitud del cuello](frente-pelo.webp)

Para medir las puntas aisladas se eligió Marfil por el contraste con el pelo castaño. Entre las columnas 365 y 486 de la frente, en las filas 175 a 274, se localizó el último píxel oscuro de cada columna. Se comparó su altura con la mediana de once columnas centradas en esa posición. Quedaron 112 columnas con ventana completa. La prueba repite la medición con tres límites para el canal rojo, por debajo de 90, 105 y 120 sobre 255. La ventana cubre el centro de la frente y deja fuera el mechón lateral largo.

En v0.20.39 las puntas más largas sobresalían 20 píxeles. Según el límite de color elegido, entre 19 y 22 columnas en A y entre 21 y 25 en B superaban 8 píxeles. En v0.20.40 el máximo baja a 3 píxeles en A y 4 en B. La comprobación falla si vuelve a aparecer una punta de más de 8 píxeles en estas muestras.

## Reproducción

Desde la raíz de la revisión v0.20.40, con Chromium, Playwright, Pillow y NumPy instalados, usar tres carpetas de salida nuevas. Las capturas de esta página se hicieron con Chromium 156.0.8078.79, Playwright 1.62.0, Pillow 13.0.0 y NumPy 2.3.5.

```sh
mkdir -p artifacts/contorno
git show efb3b62:index.html > artifacts/contorno/v39.html
export DC_QA_BROWSER=/usr/bin/chromium
python3 qa/player-range-v02040/captura.py artifacts/contorno/v39.html artifacts/contorno/antes
python3 qa/player-range-v02040/captura.py index.html artifacts/contorno/despues
python3 qa/player-range-v02040/comparar.py artifacts/contorno/antes artifacts/contorno/despues artifacts/contorno/galeria
```

Las 36 tomas de cada versión usan la [escena de comparación de la calle](../../tools/qa/player_comparison_stage.js) con semilla 1337 y simulación aislada. El jugador está a 1,12 m del residente, detenido al final de su trayecto. La cámara de los retratos se sitúa a 0,84 m en horizontal con un campo vertical de 0,54 radianes. La toma conjunta usa 3,36 m y 0,70 radianes. Los perfiles añaden un ángulo de 75° a las cámaras de la escena. Los actores, las prendas, el programa de iluminación y las sombras se comprueban durante el dibujo. La comparación entre versiones exige la misma pose, ropa, luz y cámara. El control de fondo usa una ventana de 48 × 48 píxeles en la esquina superior izquierda.

Las mediciones usan los PNG nativos de 852 × 744 píxeles en calidad alta antes de recortar o reducir las láminas. El [registro](mediciones.json) incluye las huellas del HTML y de las tomas, las cajas de medida, los perfiles y los resultados. Las coordenadas parten de la esquina superior izquierda y excluyen el borde derecho y el inferior. En las láminas de cuerpo entero y de valores extremos se usa WebP de calidad 95. Las demás usan WebP sin pérdida. La secuencia conserva los píxeles originales del recorte central de 320 × 288 y se reproduce a intervalos de 360 ms. Esta prueba usa Chromium con SwiftShader. La validación de guardados, el coste en una GPU física y la aprobación artística se evalúan aparte.
