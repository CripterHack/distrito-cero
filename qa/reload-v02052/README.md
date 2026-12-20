# La mano izquierda al sostener el cargador

[Recarga de armas largas](../../specs/028-recarga-cargadores/README.md) · [Mediciones WebGL](mediciones.json) · [Control anterior de la pistola](../reload-v02050/README.md)

En los 26 pares de imágenes, la columna izquierda corresponde a [v0.20.51](https://github.com/CripterHack/distrito-cero/commit/7145163f90f26de5f59bae7380bc52d7a3f846cf) y la derecha a v0.20.52. Cada par comparte personaje, iluminación, instante de la recarga, equipo y munición. En las 22 parejas con cámara fija entre versiones se conserva el encuadre en el mundo. Las cuatro vistas de detalle de Gauss y EMP siguen la pieza al cambiar de posición.

## El hueco entre las yemas y la pieza

![Detalle del meñique y el anular desde abajo y de los dedos de canto](detalle.webp)

En las dos primeras filas, la cámara mira hacia el espacio entre cada dedo y la arista del cargador. El recuadro amplía al doble los 96 × 88 píxeles centrales. La pieza clara queda a la izquierda y la mano a la derecha. En la tercera fila, de canto, parte de la mano puede ocultar el hueco.

El meñique se flexiona alrededor de la esquina y parece más corto de canto. El punto más próximo puede quedar en el pliegue al inicio de la falange distal. Una separación pequeña en ese vértice no garantiza que toda la yema descanse sobre la pieza.

Distancia mínima al cargador del fusil Horizonte con Nómada al 52 % de la recarga, en milímetros.

| Dedo | v0.20.51 | v0.20.52 |
| --- | ---: | ---: |
| Pulgar | 1,349 | 0,764 |
| Índice | 3,120 | 0,761 |
| Medio | 3,201 | 0,744 |
| Anular | 3,183 | 0,754 |
| Meñique | 7,049 | 0,768 |

## Los cinco modelos en la misma fase

![Planos de Aurora y detalles de Nómada con subfusil, fusil, rifle de precisión, Gauss y EMP](equipos.webp)

En cada columna, el plano abierto muestra la muñeca, la manga y la posición del brazo de Aurora. El primer plano muestra los dedos de Nómada sobre la cara delantera del cargador. Se abrió el encuadre del subfusil y del rifle de precisión para conservar las puntas de los dedos en pantalla. Las cifras debajo de las imágenes corresponden al meñique del personaje fotografiado.

En Gauss y EMP, el centro del cargador de Nómada avanza 151,3 mm y sube 87,2 mm al comparar la misma fase. La vista de detalle acompaña la pieza y mantiene la vertical del mundo, por lo que el cambio de inclinación puede verse como un giro en pantalla. El plano de Aurora permite comprobar el desplazamiento respecto al cuerpo.

## Aproximación y retirada de la mano

![Nueve instantes de la mano izquierda al sacar y reinsertar el cargador del fusil Horizonte](recarga.webp)

La cámara sigue el cargador. Cada muestra parte de la misma postura y avanza el reloj y el controlador de equipo con la mira activada en pasos de 1/60 s. De los 114 pasos de la recarga se muestran el 24, 30, 36, 45, 59, 76, 83, 91 y 97. El inicio y el final permiten ver la separación intencional al acercar y retirar la mano. En el paso 30, el meñique pasa de 7,236 a 0,768 mm. La reproducción multiplica los intervalos por 3,6 y mantiene la última imagen 900 ms antes de repetir.

## Qué comprueban las imágenes y las cifras

- El [capturador](recarga.py) reutiliza la [escena de referencia](../../tools/qa/character_stage.js) y la [medición de la mano](../reload-v02050/capturar.py). La escena se prepara en la calle con el personaje de pie, la mira al 100 % y la inclinación neutra. La simulación inicia la recarga tras retirar una unidad del cargador. Para las tomas estáticas se fija el progreso al 52 %.
- La medición usa las 49 matrices de la pose dibujada en WebGL 2. Se deforman la piel y las uñas mediante cuaterniones duales. Se asigna cada vértice a la falange de mayor peso y se toma la distancia mínima de los vértices de la última falange a la [caja del cargador](../../src/equipment-geometry.js) de 58 × 180 × 95 mm. El signo negativo indica penetración. Esta muestra de vértices puede pasar por alto cruces entre triángulos.
- El [control de las capturas](medir.py) revisa las huellas de los PNG, las dimensiones, el desplazamiento del suelo de −42 mm y la identidad de la pose entre distintas perspectivas del mismo caso. La cámara efectiva está en `camera`. La posición y los ejes del cargador antes de aplicar la elevación de la calle están en `magazine`.
- El [comparador](comparar.py) exige idéntico campo de visión. Para las cuatro cámaras que acompañan la pieza comprueba que la posición del observador y su objetivo coinciden en los ejes del cargador. En las vistas al 52 % y en las siete muestras desde el paso 30 hasta el 91 verifica que las cinco distancias quedan entre 0 y 1,5 mm y que las cuatro desde el índice hasta el meñique disminuyen. También vuelve a decodificar los WebP y conserva sus huellas junto con las de los HTML, las imágenes originales y las paletas de huesos.
- El ensayo cubre exclusivamente estas poses de Nómada y Aurora. Quedan fuera de esta galería la interrupción de la recarga, los demás ajustes del personaje y los instantes intermedios. La secuencia ralentizada no mide el rendimiento del juego.

## Reproducción

Desde la raíz de v0.20.52 con Python 3.11 o posterior, Playwright, Chromium, Pillow, DejaVu Sans y Git. Se usó Chromium 156.0.8078.79 con SwiftShader, sin red y con calidad alta. Cada PNG mide 720 × 624 píxeles. El navegador, las fuentes y el controlador gráfico pueden cambiar el resultado de la compresión o el color de los píxeles.

```sh
set -eu
python3 build.py --check
destino="$(mktemp -d)"
qa=qa/reload-v02052
export DC_QA_BROWSER=/usr/bin/chromium
git show 7145163f90f26de5f59bae7380bc52d7a3f846cf:index.html > "$destino/v51.html"
python3 -B "$qa/recarga.py" "$destino/v51.html" "$destino/antes"
python3 -B "$qa/recarga.py" index.html "$destino/despues"
python3 -B "$qa/comparar.py" "$destino/antes" "$destino/despues" "$destino/galeria"
```
