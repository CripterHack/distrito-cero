# El Mercado entre el día y la noche

[Portada](portada.webp) · [Mediciones y cámaras](mediciones.json) · [Escenas en WebGL 2](vistas.py) · [Comparador](comparar.py) · [Especificación](../../specs/030-mercado-audiovisual/README.md)

A la izquierda está [v0.20.53](https://github.com/CripterHack/distrito-cero/commit/f79f745e87260b9a13535c8b29515faa274fd0af) y a la derecha, [v0.20.54](https://github.com/CripterHack/distrito-cero/commit/4e0655a025720b5e02ee54b6f0d2bf95e67c9a2f). Las 17 parejas usan la misma cámara y el mismo momento del juego. Cada una muestra el efecto conjunto de la iluminación, la geometría y los materiales.

![El jugador en la calle con peatones y vehículos](barrio.webp)

Los 34 fotogramas de WebGL 2 se tomaron en Chromium 156 con SwiftShader y calidad alta. El lienzo de cada toma mide 960 × 540 píxeles. La serie de v0.20.54 se capturó antes del ajuste del menú y de la corrección al cambiar de calidad durante la partida, con el HTML de huella `c7704b01…`. Las huellas completas están en [mediciones.json](mediciones.json).

## Menú de inicio

La [captura de portada](portada.webp) y su [informe](portada.json) documentan el menú de v0.20.54 con interfaz visible y ventana de 1280 × 720. Se comprobó la distribución del menú en 12 tamaños de pantalla, con y sin partida.

Tras los ajustes de interfaz y calidad se repitió el paseo por el barrio en el HTML `a2fd4b54…`. La huella del PNG de control coincide exactamente con la primera de la serie de v0.20.54. Se puede comparar `control` en el informe de portada con `after.frames[0].sha256` en las mediciones. Esta comprobación cubre una de las 17 vistas.

## El cruce y las fachadas

En la [esquina del Mercado](../../specs/030-mercado-audiovisual/ciudad.md) se pueden seguir los toldos por las dos calles y ver la profundidad de los balcones. Las aristas de las barandillas presentan dentado a esta resolución y las ventanas de las plantas superiores repiten el mismo patrón.

![Esquina frente a la intersección de salida](esquina.webp)

![Plantas bajas desde la acera al caer la noche](vitrinas.webp)

## Cielo y calzada

La vista seca mira hacia el horizonte al atardecer. Para la lluvia se baja la cámara a 68 cm del suelo. Los reflejos de los escaparates se distinguen a ambos lados del paso de peatones.

![Avenida iluminada por la tarde](avenida.webp)

![Asfalto visto a poca altura con lluvia activa](asfalto.webp)

## Vehículos

El [sedán](../../specs/030-mercado-audiovisual/vehiculos.md) lleva las ruedas delanteras giradas en ambas tomas. En la vista frontal se distinguen las ópticas y la sombra de los neumáticos. En la zaga se encienden las luces de freno y las blancas de marcha atrás. Todavía cuesta distinguir el parabrisas del fondo.

![Vista delantera de tres cuartos con dirección girada](sedan.webp)

![Vista trasera con luz de freno y marcha atrás en la lluvia](freno.webp)

## El reparto y el equipo

En la parada, el jugador está a 3,39 m del residente y a 45° de su eje. Se ve el giro de la cabeza y del pecho hacia él. Esta toma precede al ajuste de la [primera fijación](../../specs/030-mercado-audiovisual/movimiento.md). En el juego actualizado, las pupilas se adelantan al giro de la cabeza y del pecho. En el retrato del jugador aún hay puntos visibles en el borde del pelo y un contorno oscuro alrededor del cuello. La [revisión del reparto](https://github.com/CripterHack/distrito-cero/issues/5) sigue pendiente.

![Jugador con la apariencia predeterminada](retrato.webp)

![Residente del Mercado en la parada](residente.webp)

En [Nexo](../../specs/030-mercado-audiovisual/equipo.md), el puente sobre el tambor alcanza las dos miras. El arma conserva su escala estilizada. La silueta de las manos se mantiene en este instante de la recarga. Siguen pendientes los [contactos de los dedos](https://github.com/CripterHack/distrito-cero/issues/6) en otras vistas y fases.

![Revólver Nexo al 52 % de la recarga](nexo.webp)

## Carrera

En los 400 ms que separan la primera y la última muestra, el jugador recorre 2,48 m. Para comparar el [movimiento de los brazos](../../specs/030-mercado-audiovisual/movimiento.md), conviene seguir la muñeca más cercana a la cámara y su separación del torso.

![Siete muestras de la carrera del jugador en una calle del Mercado](carrera.webp)

En cada muestra se parte de una simulación nueva con la misma semilla y se avanza a 60 Hz con la orden de correr hacia delante. La cámara acompaña los desplazamientos reales del personaje. La secuencia toma los pasos 42, 46, 50, 54, 58, 62 y 66. Cada imagen permanece 260 ms para facilitar la inspección. La vuelta al paso 42 es un corte. La memoria visual del movimiento se reinicia en cada toma, de modo que esta serie sirve para comparar fases y siluetas. La continuidad entre dos fotogramas consecutivos, el deslizamiento de los pies y la respuesta a un cambio de dirección requieren pruebas aparte.

## Qué se comprueba

- El programa carga el HTML autónomo, aísla el almacenamiento y deja pasar el arranque antes de detener los fotogramas automáticos. Cada vista usa otra simulación de semilla 1337 sin modificar la partida principal. Se fijan hora de simulación, iluminación, lluvia, entorno y cámara. En las comparativas solo se exporta el lienzo del juego.
- A excepción de la carrera, las poses son preparadas. En las tomas de entorno se apartan los personajes y los coches que ocultan la zona observada. En el paseo por el barrio se sitúan tres vehículos y tres peatones. El residente conserva su ubicación en la parada. Las velocidades, la dirección de las ruedas y el frenado de los primeros planos de vehículo se fijan en las mismas condiciones para ambas versiones.
- La comparación comprueba versión y huella del HTML, identidad del navegador y calidad, cámara, instante, selección del equipo y estado del actor según la escena. La captura se interrumpe si detecta un error de WebGL, una pérdida de contexto, un error de página, una petición HTTP o un sector pendiente. Cada toma tiene una huella SHA-256 del PNG original. Los WebP del repositorio son versiones comprimidas, con encabezado. La secuencia de carrera se reduce al 75 %.
- El coste geométrico suma llamadas de dibujo por instancias y triángulos enviados en todos los pases, incluidas las sombras y, con lluvia, los reflejos. La misma pieza puede entrar varias veces. Los pasos de pantalla completa y el trabajo de fragmentos no están incluidos. Los tiempos de SwiftShader no predicen la frecuencia de cuadros en GPU física.

## Coste de las vistas

Los valores corresponden a un fotograma por versión. En la carrera se indica el intervalo observado entre las siete muestras. En los diez encuadres estáticos, la suma de triángulos creció un 4,28 %. Las llamadas de dibujo aumentaron en las tres vistas con coches cercanos.

| Vista | Llamadas en v0.20.53 | En v0.20.54 | Triángulos en v0.20.53 | En v0.20.54 |
|---|---:|---:|---:|---:|
| Paseo con peatones | 140 | 156 | 756 700 | 786 646 |
| Esquina de día | 70 | 70 | 508 848 | 535 620 |
| Vitrinas de noche | 81 | 81 | 542 052 | 561 606 |
| Avenida | 88 | 88 | 570 998 | 597 032 |
| Asfalto con lluvia | 142 | 142 | 873 891 | 912 897 |
| Sedán de frente | 92 | 110 | 522 232 | 544 870 |
| Freno y lluvia | 155 | 182 | 805 262 | 841 072 |
| Nexo | 82 | 82 | 499 232 | 519 896 |
| Jugador | 75 | 75 | 510 276 | 530 568 |
| Residente | 74 | 74 | 395 706 | 411 030 |
| Carrera | 82 | 82 | 523 208 | 540 236–541 268 |

## Reproducción

La prueba se ejecuta desde la raíz de v0.20.54. Requiere los dos commits en el repositorio local, Python 3.11 o posterior, Pillow con soporte de WebP animado, DejaVu Sans, Playwright y Chromium. Los controladores gráficos y las versiones del navegador y del codificador pueden modificar los píxeles o la compresión.

```sh
set -eu
python3 build.py --check
salida="$(mktemp -d)"
qa=qa/mercado-v02054
export DC_QA_BROWSER=/usr/bin/chromium
git show f79f745e87260b9a13535c8b29515faa274fd0af:index.html > "$salida/v53.html"
git show 4e0655a025720b5e02ee54b6f0d2bf95e67c9a2f:index.html > "$salida/v54.html"
python3 -B "$qa/vistas.py" "$salida/v53.html" "$salida/antes"
python3 -B "$qa/vistas.py" "$salida/v54.html" "$salida/despues"
python3 -B "$qa/comparar.py" "$salida/antes" "$salida/despues" "$salida/v54.html" "$salida/galeria"
```

Para revisar una escena se puede añadir su clave al comando de captura, por ejemplo `sedan` o `carrera-54`. El comparador exige las dos series completas. Para probar una compilación posterior de la misma versión, se puede usar `index.html` en lugar de `"$salida/v54.html"` en los dos comandos de Python correspondientes. El informe guardará la huella de esa compilación.

El [control de portada](portada.py) comprueba la disposición de los elementos de la interfaz y la profundidad de la escena al cambiar de calidad. Escribe `portada.png` y una nueva toma de `barrio.png` en el directorio indicado. Imprime el informe en formato JSON. La copia de la galería se codificó con calidad 94 sin cambiar el tamaño.

```sh
python3 qa/mercado-v02054/portada.py /tmp/cubierta-mercado
```
