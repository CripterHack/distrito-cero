# El parpadeo durante la visita de Aurora

Aurora carga su partida del Mercado desde **Mis partidas**. Corre hasta el residente con W y Mayús, gira la cámara mediante arrastre de ratón y cruza su campo de visión con A y D. Da medio segundo de pasos atrás para que el residente se acerque sin salir del encuadre. La selección del peatón, su animación y la mirada las gobierna la simulación de calle. [Partida original](../../specs/008-jugador-personalizable/partidas/aurora-entallado.json) · [Recorrido de la versión anterior](../market-gaze-visit-v02037/README.md).

La prueba detiene el reloj automático del navegador y avanza la simulación a 60 pasos por segundo. Entre los segundos 6,500 y 6,700 dibuja cada paso y lee el cierre desde el búfer de la instancia visible. A los 6,550 s pulsa Esc y mantiene D durante 1,2 segundos de reloj antes de reanudar con Esc. En la muestra de pausa se comparan también la posición de los dos actores, el hueso de la cabeza, la mirada y la cámara. El recorrido termina cuando Aurora regresa por detrás del residente. [Script de reproducción](visita.py).

![Aurora y el residente en la acera, con el rostro ampliado en cuatro momentos de ambas versiones](calle.webp)

| Momento | Cierre en v0.20.37 | Cierre en v0.20.38 | Píxeles distintos en el rostro | Diferencia RGB máxima en el rostro |
| --- | ---: | ---: | ---: | ---: |
| Abierto, 6,500 s | 0 % | 0 % | 0 | 0/255 |
| Cierre, 6,550 s | 0 % | 46,32 % | 13 | 41/255 |
| Contacto, 6,600 s | 0 % | 100 % | 18 | 13/255 |
| Reapertura, 6,700 s | 0 % | 0 % | 0 | 0/255 |

Las trece lecturas de v0.20.37 permanecieron en cero. En v0.20.38, los párpados alcanzaron el contacto en dos muestras consecutivas. Durante la pausa se conservó el cierre de 46,32 % y el iris permaneció desplazado −2,18 mm. El primer paso tras reanudar elevó el cierre al 77,58 %. A ambos lados del encuentro, la mirada del residente pasó de +1,14 a −1,63 mm. Volvió a cero cuando Aurora quedó detrás. Las dos versiones reprodujeron las mismas posiciones, orientación de cabeza, mirada y aspecto guardado. [Lecturas de v0.20.37](antes.json) · [Lecturas de v0.20.38](despues.json).

El encuadre de calle mide 968 × 634 y el rostro del residente ocupa unos 15 píxeles de ancho. En los dos fotogramas de cierre, todos los cambios de color quedaron en la línea de los ojos. En el primer cuadro abierto hubo 39 píxeles distintos de fondo por encima de las cabezas, con una diferencia máxima de 4/255. Tras la reapertura coincidió la imagen completa. La tabla usa una ventana de 41 × 41 píxeles centrada en la proyección de la cabeza. Se usaron Chromium 156 con SwiftShader, la calidad equilibrada y la semilla 1337. [Ojos en primer plano y ambos niveles de detalle](../market-resident-blink-v02038/README.md).

## Reproducción

Desde la raíz, con Chromium y las dependencias de QA del repositorio, ejecutar los dos recorridos en directorios de salida nuevos.

```sh
mkdir -p artifacts/visita-parpado
git show 35cbbf6:index.html > artifacts/visita-parpado/v37.html
export DC_QA_BROWSER=/usr/bin/chromium
python3 qa/market-blink-visit-v02038/visita.py --html artifacts/visita-parpado/v37.html \
  --reference --out artifacts/visita-parpado/antes
python3 qa/market-blink-visit-v02038/visita.py --html index.html \
  --compare artifacts/visita-parpado/antes --out artifacts/visita-parpado/despues
```

Cada ejecución escribe las lecturas y cuatro fotogramas PNG sin redimensionar. La comparación coteja la misma escena entre versiones en cada instante, incluidas las posiciones, la orientación de la cabeza, el desplazamiento de los iris, los materiales y prendas dibujados y los catorce campos de apariencia de Aurora. La prueba utiliza un catálogo local independiente en cada navegador.

Para repetir el recorrido en Pages tras publicar, usar el mismo navegador y el mismo motor gráfico de la comprobación local. Se verifica el SHA-256 del HTML recibido y se comparan los cuatro fotogramas píxel a píxel.

```sh
python3 qa/market-blink-visit-v02038/visita.py --html index.html \
  --url https://cripterhack.github.io/distrito-cero/ \
  --compare artifacts/visita-parpado/despues --out artifacts/visita-parpado/publicada
```
