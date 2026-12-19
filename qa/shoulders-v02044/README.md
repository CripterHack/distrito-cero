# Nómada · Del cuello a la manga

En la calle, sigue la silueta desde el cuello hasta el primer pliegue del brazo. En la vista con luz lateral, el hombro más cercano está a la izquierda de la imagen. En la vista de tres cuartos está a la derecha. Las tres tomas usan el corte urbano del creador y **Complexión +100**.

![La cazadora de Nómada en la calle, en tres cuartos, con luz lateral y desde atrás](calle.webp)

En la primera fila, el pico del cuello sobresale de la nuca y el hombro termina en un saliente por encima de la manga. En la segunda, la línea desciende hasta el brazo. Con luz lateral aún se ven una arista en la manga y una sombra oscura bajo el brazo.

## Qué cambia al mover los brazos

![Comparación de los hombros y la unión de las mangas en distintas posturas y complexiones](detalle.webp)

Cada recorte se presenta a la resolución del búfer de dibujo. En el primer plano sentado, Nómada deja caer los brazos. En el del volante, las muñecas siguen los objetivos de la cabina con `steerAngle` +0,50, el límite de la prueba de manos. La desviación máxima respecto a esos objetivos es de 0,00005832 mm en ambas versiones. Se omiten la carrocería y el aro para que se vea la unión de la manga con la cazadora. Las matrices de los 49 huesos de estas dos posturas coinciden con las de la [serie anterior](../steering-fit-v02043/README.md).

![La manga de Nómada en cinco fases de carrera desde atrás](carrera.webp)

En la animación se alternan cinco instantes separados por un quinto de la zancada. El estudio usa la pose de carrera de la prueba de personajes a 6,1 m/s, fase inicial de 1,1 radianes y tiempo fijo de 1,25 s. Cada fase dura 240 ms en la lámina. En la primera, el reflejo de la tela se extiende hacia la costura de la espalda y deja ver el pliegue que cruza la manga.

## La silueta de frente

![Vista frontal de la cazadora con complexión máxima, media y mínima](complexion.webp)

La anchura visible de la cazadora sigue aumentando con la complexión. Al variar el umbral de color en cada toma, la medida cambia como máximo un píxel.

| Complexión | Hombros en v0.20.43 | Hombros en v0.20.44 | Diferencia |
| ---: | ---: | ---: | ---: |
| +100 | 502 px | 465 px | −37 px |
| 0 | 469 px | 452 px | −17 px |
| −100 | 444 px | 440 px | −4 px |

En la toma de frente con complexión +100, el extremo de la manga se desplaza 20 píxeles hacia el centro a la izquierda de la imagen y 17 a la derecha. En las ventanas bajo las clavículas se conservan los reflejos. El percentil 95 de luma pasa de 98,96 a 97,58 a la izquierda y de 127,64 a 127,28 a la derecha, en una escala de 0 a 255.

En las vistas de perfil, el borde superior del cuello de la cazadora baja de la fila 229 a la 240. El resultado coincide en las tres complexiones y con los cuatro umbrales de color ensayados.

## Cómo se comprobó

Son 36 pares de capturas en WebGL2, doce por cada valor de **Complexión** (+100, 0 y −100). Cada par conserva la misma cámara, luz, apariencia, postura y posición de la raíz. En los 36 pares coinciden píxel a píxel una ventana del fondo y otra de la cabeza. El [registro](mediciones.json) contiene las huellas SHA-256 de los HTML, las paletas óseas y cada PNG, así como los parámetros de la escena y de los controles.

La [captura](capturas.py) reutiliza el [estudio de personajes](../../tools/qa/character_stage.js) y los [objetivos de mano](../steering-fit-v02043/planos.py) de la serie anterior. Se utiliza el personaje en detalle cercano, calidad alta y semilla 1337. Las tomas de calle se hacen con el actor en X = 4 m, Z = 36 m. Las de estudio lo colocan en el origen. El seguimiento del movimiento trata de forma distinta la marcha sobre el suelo y la animación en el sitio. Al comparar las orientaciones en reposo se coteja la paleta de huesos dentro de cada entorno. La luz del patrón neutro usa 0,5 de día y tres focos. La vista lateral usa 0,14 y dos focos. La simulación de referencia es independiente y el almacenamiento se sustituye durante la captura. Se comprueba que no cambien el estado de la simulación en vivo ni los datos de esa sesión aislada.

En el registro, las coordenadas se cuentan desde la esquina superior izquierda del búfer. Se excluyen los bordes inferior y derecho de los rectángulos. `pixelsOver8` cuenta los píxeles donde cambia más de ocho niveles al menos uno de los tres canales RGB. El campo `detail` repite esa medida en el recorte que se muestra en la lámina.

La distancia aparente entre los extremos de los hombros se mide de frente entre las filas 260 y 316, ambas incluidas. Para distinguir el tejido azul del fondo se buscan dos píxeles horizontales contiguos con verde de al menos 56 sobre 255 y una diferencia verde menos rojo superior a 12. Se cuenta desde el primer píxel detectado hasta el último, incluidos los dos extremos. Se registra también la medida con umbrales de 52, 60 y 64.

En la vista de perfil se busca la primera fila del cuello de la cazadora en el rectángulo `collarBox`. El cielo claro exige un umbral distinto. Se buscan dos píxeles horizontales contiguos con verde de al menos 66 y una diferencia verde menos rojo superior a 34. También se comprueba con diferencias de 30, 38 y 42. Estas medidas describen la proyección visible en estas cámaras y con este tinte.

El registro incluye el percentil 95 de luma y el de la magnitud de su gradiente en dos ventanas de 48 × 40 bajo las clavículas. La luma se calcula en valores de pantalla con pesos RGB de 0,2126, 0,7152 y 0,0722.

Estas tomas controladas permiten revisar la silueta y el sombreado. Las pruebas geométricas, el alcance del ajuste y sus límites se describen en la [especificación 020](../../specs/020-caida-hombros/README.md). Quedan fuera de la serie la interacción de los dedos con el aro, las partidas completas y el rendimiento en GPU física.

## Reproducción

Desde la raíz de v0.20.44, usar un directorio de salida nuevo bajo `artifacts`. La captura emplea Playwright 1.62.0 y Chromium 156.0.8078.79 con SwiftShader, un área de 610 × 520 y un búfer de 732 × 624. La [composición](galeria.py) se comprobó con NumPy 2.3.5, Pillow 13.0.0 con WebP animado y las fuentes DejaVu Sans. Las diferencias entre controladores, navegadores o versiones de las bibliotecas pueden afectar al color y las huellas de los archivos.

```sh
python3 build.py --check
qa=qa/shoulders-v02044
base=artifacts/estudio-hombros
mkdir -p "$base"
git show bd689c4de05564e19125aed8eb8bfb1b9c19229a:index.html > "$base/v43.html"
export DC_QA_BROWSER=/usr/bin/chromium
python3 "$qa/capturas.py" "$base/v43.html" "$base/antes"
python3 "$qa/capturas.py" index.html "$base/despues"
python3 "$qa/galeria.py" "$base/antes" "$base/despues" "$base/galeria"
```
